"""Optional check of the operation record returned by the MolSysMT reader."""

from importlib.util import find_spec
from pathlib import Path

import numpy as np
import pytest
from test_model_cases import _stage_archive
from test_reference import _coordinates


def test_recorda_capture_preserves_import(tmp_path, monkeypatch):
    manifest, pin = _stage_archive(tmp_path, monkeypatch)
    if find_spec("recorda") is None:
        pytest.skip("This comparison needs Recorda")
    journal = tmp_path / "journal"
    monkeypatch.setenv("RECORDA_JOURNAL_DIR", str(journal))
    import pyunitwizard as puw
    import recorda

    import modelmt.experimental as mmt

    plain = mmt.open_prediction(manifest, manifest_sha256=pin)
    captured, view = mmt.open_prediction(
        manifest, manifest_sha256=pin, return_recorda=True
    )
    assert Path(view.journal_path).resolve().is_relative_to(journal.resolve())
    assert recorda.inspect_operation(view.journal_path, view.operation_id) == view
    facts = view.operations[0]["outputs"]["structure_prediction"]
    assert facts["mode"] == "offline_read" and facts["externally_pinned"]
    assert facts["manifest_sha256"] == pin == captured.manifest_sha256
    assert facts["counts"] == {"missing": 1, "valid": 2, "invalid": 1}

    assert captured.result_id == plain.result_id
    assert captured.outcomes == plain.outcomes and captured.report == plain.report
    assert captured.candidates == plain.candidates and len(plain.candidates) == 2
    for key in plain.candidates:
        np.testing.assert_array_equal(
            _coordinates(plain.to_molsys(candidate_id=key)),
            _coordinates(captured.to_molsys(candidate_id=key)),
        )
        for metric in ("ptm", "plddt", "pae"):
            a = plain.get_confidence(candidate_id=key, metric=metric)
            b = captured.get_confidence(candidate_id=key, metric=metric)
            assert (a.status, a.axes, a.scale) == (b.status, b.axes, b.scale)
            if a.value is None:
                assert b.value is None
            elif metric == "pae":
                np.testing.assert_array_equal(
                    puw.get_value(a.value, to_unit="angstrom"),
                    puw.get_value(b.value, to_unit="angstrom"),
                )
            else:
                np.testing.assert_array_equal(a.value, b.value)
