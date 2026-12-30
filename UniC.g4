grammar UniC;

program    : topDecl+ EOF ;
topDecl    : unitDecl | externDecl | funcDecl ;
unitDecl   : 'unit' ID ('=' unitExpr)? ';' ;
externDecl : 'extern' type ID '(' params? ')' ';' ;
funcDecl   : type ID '(' params? ')' block ;
params     : param (',' param)* ;
param      : type ID ;
type       : 'int' | 'bool' | 'void'
           | 'double' ('<' unitExpr '>')?
           ;
unitExpr   : unitExpr ('*' | '/') unitFactor
           | unitFactor
           ;
unitFactor : unitAtom ('^' '-'? INT)? ;
unitAtom   : ID | INT | '(' unitExpr ')' ;
block      : '{' stmt* '}' ;
stmt       : block                                  # BlockStmt
           | simple ';'                             # SimpleStmt
           | ifStmt                                 # IfElse
           | 'while' '(' expr ')' block             # While
           | 'for' '(' simple? ';' expr? ';' simple? ')' block  # For
           | 'defer' call ';'                       # Defer
           | 'return' expr? ';'                     # Return
           | 'break' ';'                            # Break
           | 'continue' ';'                         # Continue
           ;
ifStmt     : 'if' '(' expr ')' block ('else' (ifStmt | block))? ;
simple     : type ID '=' expr                       # VarDecl
           | ID '=' expr                            # Assign
           | expr                                   # ExprStmt
           ;
call       : ID '(' (expr (',' expr)*)? ')' ;
expr       : call                                   # CallExpr
           | literal                                # Lit
           | ID                                     # Var
           | '(' expr ')'                           # Paren
           | op=('-' | '!') expr                    # Unary
           | expr op=('*' | '/' | '%') expr         # MulDiv
           | expr op=('+' | '-') expr               # AddSub
           | expr op=('<' | '<=' | '>' | '>=') expr # Compare
           | expr op=('==' | '!=') expr             # Equal
           | expr '&&' expr                         # And
           | expr '||' expr                         # Or
           | expr '|>' call                         # Pipe
           ;
literal    : INT
           | FLOAT ('#' (ID | '(' unitExpr ')'))?
           | 'true' | 'false'
           | STRING
           ;
ID         : [a-zA-Z_] [a-zA-Z_0-9]* ;
FLOAT      : [0-9]+ '.' [0-9]+ ;
INT        : [0-9]+ ;
STRING     : '"' (~["\\\r\n] | '\\' .)* '"' ;
WS         : [ \t\r\n]+ -> skip ;
LINE_COMMENT  : '//' ~[\r\n]* -> skip ;
BLOCK_COMMENT : '/*' .*? '*/' -> skip ;
