"""Build the source AST, lowering pipe expressions to ordinary calls."""

from antlr4 import CommonTokenStream, InputStream
from antlr4.error.ErrorListener import ErrorListener

from . import model as ast
from .generated.UniCLexer import UniCLexer
from .generated.UniCParser import UniCParser
from .generated.UniCVisitor import UniCVisitor


def position(token):
    return ast.Position(token.line, token.column + 1)


class SyntaxErrors(ErrorListener):
    def syntaxError(self, recognizer, offendingSymbol, line, column, msg, e):
        raise ast.CompileError(ast.Position(line, column + 1), "E00", msg)


def parse(source: str) -> ast.Program:
    lexer = UniCLexer(InputStream(source))
    parser = UniCParser(CommonTokenStream(lexer))
    for recognizer in (lexer, parser):
        recognizer.removeErrorListeners()
        recognizer.addErrorListener(SyntaxErrors())
    return Builder().visit(parser.program())


class Builder(UniCVisitor):
    def visitProgram(self, ctx):
        return [self.visit(decl) for decl in ctx.topDecl()]

    def visitUnitDecl(self, ctx):
        name = ctx.ID().symbol
        definition = self.visit(ctx.unitExpr()) if ctx.unitExpr() else None
        return ast.UnitDecl(position(name), name.text, definition)

    def visitUnitExpr(self, ctx):
        right = self.visit(ctx.unitFactor())
        if ctx.unitExpr() is None:
            return right
        op = ctx.getChild(1).symbol
        return ast.UnitExpr(position(op), op.text, self.visit(ctx.unitExpr()), right)

    def visitUnitFactor(self, ctx):
        atom = self.visit(ctx.unitAtom())
        if ctx.INT():
            sign = -1 if ctx.getChildCount() == 4 else 1
            atom.power *= sign * int(ctx.INT().getText())
        return atom

    def visitUnitAtom(self, ctx):
        if ctx.unitExpr():
            return self.visit(ctx.unitExpr())
        return ast.UnitExpr(position(ctx.start), ctx.getText())

    def visitType(self, ctx):
        unit = self.visit(ctx.unitExpr()) if ctx.unitExpr() else None
        return ast.TypeSyntax(position(ctx.start), ctx.start.text, unit)

    def visitParam(self, ctx):
        name = ctx.ID().symbol
        return ast.Binding(position(name), name.text, self.visit(ctx.type_()))

    def visitFuncDecl(self, ctx):
        return self.function(ctx, self.visit(ctx.block()))

    def visitExternDecl(self, ctx):
        return self.function(ctx, None)

    def function(self, ctx, body):
        name = ctx.ID().symbol
        params = [self.visit(p) for p in ctx.params().param()] if ctx.params() else []
        return ast.Function(position(name), name.text, self.visit(ctx.type_()), params, body)

    def visitBlock(self, ctx):
        return ast.Block(position(ctx.start), [self.visit(s) for s in ctx.stmt()])

    def visitSimpleStmt(self, ctx):
        return self.visit(ctx.simple())

    def visitVarDecl(self, ctx):
        binding = self.visitParam(ctx)
        return ast.VarDecl(binding.pos, binding, self.visit(ctx.expr()))

    def visitAssign(self, ctx):
        name = ctx.ID().symbol
        target = ast.Name(position(name), name.text)
        return ast.Assign(target.pos, target, self.visit(ctx.expr()))

    def visitIfStmt(self, ctx):
        blocks = ctx.block()
        other = None
        if ctx.ifStmt():
            other = self.visit(ctx.ifStmt())
        elif len(blocks) == 2:
            other = self.visit(blocks[1])
        return ast.If(position(ctx.start), self.visit(ctx.expr()), self.visit(blocks[0]), other)

    def visitWhile(self, ctx):
        return ast.Loop(position(ctx.start), self.visit(ctx.expr()), self.visit(ctx.block()))

    def visitFor(self, ctx):
        init = step = None
        for simple in ctx.simple():
            if simple is ctx.getChild(2):
                init = self.visit(simple)
            else:
                step = self.visit(simple)
        condition = self.visit(ctx.expr()) if ctx.expr() else None
        return ast.Loop(position(ctx.start), condition, self.visit(ctx.block()), True, init, step)

    def visitDefer(self, ctx):
        return ast.Defer(position(ctx.start), self.visit(ctx.call()))

    def visitReturn(self, ctx):
        value = self.visit(ctx.expr()) if ctx.expr() else None
        return ast.Return(position(ctx.start), value)

    def visitBreak(self, ctx):
        return ast.Jump(position(ctx.start), ctx.start.text)

    visitContinue = visitBreak

    def visitCall(self, ctx):
        name = ctx.ID().symbol
        return ast.Call(position(name), name.text, [self.visit(arg) for arg in ctx.expr()])

    def visitPipe(self, ctx):
        call = self.visit(ctx.call())
        call.args.insert(0, self.visit(ctx.expr()))
        return call

    def visitVar(self, ctx):
        return ast.Name(position(ctx.start), ctx.start.text)

    def visitParen(self, ctx):
        return self.visit(ctx.expr())

    def visitUnary(self, ctx):
        return ast.Unary(position(ctx.op), ctx.op.text, self.visit(ctx.expr()))

    def visitMulDiv(self, ctx):
        op = ctx.getChild(1).symbol
        return ast.Binary(position(op), op.text, self.visit(ctx.expr(0)), self.visit(ctx.expr(1)))

    visitAddSub = visitCompare = visitEqual = visitAnd = visitOr = visitMulDiv

    def visitLiteral(self, ctx):
        unit = None
        if ctx.FLOAT():
            kind = "double"
            if ctx.unitExpr():
                unit = self.visit(ctx.unitExpr())
            elif ctx.ID():
                name = ctx.ID().symbol
                unit = ast.UnitExpr(position(name), name.text)
        elif ctx.INT():
            kind = "int"
        elif ctx.STRING():
            kind = "string"
        else:
            kind = "bool"
        return ast.Literal(position(ctx.start), ctx.start.text, kind, unit)
