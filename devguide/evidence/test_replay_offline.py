"""Regression control for the dedicated study command, ModelMT #2."""

import os
import subprocess
import sys
from pathlib import Path

import pytest


@pytest.mark.parametrize("options", [(), ("--with-model-cases",), ("--with-modelmt",)])
def test_reduced_selection_cannot_certify_the_original_file_study(tmp_path, options):
    environment = dict(
        os.environ,
        PYTEST_ADDOPTS="-k strict_thresholds",
        MODELMT_SAMPLE=str(tmp_path / "missing"),
        MODELMT_MOLSYSMT=str(tmp_path / "missing"),
        MODELMT_VIABLEMT=str(tmp_path / "missing"),
    )
    check = subprocess.run(
        [sys.executable, str(Path(__file__).with_name("replay_offline.py")), *options],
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
    for case in (
        "test_boltz_archive_associations",
        "test_esm2_question_with_invented_layers",
        "test_admet_saved_batches",
    ):
        assert (case in check.stderr) == ("--with-model-cases" in options)
    for case in (
        "test_modelmt_receives_deposit",
        "test_modelmt_receives_empty_archive",
        "test_saved_reference_rejects_another_import",
        "test_associations_before_archiving",
        "test_audit_request_in_fresh_process",
        "test_receive_deposit_in_fresh_process",
    ):
        assert (case in check.stderr) == ("--with-modelmt" in options)
