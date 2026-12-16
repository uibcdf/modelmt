"""Regression control for the dedicated study command, ModelMT #2."""

import os
import subprocess
import sys
from pathlib import Path


def test_reduced_selection_cannot_certify_the_original_file_study(tmp_path):
    environment = dict(
        os.environ,
        PYTEST_ADDOPTS="-k strict_thresholds",
        MODELMT_SAMPLE=str(tmp_path / "missing"),
    )
    check = subprocess.run(
        [sys.executable, str(Path(__file__).with_name("replay_offline.py"))],
        cwd=tmp_path,
        env=environment,
        capture_output=True,
        text=True,
        timeout=45,
        check=False,
    )
    assert check.returncode != 0
    assert "Incomplete or repeated study checks" in check.stderr
    assert "test_same_prediction_two_reference_copies" in check.stderr
    assert "test_preserve_provider_discrepancy_and_pae_direction" in check.stderr
    assert "test_strict_thresholds_and_empty_denominator" not in check.stderr
