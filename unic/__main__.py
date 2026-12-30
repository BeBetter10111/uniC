import argparse
import sys
from pathlib import Path

from .compiler import compile_file
from .model import CompileError


def main():
    parser = argparse.ArgumentParser(description="Translate a UniC source file to C11.")
    parser.add_argument("source", help="UniC source file")
    parser.add_argument("-o", "--output", type=Path, help="destination C file")
    args = parser.parse_args()
    source = Path(args.source)
    output = args.output or source.with_suffix(".c")
    try:
        compile_file(source, output)
    except CompileError as error:
        print(f"{args.source}:{error}", file=sys.stderr)
        return 1
    except (OSError, ValueError) as error:
        print(f"{args.source}: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
