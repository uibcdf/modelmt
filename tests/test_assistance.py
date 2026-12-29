"""Assist a reader without running a provider or guessing a profile."""

import json
import subprocess
import sys
from dataclasses import FrozenInstanceError
from unittest.mock import Mock

import pytest

import modelmt.experimental as mmt
from modelmt.exceptions import EvidenceError, ProfileLookupError
from modelmt.experimental import catalogue

ARCHIVE = "modelmt/boltz-2-archive@1"
ORIGINAL = "modelmt/boltz-2-original@1"
COMMUNITY = "modelmt/boltz-2-community@1"


def test_discovery_uses_both_existing_inventories():
    names = mmt.list_technologies()
    assert set(names) == {p.model for p in mmt.list_profiles()} | {
        g.technology for g in mmt.list_report_guides()
    }
    assert len(names) == 7
    for name in names:
        info = mmt.assist(name.swapcase())
        assert info.technology == name
        assert info.inspection is None
        assert info.profiles == mmt.list_profiles(model=name)
        assert all(callable(getattr(mmt, operation)) for operation in info.operations)
        data = info.to_dict()
        assert data["schema"] == "modelmt.assistance@1"
        assert data["inspection"] is None
        assert data["executable"] is info.executable is False
        assert not data["hardware_checked"]
        assert data["execution_reason"] == "no_execution_adapter"
        assert json.loads(json.dumps(data)) == data
        data["operations"].clear()
        assert info.operations
        with pytest.raises(FrozenInstanceError):
            info.technology = "changed"


def test_browsing_in_a_fresh_interpreter_has_no_side_effects():
    script = """
import sys
import modelmt
assert 'modelmt.experimental' not in sys.modules
from modelmt import bindcraft
assert 'modelmt.experimental' not in sys.modules
import modelmt.experimental as api
from modelmt.experimental import catalogue

def forbidden(*args):
    raise AssertionError('Unexpected local probe')

catalogue.is_installed = catalogue.find_spec = catalogue.inspect_provider = forbidden
events = []
def watch(event, args):
    if event == 'open' or event.startswith(('socket.', 'subprocess.', 'os.system')):
        events.append(event)
        raise AssertionError(event)
sys.addaudithook(watch)
for name, key in zip(api.list_technologies(), modelmt.technologies.__all__, strict=True):
    help = api.assist(name)
    assert help.to_dict()['technology'] == name and name in help.explain()
    module = getattr(modelmt, key)
    assert module.info() == help and module.capabilities() == help.to_dict()
assert not events
assert not {'torch', 'jax', 'pepmlm', 'diffpepbuilder', 'pepprclip', 'bindcraft',
            'molsysmt', 'boltz', 'admet_ai', 'sabueso', 'viablemt'}.intersection(sys.modules)
"""
    child = subprocess.run(
        [sys.executable, "-B", "-c", script], capture_output=True, text=True, timeout=20
    )
    assert child.returncode == 0, child.stderr


@pytest.mark.parametrize(
    "name", [None, [], 0, "", " PepMLM", "BindCraft2", "AlphaFold 3", "BoltzGen"]
)
def test_unknown_names_are_not_resolved_to_similar_technologies(name):
    with pytest.raises(EvidenceError) as caught:
        mmt.assist(name)
    assert caught.value.rule == "technology"


def test_explicit_selection_precedes_every_probe(monkeypatch):
    probe = Mock(side_effect=AssertionError("unexpected check"))
    monkeypatch.setattr(catalogue, "inspect_provider", probe)
    monkeypatch.setattr(catalogue, "is_installed", probe)
    assert mmt.assist("boltz") == mmt.assist("Boltz-2")
    assert mmt.assist("AlphaFold").technology == "AlphaFold Monomer v2.0 pipeline"
    with pytest.raises(EvidenceError) as caught:
        mmt.assist("BindCraft", inspect_profile=ORIGINAL)
    assert caught.value.rule == "no_inspection"
    with pytest.raises(EvidenceError) as caught:
        mmt.assist("ADMET-AI", inspect_profile=ARCHIVE)
    assert caught.value.rule == "technology_profile"
    for name in ("Boltz", "modelmt/boltz-2-community@2"):
        with pytest.raises(ProfileLookupError):
            mmt.assist("Boltz-2", inspect_profile=name)
    with pytest.raises(EvidenceError):
        mmt.assist("Boltz", inspect_profile="")
    assert not probe.called


def test_software_observation_is_local_to_one_profile(monkeypatch):
    provider = mmt.ProviderInspection(
        "boltz-community", "boltz", "absent", False, None, (), prefix="/private/test"
    )
    probe = Mock(return_value=provider)
    monkeypatch.setattr(catalogue, "inspect_provider", probe)
    info = mmt.assist("Boltz-2", inspect_profile=COMMUNITY)
    data = info.to_dict()
    assert info.inspection.provider is provider
    assert data["inspection"]["profile"] == COMMUNITY
    assert data["inspection"]["provider_status"] == "absent"
    assert data["inspection"]["version"] is None
    assert "provider_absent" in data["inspection"]["reasons"]
    assert "/private/test" not in json.dumps(data)
    text = info.explain()
    assert "neither the package nor its distribution" in text
    assert COMMUNITY in text and ORIGINAL not in text
    assert "No execution adapter" in text
    probe.assert_called_once_with("boltz-community")


@pytest.mark.parametrize("present", [True, False])
def test_reader_discovery_does_not_confirm_a_file(monkeypatch, present):
    monkeypatch.setattr(catalogue, "is_installed", lambda name: present)
    monkeypatch.setattr(
        catalogue, "find_spec", lambda name: object() if present else None
    )
    info = mmt.assist("boltz", inspect_profile=ARCHIVE)
    assert "open_prediction" in info.operations
    summary = info.to_dict()["inspection"]
    assert summary["reader_discoverable"] is present
    assert summary["readable"] is (None if present else False)
    assert summary["provider_status"] is None
    assert ("files remain unchecked" if present else "was not found") in info.explain()


@pytest.mark.parametrize("family", ["AlphaFold", "ADMET-AI"])
def test_external_readers_are_evidence_only(family, monkeypatch):
    probe = Mock(side_effect=AssertionError("unexpected local check"))
    monkeypatch.setattr(catalogue, "is_installed", probe)
    monkeypatch.setattr(catalogue, "inspect_provider", probe)
    (profile,) = mmt.assist(family).profiles
    info = mmt.assist(family, inspect_profile=profile.ref)
    assert info.guide is None
    assert info.to_dict()["inspection"]["reasons"] == ["external_reader"]
    assert profile.reader in info.explain() and "did not inspect" in info.explain()
    assert not {"open_prediction", "inspect_provider", "open_report"}.intersection(
        info.operations
    )
    with pytest.raises(EvidenceError) as exc:
        info.example()
    assert exc.value.rule == "technology_report"
    assert not probe.called


@pytest.mark.parametrize(
    "name,key,meaning",
    [
        ("PepMLM", "s1", "zero was reported"),
        ("PepMLM", "s3", "There is no value"),
        ("DiffPepBuilder", "o2", "mapping map-B"),
        ("PepPrCLIP", "r1", "position 4 of 12 in demo/list@3"),
        ("BindCraft", "o1", "no mapping"),
        ("BindCraft", "s2", "does not identify the source"),
    ],
)
def test_guided_reopening_and_single_output(tmp_path, name, key, meaning):
    info = mmt.assist(name)
    assert info.operations == ("example_report", "open_report")
    assert info.profiles == () and info.inspection is None
    assert info.to_dict()["review"]["native_reader"] is False
    assert "Local compatibility is unknown" in info.explain()
    example = info.example()
    path = tmp_path / "copy.json"
    path.write_bytes(example.raw)
    report = info.open_report(path, manifest_sha256=example.manifest_sha256)
    assert example == report
    text = report.explain_output(result_id=example.result_id, output_id=key)
    output = report.get_output(result_id=example.result_id, output_id=key)
    assert meaning in text and output.subject in text and output.definition in text
    assert (
        name in text
        and "Invented example" in text
        and "cannot establish binding" in text
    )
    if name == "PepMLM" and key == "s1":
        assert "Attempt a1" in text and "object-A" in text and "no uncertainty" in text
        assert "score 7" not in text and "object-B" not in text and "a4 " not in text


def test_reject_other_report_before_showing_a_value(tmp_path):
    first = mmt.assist("PepMLM").example()
    other = mmt.assist("BindCraft")
    assert "s1" in first.outputs and "s1" in other.example().outputs
    path = tmp_path / "review.json"
    path.write_bytes(first.raw)
    with pytest.raises(EvidenceError) as exc:
        other.open_report(path, manifest_sha256=first.manifest_sha256)
    assert exc.value.rule == "report_mismatch"
    with pytest.raises(EvidenceError) as exc:
        other.open_report(path, manifest_sha256="0" * 64)
    assert exc.value.rule == "report_pin"
    with pytest.raises(EvidenceError) as exc:
        first.explain_output(result_id=other.example().result_id, output_id="s1")
    assert exc.value.rule == "report_reference"
