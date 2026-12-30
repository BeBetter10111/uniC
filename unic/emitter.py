"""Translate a checked AST to C11."""

from itertools import count

from . import model as ast
from .model import BOOL, DOUBLE, INT, STRING, VOID


def expression(expr):
    if isinstance(expr, ast.Name):
        return expr.binding.c_name
    if isinstance(expr, ast.Literal):
        if expr.type == INT:
            # UniC integers are decimal, including those with leading zeros.
            return expr.text.lstrip("0") or "0"
        return expr.text
    if isinstance(expr, ast.Unary):
        return f"({expr.op}{expression(expr.operand)})"
    if isinstance(expr, ast.Binary):
        return f"({expression(expr.left)} {expr.op} {expression(expr.right)})"
    args = [expression(arg) for arg in expr.args]
    if expr.function:
        return f"{expr.function.c_name}({', '.join(args)})"
    value = args[0]
    kind = expr.args[0].type
    if kind == STRING:
        return f"puts({value})"
    if kind == BOOL:
        return f'puts({value} ? "true" : "false")'
    fmt = "%d" if kind == INT else "%g"
    if kind.kind == "double" and kind != DOUBLE:
        fmt += f" {kind.unit}"
    return f'printf("{fmt}\\n", {value})'


def simple(stmt):
    if stmt is None:
        return ""
    if isinstance(stmt, ast.VarDecl):
        binding = stmt.binding
        return f"{binding.type.kind} {binding.c_name} = {expression(stmt.value)}"
    if isinstance(stmt, ast.Assign):
        return f"{expression(stmt.target)} = {expression(stmt.value)}"
    if isinstance(stmt, ast.Call):
        return expression(stmt)
    return f"(void)({expression(stmt)})"


def signature(function):
    params = []
    for param in function.params:
        name = "" if function.body is None else " " + param.c_name
        params.append(param.type.kind + name)
    return f"{function.type.kind} {function.c_name}({', '.join(params) or 'void'})"


class Emitter:
    def __init__(self, reserved):
        self.reserved = reserved
        self.lines = []
        self.indent = 0
        self.pending = []
        self.loop_starts = []
        self.temps = count(1)

    def line(self, text=""):
        self.lines.append("    " * self.indent + text if text else "")

    def emit(self, program):
        functions = [decl for decl in program if isinstance(decl, ast.Function)]
        self.line("#include <stdio.h>")
        self.line("#include <stdbool.h>")
        self.line()
        for function in functions:
            self.line(signature(function) + ";")
        for function in functions:
            if function.body is not None:
                self.line()
                self.result = function.type
                self.block(function.body, signature(function))
        return "\n".join(self.lines) + "\n"

    def cleanup(self, start):
        for call in reversed(self.pending[start:]):
            self.line(expression(call) + ";")

    def block(self, block, header=""):
        self.line((header + " " if header else "") + "{")
        self.indent += 1
        start = len(self.pending)
        for stmt in block.statements:
            if isinstance(stmt, ast.Defer):
                self.pending.append(stmt.call)
            else:
                self.statement(stmt)
            if isinstance(stmt, (ast.Return, ast.Jump)):
                break
        else:
            self.cleanup(start)
        del self.pending[start:]
        self.indent -= 1
        self.line("}")

    def statement(self, stmt):
        if isinstance(stmt, ast.Block):
            self.block(stmt)
        elif isinstance(stmt, ast.If):
            self.block(stmt.then, f"if ({expression(stmt.condition)})")
            if isinstance(stmt.otherwise, ast.If):
                self.line("else")
                self.statement(stmt.otherwise)
            elif stmt.otherwise:
                self.block(stmt.otherwise, "else")
        elif isinstance(stmt, ast.Loop):
            condition = expression(stmt.condition) if stmt.condition else ""
            if stmt.is_for:
                # A step declaration has no subsequent reads in the header.
                step = stmt.step.value if isinstance(stmt.step, ast.VarDecl) else stmt.step
                header = f"for ({simple(stmt.init)}; {condition}; {simple(step)})"
            else:
                header = f"while ({condition})"
            self.loop_starts.append(len(self.pending))
            self.block(stmt.body, header)
            self.loop_starts.pop()
        elif isinstance(stmt, ast.Jump):
            self.cleanup(self.loop_starts[-1])
            self.line(stmt.keyword + ";")
        elif isinstance(stmt, ast.Return):
            value = expression(stmt.value) if stmt.value else ""
            if value and self.pending:
                temp = f"uc_return_{next(self.temps)}"
                self.line(f"{self.result.kind} {temp} = {value};")
                while temp in self.reserved:
                    temp = f"uc_return_{next(self.temps)}"
                value = temp
            self.cleanup(0)
            self.line(f"return {value};" if value else "return;")
        else:
            self.line(simple(stmt) + ";")
            if isinstance(stmt, ast.VarDecl) and not stmt.binding.used:
                self.line(f"(void){stmt.binding.c_name};")
