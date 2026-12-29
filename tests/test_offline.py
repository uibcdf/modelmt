"""Small offline controls independent of a local MolSysMT installation."""

import subprocess
import sys
from importlib.machinery import ModuleSpec
from types import ModuleType, SimpleNamespace
from unittest.mock import Mock

import numpy as np
import pytest

from modelmt import experimental as mmt
from modelmt.exceptions import EvidenceError, MissingReaderError
from modelmt.experimental.assessment import _compare
from modelmt.experimental.prediction import _receive


def _check_in_fresh_process(code, *args):
    flags = ["-P"] if sys.flags.safe_path else []
    result = subprocess.run(
        [sys.executable, *flags, "-B", "-c", code, *args],
        text=True,
        capture_output=True,
        timeout=20,
        check=False,
    )
    assert result.returncode == 0, result.stderr


def test_optional_route_stays_off_until_requested():
    _check_in_fresh_process("""
import sys
from modelmt import experimental as mmt
from modelmt.exceptions import MissingReaderError
assert not {'molsysmt','boltz','torch','jax'}.intersection(sys.modules)
sys.modules['molsysmt'] = None
try:
    mmt.open_prediction('unused', manifest_sha256='a'*64)
except MissingReaderError as error:
    assert 'molsysmt' in str(error)
    assert 'pip install' not in str(error) and 'conda install' not in str(error)
else:
    raise AssertionError('Expected a missing reader diagnostic')
""")


def test_discoverable_reader_preserves_missing_internal_import(tmp_path):
    package = tmp_path / "molsysmt"
    package.mkdir()
    (package / "__init__.py").write_text("import molsysmt._missing_test_backend\n")
    _check_in_fresh_process(
        """
import sys
from importlib.util import find_spec
from pathlib import Path
import pytest
from modelmt import experimental as mmt

sys.path.insert(0, sys.argv[1])
assert Path(find_spec("molsysmt").origin) == Path(sys.argv[1]) / "molsysmt/__init__.py"
support = mmt.get_capabilities("modelmt/boltz-2-archive@1")
assert support.reader_discoverable is True and support.readable is None
assert support.reasons == ("reader_and_files_unchecked",)
assert "molsysmt" not in sys.modules

with pytest.raises(ModuleNotFoundError) as archive:
    mmt.open_prediction("unused", manifest_sha256="a" * 64)
with pytest.raises(ModuleNotFoundError) as assessment:
    mmt.assess(
        object(), reference=object(), model_id="a", reference_id="b",
        mapping=[mmt.SiteMatch("s", 0, 0, "r")],
    )
assert archive.value.name == assessment.value.name == "molsysmt._missing_test_backend"
""",
        str(tmp_path),
    )


@pytest.fixture
def provider(monkeypatch):
    provider = ModuleType("molsysmt")
    provider.__spec__ = ModuleSpec("molsysmt", loader=None)
    provider.__version__ = "fixture"
    provider.build = SimpleNamespace()
    monkeypatch.setitem(sys.modules, "molsysmt", provider)
    return provider


def test_missing_reader_and_internal_failure_are_distinguishable(tmp_path, provider):
    manifest = tmp_path / "manifest.json"
    pin = "c" * 64
    with pytest.raises(MissingReaderError, match="build.load_structure_prediction"):
        mmt.open_prediction(manifest, manifest_sha256=pin)

    failure = ImportError("error inside the selected reader")
    provider.build.load_structure_prediction = Mock(side_effect=failure)
    with pytest.raises(ImportError) as caught:
        mmt.open_prediction(manifest, manifest_sha256=pin)
    assert caught.value is failure


@pytest.mark.parametrize("read", [mmt.open_prediction, mmt.boltz.open_prediction])
def test_recorda_delegation_preserves_the_failed_slot(tmp_path, provider, read):
    manifest = tmp_path / "manifest.json"
    pin = "d" * 64
    record = object()
    reader = Mock()
    provider.build.load_structure_prediction = reader
    reader.return_value = (
        {
            "manifest": manifest,
            "manifest_sha256": pin,
            "candidates": [],
            "confidence": [],
            "report": {
                "schema": "molsysmt.structure_prediction@1",
                "engine": "Boltz-2",
                "n_candidates": 1,
                "candidates": [
                    {
                        "candidate_id": "c0",
                        "requested_rank": 0,
                        "output_index": None,
                        "status": "failed",
                        "reasons": ["unusable"],
                    }
                ],
            },
        },
        record,
    )
    result, received = read(manifest, manifest_sha256=pin, return_recorda=True)
    reader.assert_called_once_with(
        manifest, manifest_sha256=pin, return_report=True, return_recorda=True
    )
    assert received is record
    assert result.reader_version == "fixture"
    assert result.outcomes == (mmt.Outcome(0, "c0", "failed", ("unusable",), None),)


def test_diagnostics_and_manifest_pin_are_required_before_reading():
    for pin in (None, "a" * 63, "x" * 64):
        with pytest.raises(EvidenceError, match="SHA-256"):
            mmt.open_prediction("unopened", manifest_sha256=pin)
    with pytest.raises(EvidenceError, match="booleans"):
        mmt.open_prediction("unopened", manifest_sha256="a" * 64, return_recorda=1)
    for error in (
        EvidenceError(rule="candidate"),
        MissingReaderError(operation="load_structure_prediction"),
    ):
        assert str(error) and str(type(error)(*error.args)) == str(error)


def test_output_indices_control_both_payloads():
    rows = []
    for i in (0, 1):
        rows.append(
            dict(
                requested_rank=i,
                candidate_id=f"c{i}",
                status="valid",
                source_rank=i,
                output_index=1 - i,
                reasons=[],
                token_to_position=[0],
                position_to_group_index=[0],
                position_to_chain_index=[0],
                label_seq_id=["1"],
                group_id=["15"],
                chain_id="A",
                auth_asym_id="B",
            )
        )
    saved = dict(
        manifest="manifest.json",
        manifest_sha256="a" * 64,
        candidates=["second", "first"],
        confidence=[{"ptm": 0.6}, {"ptm": 0.0}],
        report=dict(
            schema="molsysmt.structure_prediction@1",
            engine="Boltz-2",
            n_candidates=2,
            candidates=rows,
        ),
    )
    result = _receive(saved, "a" * 64, "fixture")
    assert result.candidates["c0"].output_index == 1
    assert result.get_confidence(candidate_id="c0", metric="ptm").value == 0.0
    for change in (
        {"candidate_id": "c0"},
        {"output_index": 1},
        {"output_index": -1},
        {"output_index": False},
        {"status": "failed"},
    ):
        saved["report"]["candidates"] = [rows[0], rows[1] | change]
        with pytest.raises(EvidenceError):
            _receive(saved, "a" * 64, "fixture")


def test_reference_cutoff_thresholds_and_missing_support():
    ref = np.array([[0, 10, 15], [10, 0, 8], [15, 8, 0]])
    pred = np.array([[0, 10.5, 15], [10.5, 0, 10], [15, 10, 0]])
    sites = tuple(
        mmt.SiteMatch(str(i), i, i, "left" if i < 2 else "right") for i in range(3)
    )
    result = _compare("x", "y", sites, pred, ref)
    assert [s.score for s in result.local] == [75, 50, 25]
    assert (result.within.score, result.between.score) == (75, 25)
    assert [(pair.first, pair.second) for pair in result.pairs] == [(0, 1), (1, 2)]
    result = _compare("x", "y", sites, pred * 10, ref)
    assert result.between.score == 0.0
    result = _compare("x", "y", sites, pred, ref * 10)
    assert result.between.score is None and result.within.score is None
    assert all(a.n_pairs == 0 and a.score is None for a in result.local)


def test_invalid_indices_are_rejected_even_without_a_molecular_provider():
    for value in (True, -1, "1", 2.3, np.bool_(True)):
        with pytest.raises(EvidenceError, match="atom index"):
            mmt.SiteMatch("a", value, 0, "left")
