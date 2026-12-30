# UniC

UniC v0.1 translates a small C-like language into C11. It checks physical units at compile time, lowers pipes to function calls, and emits deferred cleanup at block exits.

## Setup

Use Python 3.10 or newer and GCC. Run commands from the repository root. The generated ANTLR parser is included.

**Windows PowerShell** with MSYS2 UCRT64 GCC installed in the default location

```powershell
python -m venv .venv
$env:PATH = "C:\msys64\ucrt64\bin;$env:PATH"
$py = ".\.venv\Scripts\python.exe"
& $py -m pip install -r requirements-dev.txt
gcc --version
& $py -m pytest -q
```

If MSYS2 supplies a different Python, use the full path to your preferred Python executable when creating the environment. On a Windows host that blocks running freshly compiled executables, use `& $py -m pytest -q --compile-only` for the build and diagnostic checks. Use an Ubuntu environment for the execution checks.

**Linux** with Python, venv, and GCC installed

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-dev.txt
gcc --version
python -m pytest -q
```

For compiler use alone, install from `requirements.txt`. The CLI translates one file at a time.

```sh
python -m unic demo/demo.uc
python -m unic demo/demo.uc -o program.c
gcc -std=c11 -Wall program.c demo/log.c -o program
```

In PowerShell, replace `python` with `& $py` and run `.\program.exe`. On Linux, run `./program`. The default destination is the source path with a `.c` extension. The compiler returns 1 on failure and prints a diagnostic to stderr. A failed translation leaves an existing destination intact.

## Project guide

- [Language specification](LANGUAGE.md) and [ANTLR grammar](UniC.g4)
- [Live demo and speaker cues](demo/README.md)
- [Compiler entry point](unic/compiler.py), [AST](unic/model.py), [parser](unic/parser.py), [checker](unic/checker.py), and [C emitter](unic/emitter.py)
- [Valid programs](tests/test_programs.py), [invalid programs](tests/test_errors.py), and [AST tests](tests/test_ast.py)
- [Report in Word](submission/UniC-report.docx), [report in PDF](submission/UniC-report.pdf), and [slides](submission/UniC.pptx)

## Regenerate the parser

After editing `UniC.g4`, download the [ANTLR 4.13.2 complete JAR](https://www.antlr.org/download/antlr-4.13.2-complete.jar) into the project root and use Java 11 or newer.

```sh
java -jar antlr-4.13.2-complete.jar -Dlanguage=Python3 -visitor -no-listener -o unic/generated UniC.g4
python -m pytest -q
```

Keep the generated Python files with the grammar. Java is only needed for regeneration.
