import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import verify_zero_float as vzf


def test_c01_exact_torus_rg_and_telescoping():
    res = vzf.cert_c01_exact_torus_rg_and_telescoping()
    assert res["status"] == "PASS"
    assert res["checks"] >= 500


def test_c02_u1_minorization_and_exponent():
    res = vzf.cert_c02_u1_minorization_and_exponent()
    assert res["status"] == "PASS"
    assert res["checks"] >= 10


def test_c03_su2_and_so3_minorization_and_exponents():
    res = vzf.cert_c03_su2_and_so3_minorization_and_exponents()
    assert res["status"] == "PASS"
    assert res["checks"] >= 21


def test_c04_wilson_u1_torus_freezing():
    res = vzf.cert_c04_wilson_u1_torus_freezing()
    assert res["status"] == "PASS"
    assert res["checks"] >= 12


def test_c05_wilson_so3_torus_freezing():
    res = vzf.cert_c05_wilson_so3_torus_freezing()
    assert res["status"] == "PASS"
    assert res["checks"] >= 12


def test_c06_ast_and_lean_axiom_audit():
    res = vzf.cert_c06_ast_and_lean_axiom_audit()
    assert res["status"] == "PASS"
    assert res["ast_audit"] == [0, 0, 0]
    assert res["lean_audited_theorems"] == 31


def test_cli_end_to_end():
    proc = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "verify_zero_float.py")],
        capture_output=True,
        text=True,
        check=True,
    )
    assert '"overall": "PASS_INTERVAL_AND_EXACT_Q"' in proc.stdout
    assert '"lean_audited_theorems": 31' in proc.stdout
