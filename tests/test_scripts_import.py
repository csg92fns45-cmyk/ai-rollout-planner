"""Every harness script and grader must start on its own, as the runbooks call it: from any folder,
with no PYTHONPATH. (fidelity_input.py once failed this, and the tests missed it because they import
with the paths already set.)"""

import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
# build_agents.py takes no arguments and rewrites the agent files, so it is checked by test_agents_current
SCRIPTS = sorted(p for p in [*ROOT.glob("scripts/*.py"), *ROOT.glob("evals/graders/*.py")] if p.name != "build_agents.py")


@pytest.mark.parametrize("script", SCRIPTS, ids=lambda p: p.name)
def test_script_imports_on_its_own(script, tmp_path):
    out = subprocess.run([sys.executable, "-I", str(script), "--help"], cwd=tmp_path, capture_output=True,
                         text=True, timeout=60, env={"PATH": "/usr/bin:/bin", "HOME": str(tmp_path),   # never the real key file
                              "AIRP_SESSIONS_DIR": str(tmp_path / "sessions")})                 # or the real sessions
    assert "Traceback" not in out.stderr, out.stderr[-500:]   # usage or a clean refusal, never a crash
