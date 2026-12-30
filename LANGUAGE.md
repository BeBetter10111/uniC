# UniC language specification v0.1

The [ANTLR grammar](UniC.g4) defines the complete syntax. A program contains one or more unit declarations, external function declarations, or function definitions. It must define `int main()` with no parameters.

## Tokens and expressions

Identifiers start with an ASCII letter or underscore and continue with letters, underscores or digits. Integers are decimal digits. Floating-point literals have digits on both sides of the decimal point. Attach a unit with `#`, as in `5.0#m` or `9.8#(m/s^2)`. Double-quoted strings with C escapes are allowed only as the single argument to `print`. Whitespace, line comments starting with `//`, and block comments delimited by `/*` and `*/` separate tokens.

Reserved words are `unit extern int double bool void if else while for defer return break continue true false`. The built-in name `print` is reserved for calls.

From strongest to weakest, precedence is grouped expressions and calls, unary `-` and `!`, multiplication/division/remainder, addition/subtraction, ordering, equality, `&&`, `||`, then pipe. Binary operators associate to the left. A pipe must end in a call. The expression `a + b |> f(y) |> g()` means `g(f(a + b, y))`.

## Types and units

A base declaration such as `unit m;` introduces a dimension. An alias such as `unit N = kg*m/s^2;` names a combination of earlier units. Unit expressions allow parentheses, multiplication, division, and signed integer powers. The only integer atom is `1`. Unit names occupy a separate namespace and must precede each use.

A unit is a map from base names to nonzero integer exponents. Multiplication adds exponents, division subtracts them, and exponentiation scales them. Equal maps mean equal units. Thus `double<N>` and `double<kg*m/s^2>` are interchangeable. An empty map gives plain `double`. The expression `d / 1.0#m` removes metres from a distance.

| Operation | Operand types | Result |
| --- | --- | --- |
| `+ - * / %` | Two integers | `int`, with C integer division |
| `+ -` | Doubles with equal units | Same double type |
| `* /` | Doubles with units U and V | Double with U times V or U divided by V |
| Unary `-` | Integer or double | Operand type |
| `< <= > >=` | Two integers or doubles with equal units | `bool` |
| `== !=` | Two integers, two booleans, or doubles with equal units | `bool` |
| `! && ||` | Booleans | `bool`, with short-circuit evaluation |

An integer promotes to a dimensionless double in a double context. For a distance `d`, `2 * d` has units of distance and `2 + d` is an E04 type error. Assignments, arguments and returns require an exact match apart from integer promotion. A mismatch between two double units is E03.

## Declarations and control flow

Functions have typed parameters and a result of `int`, `bool`, `double` with an optional unit, or `void`. A void function may fall through or use `return;`. Every other function must return a value. The compiler collects signatures before checking bodies, permitting recursion and forward calls. An `extern` declaration supplies the signature of a C function. The compiler trusts it and the linker supplies the implementation.

Every variable has an initializer. Each block introduces a scope, with parameters in the function body scope. An inner declaration may shadow an outer name. Its initializer sees the outer binding. A name may be declared once per scope. A `for` header encloses the body. Its initializer runs once, the condition precedes each iteration, and the step runs after each completed iteration or `continue`. Omitted conditions mean true. A declaration in the step evaluates its initializer at step time.

The `if`, `while` and `for` conditions require `bool`. Bodies use braces. An `else` can introduce another `if`. A `break` leaves the innermost loop and a `continue` advances it. For return analysis, a block returns when it contains a return, a returning block, or an if/else with two returning branches. Loops never establish a guaranteed return.

## Deferred calls and output

A reached `defer f(a);` registers a call for the current block. At exit the calls run in reverse registration order, evaluating arguments at that point. Names refer to the declarations visible at the defer statement. A return evaluates its result first and then runs cleanup from inner blocks outward. A loop jump cleans up only the blocks it exits, including the loop body.

`print(x)` writes one value and a newline. Integers use decimal notation, booleans use `true` or `false`, and strings print as text. Doubles use C's `%g` format. A nonempty unit follows a space, with positive powers first and negative powers after a slash. Each group sorts base names alphabetically and joins them with `*`. A denominator alone uses `1` as numerator. Examples include `686 kg*m/s^2` and `2 1/s`.

## C translation and diagnostics

Units disappear from generated types and values. The compiler emits fixed unit text for printing. External names and `main` retain their spelling. Other functions receive the prefix `uc_`, and variables receive unique numeric suffixes. The compiler avoids collisions with external symbols. It saves a return expression before running deferred calls.

Diagnostics use `file:line:column: error CODE: message`. Positions start at 1. Operator errors point to the operator. Compilation stops at the first error before writing C.

| Code | Meaning |
| --- | --- |
| E00 | Lexical or grammatical error |
| E01 | Undeclared name |
| E02 | Duplicate declaration in one scope or redefinition of print |
| E03 | Mismatched units on two doubles |
| E04 | Incompatible types or invalid use of void or a string |
| E05 | Incorrect argument count |
| E06 | Break or continue outside a loop |
| E07 | A non-void function may fall through |
| E08 | Undeclared unit or integer unit atom other than 1 |
| E09 | Missing or incorrect main definition |
