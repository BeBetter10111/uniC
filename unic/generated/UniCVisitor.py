# Generated from UniC.g4 by ANTLR 4.13.2
from antlr4 import *
if "." in __name__:
    from .UniCParser import UniCParser
else:
    from UniCParser import UniCParser

# This class defines a complete generic visitor for a parse tree produced by UniCParser.

class UniCVisitor(ParseTreeVisitor):

    # Visit a parse tree produced by UniCParser#program.
    def visitProgram(self, ctx:UniCParser.ProgramContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by UniCParser#topDecl.
    def visitTopDecl(self, ctx:UniCParser.TopDeclContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by UniCParser#unitDecl.
    def visitUnitDecl(self, ctx:UniCParser.UnitDeclContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by UniCParser#externDecl.
    def visitExternDecl(self, ctx:UniCParser.ExternDeclContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by UniCParser#funcDecl.
    def visitFuncDecl(self, ctx:UniCParser.FuncDeclContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by UniCParser#params.
    def visitParams(self, ctx:UniCParser.ParamsContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by UniCParser#param.
    def visitParam(self, ctx:UniCParser.ParamContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by UniCParser#type.
    def visitType(self, ctx:UniCParser.TypeContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by UniCParser#unitExpr.
    def visitUnitExpr(self, ctx:UniCParser.UnitExprContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by UniCParser#unitFactor.
    def visitUnitFactor(self, ctx:UniCParser.UnitFactorContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by UniCParser#unitAtom.
    def visitUnitAtom(self, ctx:UniCParser.UnitAtomContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by UniCParser#block.
    def visitBlock(self, ctx:UniCParser.BlockContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by UniCParser#BlockStmt.
    def visitBlockStmt(self, ctx:UniCParser.BlockStmtContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by UniCParser#SimpleStmt.
    def visitSimpleStmt(self, ctx:UniCParser.SimpleStmtContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by UniCParser#IfElse.
    def visitIfElse(self, ctx:UniCParser.IfElseContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by UniCParser#While.
    def visitWhile(self, ctx:UniCParser.WhileContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by UniCParser#For.
    def visitFor(self, ctx:UniCParser.ForContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by UniCParser#Defer.
    def visitDefer(self, ctx:UniCParser.DeferContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by UniCParser#Return.
    def visitReturn(self, ctx:UniCParser.ReturnContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by UniCParser#Break.
    def visitBreak(self, ctx:UniCParser.BreakContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by UniCParser#Continue.
    def visitContinue(self, ctx:UniCParser.ContinueContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by UniCParser#ifStmt.
    def visitIfStmt(self, ctx:UniCParser.IfStmtContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by UniCParser#VarDecl.
    def visitVarDecl(self, ctx:UniCParser.VarDeclContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by UniCParser#Assign.
    def visitAssign(self, ctx:UniCParser.AssignContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by UniCParser#ExprStmt.
    def visitExprStmt(self, ctx:UniCParser.ExprStmtContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by UniCParser#call.
    def visitCall(self, ctx:UniCParser.CallContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by UniCParser#Or.
    def visitOr(self, ctx:UniCParser.OrContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by UniCParser#MulDiv.
    def visitMulDiv(self, ctx:UniCParser.MulDivContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by UniCParser#AddSub.
    def visitAddSub(self, ctx:UniCParser.AddSubContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by UniCParser#Equal.
    def visitEqual(self, ctx:UniCParser.EqualContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by UniCParser#Lit.
    def visitLit(self, ctx:UniCParser.LitContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by UniCParser#Var.
    def visitVar(self, ctx:UniCParser.VarContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by UniCParser#And.
    def visitAnd(self, ctx:UniCParser.AndContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by UniCParser#CallExpr.
    def visitCallExpr(self, ctx:UniCParser.CallExprContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by UniCParser#Compare.
    def visitCompare(self, ctx:UniCParser.CompareContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by UniCParser#Pipe.
    def visitPipe(self, ctx:UniCParser.PipeContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by UniCParser#Unary.
    def visitUnary(self, ctx:UniCParser.UnaryContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by UniCParser#Paren.
    def visitParen(self, ctx:UniCParser.ParenContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by UniCParser#literal.
    def visitLiteral(self, ctx:UniCParser.LiteralContext):
        return self.visitChildren(ctx)



del UniCParser