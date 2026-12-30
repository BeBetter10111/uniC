"""Resolve declarations and annotate expressions before any C is emitted."""

from itertools import count

from . import model as ast
from .model import BOOL, DOUBLE, INT, STRING, VOID, CompileError, Type, Unit


def mismatch(pos, expected, actual):
    code = "E03" if expected.kind == actual.kind == "double" else "E04"
    raise CompileError(pos, code, f"expected {expected}, got {actual}")


def require(pos, expected, actual):
    if actual != expected and (expected, actual) != (DOUBLE, INT):
        mismatch(pos, expected, actual)


def returns(statement):
    if isinstance(statement, ast.Return):
        return True
    if isinstance(statement, ast.Block):
        return any(returns(child) for child in statement.statements)
    if isinstance(statement, ast.If):
        return returns(statement.then) and returns(statement.otherwise)
    return False


class Checker:
    def __init__(self):
        self.units = {}
        self.functions = {}
        self.scopes = []
        self.loop_depth = 0
        self.serial = count(1)
        self.reserved = set()

    def check(self, program):
        # Each body sees the units declared at its definition, but all function signatures.
        bodies = []
        for decl in program:
            if isinstance(decl, ast.UnitDecl):
                if decl.name in self.units:
                    raise CompileError(decl.pos, "E02", f"unit '{decl.name}' already declared")
                self.units[decl.name] = (self.unit(decl.definition) if decl.definition
                                         else Unit({decl.name: 1}))
            else:
                self.signature(decl)
                if decl.body is not None:
                    bodies.append((decl, self.units.copy()))

        main = self.functions.get("main")
        if not main or main.body is None or main.params or main.type != INT:
            pos = main.pos if main else ast.Position(1, 1)
            raise CompileError(pos, "E09", "expected a definition of int main()")

        # Externs keep their C names, even when they match a prefixed UniC function.
        self.reserved.update(f.c_name for f in self.functions.values() if f.body is None)
        for function, _ in bodies:
            while function.c_name in self.reserved:
                function.c_name += "_"
            self.reserved.add(function.c_name)
        for function, self.units in bodies:
            self.result = function.type
            self.scopes = [{}]
            for param in function.params:
                self.bind(param)
            self.block(function.body, new_scope=False)
            if self.result != VOID and not returns(function.body):
                raise CompileError(function.pos, "E07", f"'{function.name}' may end without return")

    def unit(self, expr):
        if expr.left:
            unit = self.unit(expr.left).combine(self.unit(expr.right), -1 if expr.name == "/" else 1)
        elif expr.name == "1":
            unit = Unit()
        elif expr.name in self.units:
            unit = self.units[expr.name]
        else:
            raise CompileError(expr.pos, "E08", f"unknown or invalid unit '{expr.name}'")
        return unit.raised(expr.power)

    def resolve_type(self, binding, allow_void=False):
        syntax = binding.syntax
        if syntax.kind == "void" and not allow_void:
            raise CompileError(syntax.pos, "E04", "a variable or parameter cannot have type void")
        binding.type = Type(syntax.kind, self.unit(syntax.unit) if syntax.unit else Unit())

    def signature(self, function):
        name = function.name
        if name == "print" or name in self.functions:
            raise CompileError(function.pos, "E02", f"'{name}' already declared")
        self.resolve_type(function, allow_void=True)
        names = set()
        for param in function.params:
            self.resolve_type(param)
            if param.name in names:
                raise CompileError(param.pos, "E02", f"'{param.name}' already declared")
            names.add(param.name)
        function.c_name = name if function.body is None or name == "main" else "uc_" + name
        self.functions[name] = function

    def bind(self, binding):
        scope = self.scopes[-1]
        if binding.name in scope:
            raise CompileError(binding.pos, "E02", f"'{binding.name}' already declared")
        binding.c_name = f"{binding.name}_{next(self.serial)}"
        while binding.c_name in self.reserved:
            binding.c_name = f"{binding.name}_{next(self.serial)}"
        self.reserved.add(binding.c_name)
        scope[binding.name] = binding

    def lookup(self, name):
        for scope in reversed(self.scopes):
            if name.name in scope:
                return scope[name.name]
        if name.name in self.functions or name.name == "print":
            raise CompileError(name.pos, "E04", f"'{name.name}' is a function")
        raise CompileError(name.pos, "E01", f"'{name.name}' is not declared")

    def block(self, block, new_scope=True):
        if new_scope:
            self.scopes.append({})
        for statement in block.statements:
            self.statement(statement)
        if new_scope:
            self.scopes.pop()

    def statement(self, stmt):
        if isinstance(stmt, ast.Block):
            self.block(stmt)
        elif isinstance(stmt, ast.VarDecl):
            self.resolve_type(stmt.binding)
            value = self.expression(stmt.value)
            self.bind(stmt.binding)
            require(stmt.value.pos, stmt.binding.type, value)
        elif isinstance(stmt, ast.Assign):
            target = self.expression(stmt.target)
            require(stmt.value.pos, target, self.expression(stmt.value))
        elif isinstance(stmt, ast.If):
            require(stmt.condition.pos, BOOL, self.expression(stmt.condition))
            self.block(stmt.then)
            if stmt.otherwise:
                self.statement(stmt.otherwise)
        elif isinstance(stmt, ast.Loop):
            self.scopes.append({})
            if stmt.init:
                self.statement(stmt.init)
            if stmt.condition:
                require(stmt.condition.pos, BOOL, self.expression(stmt.condition))
            self.loop_depth += 1
            self.block(stmt.body)
            self.loop_depth -= 1
            if stmt.step:
                self.statement(stmt.step)
            self.scopes.pop()
        elif isinstance(stmt, ast.Jump):
            if not self.loop_depth:
                raise CompileError(stmt.pos, "E06", f"{stmt.keyword} outside a loop")
        elif isinstance(stmt, ast.Return):
            if stmt.value is None:
                require(stmt.pos, self.result, VOID)
            elif self.result == VOID:
                raise CompileError(stmt.pos, "E04", "a void function cannot return a value")
            else:
                require(stmt.value.pos, self.result, self.expression(stmt.value))
        elif isinstance(stmt, ast.Defer):
            self.expression(stmt.call)
        else:
            self.expression(stmt)

    def expression(self, expr):
        if isinstance(expr, ast.Literal):
            if expr.kind == "string":
                raise CompileError(expr.pos, "E04", "strings are only allowed in print")
            expr.type = Type(expr.kind, self.unit(expr.unit) if expr.unit else Unit())
        elif isinstance(expr, ast.Name):
            expr.binding = self.lookup(expr)
            expr.binding.used = True
            expr.type = expr.binding.type
        elif isinstance(expr, ast.Call):
            expr.type = self.call(expr)
        elif isinstance(expr, ast.Unary):
            operand = self.expression(expr.operand)
            if expr.op == "!":
                require(expr.pos, BOOL, operand)
            elif operand.kind not in ("int", "double"):
                raise CompileError(expr.pos, "E04", f"cannot negate {operand}")
            expr.type = operand
        else:
            expr.type = self.binary(expr)
        return expr.type

    def call(self, call):
        name = call.name
        if any(name in scope for scope in self.scopes):
            raise CompileError(call.pos, "E04", f"'{name}' is not callable")
        call.function = self.functions.get(name)
        if call.function is None and name != "print":
            raise CompileError(call.pos, "E01", f"'{name}' is not declared")
        arity = 1 if name == "print" else len(call.function.params)
        if len(call.args) != arity:
            raise CompileError(call.pos, "E05", f"'{name}' expects {arity} arguments, got {len(call.args)}")
        if name == "print":
            arg = call.args[0]
            if isinstance(arg, ast.Literal) and arg.kind == "string":
                arg.type = STRING
            elif self.expression(arg) == VOID:
                raise CompileError(arg.pos, "E04", "cannot print void")
            return VOID
        for param, arg in zip(call.function.params, call.args):
            require(arg.pos, param.type, self.expression(arg))
        return call.function.type

    def binary(self, expr):
        left = self.expression(expr.left)
        right = self.expression(expr.right)
        op = expr.op
        if op in ("&&", "||"):
            require(expr.pos, BOOL, left)
            require(expr.pos, BOOL, right)
            return BOOL
        if op in ("==", "!=") and left == right == BOOL:
            return BOOL
        if op == "%":
            if left == right == INT:
                return INT
            raise CompileError(expr.pos, "E04", "remainder requires two integers")
        if left.kind not in ("int", "double") or right.kind not in ("int", "double"):
            raise CompileError(expr.pos, "E04", f"cannot apply {op} to {left} and {right}")
        if op in ("*", "/"):
            if left == right == INT:
                return INT
            return Type("double", left.unit.combine(right.unit, -1 if op == "/" else 1))
        if left.unit != right.unit:
            if left.kind == right.kind == "double":
                action = {"+": "add", "-": "subtract"}.get(op, "compare")
                raise CompileError(expr.pos, "E03", f"cannot {action} [{left.unit}] and [{right.unit}]")
            mismatch(expr.pos, left, right)
        if op in ("+", "-"):
            return right if left == INT else left
        return BOOL
