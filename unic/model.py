"""Source AST and the resolved types shared by the checker and C emitter."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Position:
    line: int
    column: int


class CompileError(Exception):
    def __init__(self, pos: Position, code: str, message: str):
        self.pos = pos
        self.code = code
        super().__init__(f"{pos.line}:{pos.column}: error {code}: {message}")


@dataclass(frozen=True)
class Unit:
    powers: dict[str, int] = field(default_factory=dict)

    def combine(self, other: Unit, sign: int = 1) -> Unit:
        powers = self.powers.copy()
        for name, exponent in other.powers.items():
            powers[name] = powers.get(name, 0) + sign * exponent
            if not powers[name]:
                del powers[name]
        return Unit(powers)

    def raised(self, power: int) -> Unit:
        return Unit({name: exponent * power for name, exponent in self.powers.items()
                     if exponent * power})

    def __str__(self) -> str:
        numerator, denominator = [], []
        for name, exponent in sorted(self.powers.items()):
            factors = numerator if exponent > 0 else denominator
            factors.append(name if abs(exponent) == 1 else f"{name}^{abs(exponent)}")
        result = "*".join(numerator) or "1"
        if denominator:
            result += "/" + "*".join(denominator)
        return result


@dataclass(frozen=True)
class Type:
    kind: str
    unit: Unit = field(default_factory=Unit)

    def __str__(self) -> str:
        return f"double<{self.unit}>" if self.unit.powers else self.kind


INT = Type("int")
DOUBLE = Type("double")
BOOL = Type("bool")
VOID = Type("void")
STRING = Type("string")


@dataclass
class Node:
    pos: Position


@dataclass
class UnitExpr(Node):
    name: str
    left: UnitExpr | None = None
    right: UnitExpr | None = None
    power: int = 1


@dataclass
class UnitDecl(Node):
    name: str
    definition: UnitExpr | None


@dataclass
class TypeSyntax(Node):
    kind: str
    unit: UnitExpr | None = None


@dataclass
class Binding(Node):
    name: str
    syntax: TypeSyntax
    type: Type = field(init=False, repr=False, compare=False)
    c_name: str = field(init=False, repr=False, compare=False)
    used: bool = field(default=False, init=False, repr=False, compare=False)


@dataclass
class Function(Binding):
    params: list[Binding]
    body: Block | None


@dataclass
class Expr(Node):
    type: Type = field(init=False, repr=False, compare=False)


@dataclass
class Literal(Expr):
    text: str
    kind: str
    unit: UnitExpr | None = None


@dataclass
class Name(Expr):
    name: str
    binding: Binding = field(init=False, repr=False, compare=False)


@dataclass
class Call(Expr):
    name: str
    args: list[Expr]
    function: Function | None = field(init=False, repr=False, compare=False)


@dataclass
class Unary(Expr):
    op: str
    operand: Expr


@dataclass
class Binary(Expr):
    op: str
    left: Expr
    right: Expr


@dataclass
class Block(Node):
    statements: list[Statement]


@dataclass
class VarDecl(Node):
    binding: Binding
    value: Expr


@dataclass
class Assign(Node):
    target: Name
    value: Expr


@dataclass
class If(Node):
    condition: Expr
    then: Block
    otherwise: Block | If | None


@dataclass
class Loop(Node):
    condition: Expr | None
    body: Block
    is_for: bool = False
    init: Simple | None = None
    step: Simple | None = None


@dataclass
class Defer(Node):
    call: Call


@dataclass
class Return(Node):
    value: Expr | None


@dataclass
class Jump(Node):
    keyword: str


Simple = VarDecl | Assign | Expr
Statement = Simple | Block | If | Loop | Defer | Return | Jump
Program = list[UnitDecl | Function]
