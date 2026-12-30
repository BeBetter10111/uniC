from pathlib import Path
import subprocess
import sys

import pytest

from unic.compiler import compile_file, compile_source
from unic.model import CompileError


# Each fixture includes the expected source position, including operator columns.
CASES = [
    ("empty", "", "E00", 1, 1),
    ("lexer", "int main(){\n @\n return 0;}", "E00", 2, 2),
    ("syntax", "int main(){\n int x = ;\n return 0;}", "E00", 2, 10),
    ("missing-braces", "int main(){\n if(true) return 1;\n return 0;}", "E00", 2, 11),
    ("unknown-var", "int main(){\n print(y);\n return 0;}", "E01", 2, 8),
    ("unknown-call", "int main(){\n f();\n return 0;}", "E01", 2, 2),
    ("for-scope", "int main(){for(int i=0;false;){}\n print(i);return 0;}", "E01", 2, 8),
    ("self-init", "int main(){\n int x=x;return 0;}", "E01", 2, 8),
    ("duplicate", "int main(){int x=1;\n int x=2;return 0;}", "E02", 2, 6),
    ("param-scope", "int f(int p){\n int p=1;return p;} int main(){return 0;}", "E02", 2, 6),
    ("unit-duplicate", "unit m;\nunit m;int main(){return 0;}", "E02", 2, 6),
    ("builtin", "int main(){return 0;}\nvoid print(){}", "E02", 2, 6),
    ("duplicate-function", "int main(){return 0;}\nint main(){return 0;}", "E02", 2, 5),
    ("unit-add", "unit m;unit s;int main(){\n print(1.0#m + 2.0#s);return 0;}", "E03", 2, 14),
    ("compare", "unit m;int main(){\n print(1.0#m == 1.0);return 0;}", "E03", 2, 14),
    ("assign", "unit m;int main(){double<m> d=1.0#m;\n d=2.0;return 0;}", "E03", 2, 4),
    ("arg", "unit m;void f(double<m> d){}int main(){\n f(2.0);return 0;}", "E03", 2, 4),
    ("return-unit", "unit m;double<m> f(){\n return 2.0;}int main(){return 0;}", "E03", 2, 9),
    ("int-unit", "unit m;int main(){\n print(2 + 1.0#m);return 0;}", "E04", 2, 10),
    ("int-to-dimensioned", "unit m;int main(){\n double<m> d=1;return 0;}", "E04", 2, 14),
    ("narrowing", "int main(){\n int i=1.5;return 0;}", "E04", 2, 8),
    ("condition", "int main(){\n while(1){}return 0;}", "E04", 2, 8),
    ("logic", "int main(){\n print(true && 1);return 0;}", "E04", 2, 13),
    ("remainder", "int main(){\n print(1.0 % 1.0);return 0;}", "E04", 2, 12),
    ("string", 'int main(){\n "done";return 0;}', "E04", 2, 2),
    ("void-variable", "int main(){\n void x=print(1);return 0;}", "E04", 2, 2),
    ("void-param", "int main(){return 0;}\nvoid f(void p){}", "E04", 2, 8),
    ("void-return", "int main(){return 0;}\nvoid f(){return 1;}", "E04", 2, 10),
    ("return", "int main(){\n return;}", "E04", 2, 2),
    ("call-variable", "int main(){int f=0;\n f();return 0;}", "E04", 2, 2),
    ("arity", "int main(){\n print(1,2);return 0;}", "E05", 2, 2),
    ("pipe-arity", "int main(){\n 1 |> print(2);return 0;}", "E05", 2, 7),
    ("break", "int main(){\n break;return 0;}", "E06", 2, 2),
    ("continue", "int main(){\n continue;return 0;}", "E06", 2, 2),
    ("missing-return", "int main(){return 0;}\nint f(){if(true){return 1;}}", "E07", 2, 5),
    ("loop-return", "int main(){return 0;}\nint f(){while(true){return 1;}}", "E07", 2, 5),
    ("unknown-unit", "int main(){\n print(1.0#m);return 0;}", "E08", 2, 12),
    ("late-unit", "int main(){\n print(1.0#m);return 0;}unit m;", "E08", 2, 12),
    ("bad-unit", "unit m;\nunit x=2*m;int main(){return 0;}", "E08", 2, 8),
    ("missing-main", "void f(){}", "E09", 1, 1),
    ("main-params", "unit m;\nint main(int x){return x;}", "E09", 2, 5),
    ("main-type", "unit m;\nvoid main(){}", "E09", 2, 6),
    ("extern-main", "unit m;\nextern int main();", "E09", 2, 12),
]


@pytest.mark.parametrize("name,source,code,line,column", CASES, ids=[case[0] for case in CASES])
def test_rejection(name, source, code, line, column, tmp_path):
    path = tmp_path / "program.uc"
    path.write_text(source)
    output = path.with_suffix(".c")
    with pytest.raises(CompileError) as failure:
        compile_file(path, output)
    assert str(failure.value).startswith(f"{line}:{column}: error {code}: ")
    assert not output.exists()


def test_cli_diagnostic(tmp_path):
    output = tmp_path / "invalid.c"
    result = subprocess.run(
        [sys.executable, "-m", "unic", "demo/invalid.uc", "-o", output],
        capture_output=True, text=True, timeout=30,
    )
    assert result.returncode == 1
    assert result.stdout == ""
    assert result.stderr == "demo/invalid.uc:6:21: error E03: cannot add [m] and [s]\n"
    assert not output.exists()


def test_existing_output_survives_error(tmp_path):
    path = tmp_path / "program.uc"
    path.write_text("int main(){}")
    output = tmp_path / "program.c"
    output.write_text("previous build")
    with pytest.raises(CompileError):
        compile_file(path, output)
    assert output.read_text() == "previous build"


def test_c_translation():
    c = compile_source(Path("demo/demo.uc").read_text())
    assert "double uc_force(double mass_1, double a_2)" in c
    assert "double<" not in c and "#kg" not in c
    assert 'printf("%g kg*m/s^2\\n", uc_force(70.0, 9.8));' in c
    assert c.index("int uc_return_1 = 0;") < c.index("log_close(log_3);") < c.index("return uc_return_1;")
