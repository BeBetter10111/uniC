from pathlib import Path

from unic.model import Binary, Call, Unit
from unic.parser import parse


def test_proposal_ast():
    program = parse(Path("demo/demo.uc").read_text())
    assert [decl.name for decl in program] == [
        "m", "s", "kg", "N", "log_open", "log_close", "force", "main"
    ]
    call = program[-1].body.statements[-2]
    assert isinstance(call, Call) and call.name == "print"
    assert call.args[0].name == "force"
    assert [arg.text for arg in call.args[0].args] == ["70.0", "9.8"]


def test_pipe_precedence_and_position():
    call = parse("int main(){return 1 + 2 |> f(3) |> g();}")[0].body.statements[0].value
    assert call.name == "g"
    inner = call.args[0]
    assert inner.name == "f" and inner.args[1].text == "3"
    assert isinstance(inner.args[0], Binary) and inner.args[0].pos.column == 21


def test_unit_arithmetic():
    m, s, kg = Unit({"m": 1}), Unit({"s": 1}), Unit({"kg": 1})
    force = m.combine(kg).combine(s.raised(2), -1)
    assert str(force) == "kg*m/s^2"
    assert force.combine(force, -1) == Unit()
    assert str(s.raised(-1)) == "1/s"
    assert m.raised(0) == Unit()


def test_optional_for_parts():
    statements = parse("int main(){for(;;){} for(;true;f()){} for(f();;){} }")[0].body.statements
    assert statements[0].init is statements[0].condition is statements[0].step is None
    assert statements[1].init is None and statements[1].step.name == "f"
    assert statements[2].init.name == "f" and statements[2].step is None
