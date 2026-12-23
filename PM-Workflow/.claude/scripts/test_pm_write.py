"""Self-check for the open-question gates. Run: python .claude/scripts/test_pm_write.py"""
import tempfile
from argparse import Namespace as A
from pathlib import Path

import pm_write as w


def refused(fn, args):
    try:
        fn(args)
    except SystemExit:
        return True
    return False


with tempfile.TemporaryDirectory() as tmp:
    w.PROJECTS = Path(tmp)
    d = w.PROJECTS / "t"
    d.mkdir()
    log, f = d / "log.md", d / "02-context.md"
    log.write_text("", encoding="utf-8")
    gate = A(project="t", n=0, state="approved", note="ok")

    assert refused(w.cmd_gate, gate), "missing file must block"
    f.write_text("- [Open question] who pays?\n", encoding="utf-8")
    assert refused(w.cmd_gate, gate), "open question must block"
    assert log.read_text(encoding="utf-8") == ""

    f.write_text("- [later: stage 4] who pays?\n<!-- [open question] legend -->\n", encoding="utf-8")
    w.cmd_gate(gate)
    assert "GATE 0: APPROVED" in log.read_text(encoding="utf-8")
    assert refused(w.cmd_later, A(project="t", n=4))
    w.cmd_later(A(project="t", n=3))

print("ok")
