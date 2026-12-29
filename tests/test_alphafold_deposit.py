"""The AlphaFold DB route is bounded and optional even without the study data."""

import json
import sys
from hashlib import sha256
from importlib.machinery import ModuleSpec
from types import ModuleType
from unittest.mock import Mock

import depdigest
import numpy as np
import pytest

from modelmt import alphafold
from modelmt.exceptions import EvidenceError, MissingReaderError
from modelmt.experimental import alphafold_deposit as deposit


def test_only_regular_originals_reach_the_optional_reader(tmp_path, monkeypatch):
    read = Mock(side_effect=AssertionError("unexpected provider request"))
    monkeypatch.setattr(deposit, "_read_confidence", read)
    first = tmp_path / deposit._ENTRY
    for root in (None, tmp_path, first):
        with pytest.raises(EvidenceError) as error:
            alphafold.open_deposit(root)
        assert error.value.rule == "deposit_file"
    other = tmp_path / "other"
    other.write_bytes(b"untrusted")
    first.symlink_to(other)
    with pytest.raises(EvidenceError) as error:
        alphafold.open_deposit(tmp_path)
    assert error.value.rule == "deposit_file"
    first.unlink()
    first.write_bytes(other.read_bytes())
    (tmp_path / "SHA256SUMS").write_text(
        f"{sha256(first.read_bytes()).hexdigest()}  {first.name}"
    )
    with pytest.raises(EvidenceError) as error:
        alphafold.open_deposit(tmp_path)
    assert error.value.rule == "deposit_pin"
    read.assert_not_called()


@pytest.fixture
def capture(tmp_path, monkeypatch):
    """Allow only the inert files in this test to reach the substitute reader."""
    entry = {
        "entryId": "AF-P52270-F1",
        "uniprotAccession": "P52270",
        "latestVersion": 6,
        "sequenceStart": 1,
        "sequenceEnd": 251,
        "toolUsed": "AlphaFold Monomer v2.0 pipeline",
    }
    files = {
        deposit._ENTRY: json.dumps([entry]).encode(),
        deposit._CIF: b"copy",
        deposit._PAE: b"matrix",
    }
    for name, raw in files.items():
        (tmp_path / name).write_bytes(raw)
    monkeypatch.setattr(
        deposit,
        "_PINS",
        tuple((name, sha256(raw).hexdigest()) for name, raw in files.items()),
    )
    # A simulated absence must not leak into a later read of the real capture.
    depdigest.is_installed.cache_clear()
    yield tmp_path
    depdigest.is_installed.cache_clear()


def test_missing_reader_has_no_fallback(capture, monkeypatch):
    monkeypatch.setitem(sys.modules, "sabueso", None)
    with pytest.raises(MissingReaderError, match="sabueso") as error:
        alphafold.open_deposit(capture)
    assert "pip install" not in str(error.value) and "conda install" not in str(
        error.value
    )


def test_distinguish_reader_api_failure_and_invalid_response(capture, monkeypatch):
    provider = ModuleType("sabueso")
    provider.__spec__ = ModuleSpec("sabueso", loader=None)
    monkeypatch.setitem(sys.modules, "sabueso", provider)
    with pytest.raises(MissingReaderError, match="get_prediction_confidence"):
        alphafold.open_deposit(capture)
    failure = ModuleNotFoundError("missing internal parser")
    provider.get_prediction_confidence = Mock(side_effect=failure)
    with pytest.raises(ModuleNotFoundError) as error:
        alphafold.open_deposit(capture)
    assert error.value is failure
    (bundle,) = provider.get_prediction_confidence.call_args.args
    for ref in bundle["artifacts"].values():
        assert ref["path"].parent != capture
        assert not ref["path"].parent.exists()
    provider.get_prediction_confidence = Mock(return_value=None)
    with pytest.raises(EvidenceError) as error:
        alphafold.open_deposit(capture)
    assert error.value.rule == "deposit_reader"


@pytest.mark.parametrize(
    "change",
    [
        "identity",
        "file",
        "score",
        "unit",
        "unitless",
        "orientation",
        "positions",
        "transpose",
    ],
)
def test_inconsistent_confidence_is_rejected(change):
    import pyunitwizard as puw

    pins = dict(deposit._PINS)
    sources = {
        "coordinates": {"sha256": pins[deposit._CIF]},
        "pae": {"sha256": pins[deposit._PAE]},
    }
    identity = {"model_id": "example"}
    fields = {
        "model": {"value": identity.copy()},
        "artifacts": {"value": sources},
        "global_confidence": {"value": {"mean_plddt": 0}},
    }
    labels = [{"chain_id": "A", "position": i, "reference_position": i} for i in (1, 2)]
    values = np.array([[0, 1], [2, 0]])
    block = {
        "status": "acquired",
        "orientation": ["aligned_on", "predicted_position"],
        "source": sources["pae"].copy(),
        "aligned_on": labels,
        "predicted_position": labels.copy(),
        "value": puw.quantity(values, "angstrom"),
    }
    raw = json.dumps([{"predicted_aligned_error": values.tolist()}]).encode()
    args = fields, block, identity, {"sequenceStart": 1, "sequenceEnd": 2}, raw
    assert deposit._verify_response(*args) == 0
    if change == "identity":
        fields["model"]["value"]["model_id"] = "another"
    elif change == "file":
        block["source"]["sha256"] = pins[deposit._CIF]
    elif change == "score":
        fields["global_confidence"]["value"]["mean_plddt"] = float("nan")
    elif change == "unit":
        block["value"] = puw.quantity(values, "nanometer")
    elif change == "unitless":
        block["value"] = values
    elif change == "orientation":
        block["orientation"].reverse()
    elif change == "positions":
        block["predicted_position"].reverse()
    elif change == "transpose":
        block["value"] = puw.quantity(values.T, "angstrom")
    with pytest.raises(EvidenceError) as error:
        deposit._verify_response(*args)
    assert error.value.rule == "deposit_reader"
