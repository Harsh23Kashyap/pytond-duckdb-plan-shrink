import json
import math
import os
import subprocess
import sys

import pandas as pd
import pytest

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, "..", "src"))
import analysis  # noqa: E402
import pytond_repro as R  # noqa: E402


def test_agree_tolerates_float_noise_and_padding():
    a = pd.DataFrame({"x": [1.0, 2.0], "s": ["A ", "B"]})
    b = pd.DataFrame({"y": [1.0 + 1e-9, 2.0], "t": ["A", "B"]})
    assert R.agree(a, b)[0]


def test_agree_rejects_order_and_shape():
    a = pd.DataFrame({"x": [1.0, 2.0]})
    assert not R.agree(a, pd.DataFrame({"x": [2.0, 1.0]}))[0]
    assert not R.agree(a, pd.DataFrame({"x": [1.0]}))[0]


def _rows(speedups):
    return {f"q{i:02d}": {"query": f"q{i:02d}", "unopt_agree": True, "opt_agree": True,
                           "unopt_ms": [s * 10.0] * 5, "opt_ms": [10.0] * 5} for i, s in enumerate(speedups, 1)}


def test_endpoint_verdicts():
    old = _rows([1.5] * 22)
    assert analysis.endpoint(old, _rows([1.5] * 22))["verdict"] == "holds"
    shrink = analysis.endpoint(old, _rows([1.0 + 0.01 * i for i in range(22)]))
    assert shrink["verdict"] == "shrinks" and shrink["n"] == 22
    assert analysis.endpoint(old, _rows([3.0 + 0.01 * i for i in range(22)]))["verdict"] == "grows"


def test_endpoint_drops_disagreeing_queries():
    new = _rows([1.5] * 22)
    new["q05"]["opt_agree"] = False
    assert analysis.endpoint(_rows([1.5] * 22), new)["n"] == 21
    assert math.isclose(analysis.endpoint(_rows([1.5] * 22), new)["ratio"], 1.0)


def test_run_eval_refuses_without_valid_seal(tmp_path):
    seal = os.path.join(R.PKG, "results", "freeze.json")
    if not os.path.exists(seal):
        pytest.skip("not sealed yet")
    record = json.load(open(seal))
    assert "scripts/run_eval.py" in record["files"]
    proc = subprocess.run([sys.executable, "-c", "import sys; sys.path.insert(0, 'src'); from prt_shim import check_seal; "
                           "print(check_seal('.'))"], cwd=R.PKG, capture_output=True, text=True)
    assert proc.stdout.strip() == "[]"


def test_open_new_refuses_overwrite(tmp_path):
    from prt_shim import open_new
    p = tmp_path / "a.txt"
    with open_new(str(p)) as f:
        f.write("x")
    with pytest.raises(FileExistsError):
        open_new(str(p))
