"""End-to-end cases from UniC source through GCC to observable behavior."""

import os
from pathlib import Path
import subprocess

import pytest

from unic.compiler import compile_file


DEMO = Path("demo")
CASES = [
    ("proposal", (DEMO / "demo.uc").read_text(), "10.4384 m/s\n686 kg*m/s^2\n", 0),
    ("integer", "int main(){print(08 + 2 * 3 - 5 / 2); print(10 % 3); return 0;}", "12\n1\n", 0),
    ("boolean", "int main(){print(!false && 1 < 2 || false); print(true != true); return 0;}",
     "true\nfalse\n", 0),
    ("string", r'int main(){print("100% \"done\""); return 0;}', '100% "done"\n', 0),
    ("forward", "int main(){print(f(2));return 0;} int f(int x){return x+1;}", "3\n", 0),
    ("recursion", """int fact(int n){if(n <= 1){return 1;} else {return n*fact(n-1);}}
        int main(){print(fact(5));return 0;}""", "120\n", 0),
    ("else-if", """int main(){if(false){print(1);} else if(true){print(2);}
        else {print(3);} return 0;}""", "2\n", 0),
    ("shadow", """int main(){int x=7; {int x=x+1; print(x);} print(x); return 0;}""", "8\n7\n", 0),
    ("while", """int main(){int i=0; while(i<5){i=i+1; if(i==2){continue;}
        if(i==4){break;} print(i);} return 0;}""", "1\n3\n", 0),
    ("empty-for", "int main(){for(;;){print(1);break;}return 0;}", "1\n", 0),
    ("for-header", """int main(){int i=9; for(int i=0;i<2;i=i+1){print(i);}
        print(i);return 0;}""", "0\n1\n9\n", 0),
    ("void", """void f(){print("done");return;} int main(){f();return 0;}""", "done\n", 0),
    ("conversion", """double half(double x){return x/2;} int main(){double x=3;
        print(half(5));print(x+2);print(x==3);return 0;}""", "2.5\n5\ntrue\n", 0),
    ("alias", """unit s;unit kg;unit m;unit N=kg*m/s^2;
        int main(){double<N> f=2.0#(m*kg/s^2);print(f);return 0;}""", "2 kg*m/s^2\n", 0),
    ("units", """unit m;unit s; int main(){double<m> m=3.0#m;
        print(2*m);print(m/1.0#m); print(2/1.0#s);return 0;}""", "6 m\n3\n2 1/s\n", 0),
    ("powers", """unit m;unit s; int main(){print(2.0#((m^-2)^-1/s^3));
        print(3.0#(m^0)); print(2.0#(1/s));return 0;}""", "2 m^2/s^3\n3\n2 1/s\n", 0),
    ("compare", "unit m;int main(){print(3.0#m>=2.0#m);print(1.0#m!=1.0#m);return 0;}",
     "true\nfalse\n", 0),
    ("pipe", """int f(int a,int b){return a-b;} int main(){1+5 |> f(2) |> f(1) |> print();
        return 0;}""", "3\n", 0),
    ("short-circuit", """bool f(){print("called");return true;}
        int main(){print(false && f());print(true || f());return 0;}""", "false\ntrue\n", 0),
    ("lifo", """int main(){{defer print(1); defer print(2); print(3);}return 0;}""", "3\n2\n1\n", 0),
    ("late-args", """int main(){int x=1;defer print(x);x=5;return 0;}""", "5\n", 0),
    ("shadow-return", """int main(){int x=1;defer print(x);{int x=2;defer print(x);return x;}}""",
     "2\n1\n", 2),
    ("return-order", """int f(){print(1);return 3;}int main(){defer print(2);return f();}""",
     "1\n2\n", 3),
    ("unreached", """int main(){if(true){return 0;}defer print(1);return 0;}""", "", 0),
    ("continue", """int main(){for(int i=0;i<3;i=i+1){defer print(i);
        if(i==1){continue;}print("body");}return 0;}""", "body\n0\n1\nbody\n2\n", 0),
    ("break", """int main(){defer print(4);while(true){defer print(2);
        {defer print(1);break;}}print(3);return 0;}""", "1\n2\n3\n4\n", 0),
    ("nested-loop", """int main(){for(int i=0;i<2;i=i+1){defer print(i);
        while(true){defer print(9);break;}print(8);}return 0;}""", "9\n8\n0\n9\n8\n1\n", 0),
    ("void-cleanup", """void f(){defer print(1);return;}void g(){defer print(2);}
        int main(){f();g();return 0;}""", "1\n2\n", 0),
    ("name-collision", """int f_1(){return 2;}int main(){int uc_f=7; int uc_return=1;
        defer print(uc_f); defer print(uc_return);return f_1();}""", "1\n7\n", 2),
    ("step-order", """int step(int i){print(8);return i+1;} int main(){
        for(int i=0;i<2;i=step(i)){defer print(i);continue;}return 0;}""", "0\n8\n1\n8\n", 0),
]


@pytest.mark.parametrize("name,source,stdout,status", CASES, ids=[case[0] for case in CASES])
def test_program(name, source, stdout, status, tmp_path, request):
    path = tmp_path / "program.uc"
    path.write_text(source, encoding="utf-8")
    c_file = path.with_suffix(".c")
    compile_file(path, c_file)
    binary = tmp_path / ("program.exe" if os.name == "nt" else "program")
    command = ["gcc", "-Wall", "-std=c11", str(c_file)]
    if name == "proposal":
        command.append(str(DEMO / "log.c"))
    build = subprocess.run(command + ["-o", str(binary)], capture_output=True, text=True, timeout=30)
    assert build.returncode == 0, build.stderr
    assert not build.stderr, build.stderr
    if request.config.getoption("--compile-only"):
        return

    result = subprocess.run([binary], capture_output=True, text=True, timeout=5)
    assert result.returncode == status
    assert result.stdout == stdout
    assert result.stderr == ("log opened\nlog closed\n" if name == "proposal" else "")
