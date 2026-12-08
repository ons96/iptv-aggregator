"""Regression tests for validate.py CLI argument validation."""
from __future__ import annotations

import argparse
import importlib.util
import subprocess
import sys
from pathlib import Path


SCRIPT = Path(__file__).parent / "scripts" / "validate.py"
sys.path.insert(0, str(SCRIPT.parent))
SPEC = importlib.util.spec_from_file_location("iptv_validate", SCRIPT)
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


def test_positive_int_accepts_positive_values():
    assert MODULE.positive_int("1") == 1
    assert MODULE.positive_int("30") == 30


def test_positive_int_rejects_zero_negative_and_non_integer():
    for value in ("0", "-1", "not-a-number"):
        try:
            MODULE.positive_int(value)
        except argparse.ArgumentTypeError:
            pass
        else:
            raise AssertionError(f"accepted invalid value: {value}")


def test_cli_rejects_invalid_bounds_before_opening_input():
    for option in ("--workers", "--timeout"):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "--in", "/tmp/iptv-missing-input", option, "0"],
            capture_output=True,
            text=True,
            check=False,
        )
        assert result.returncode == 2
        assert "must be at least 1" in result.stderr
        assert "No such file" not in result.stderr
