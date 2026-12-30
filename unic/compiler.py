"""Public API for translating a single UniC source file."""

from pathlib import Path
from tempfile import NamedTemporaryFile

from .checker import Checker
from .emitter import Emitter
from .parser import parse


def compile_source(source: str) -> str:
    program = parse(source)
    checker = Checker()
    checker.check(program)
    return Emitter(checker.reserved).emit(program)


def compile_file(source: Path, output: Path) -> None:
    if source.resolve() == output.resolve():
        raise ValueError("source and destination must be different files")
    code = compile_source(source.read_text(encoding="utf-8-sig"))
    with NamedTemporaryFile(dir=output.parent, delete=False) as temp:
        path = Path(temp.name)
        try:
            temp.write(code.encode("utf-8"))
            temp.close()
            path.replace(output)
        finally:
            temp.close()
            path.unlink(missing_ok=True)
