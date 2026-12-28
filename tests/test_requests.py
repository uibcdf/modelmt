"""Preflight operates on references and the inert asset example only."""

import hashlib
import json
import shutil
import subprocess
import sys
from dataclasses import FrozenInstanceError, replace
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import Mock

import pytest

from modelmt import experimental as mmt
from modelmt.exceptions import EvidenceError
from modelmt.experimental import assets, catalogue

PROFILE = "modelmt/boltz-2-community@1"
OTHER = "modelmt/boltz-2-original@1"
REF = "example/inert@1"
ROOT = Path(__file__).resolve().parents[1] / "devguide/evidence/assets"
PIN = "40e477a416eb00e60a26d78b118c0a6dd3be0a82fd87e2265de382e8d0edb59a"


def declaration(**changes):
    fields = dict(
        task="structure_prediction",
        representation="protein_sequence",
        inputs=["example/A", "example/B", "example/A"],
        outputs=["coordinates", "pae"],
    )
    return mmt.ModelRequest(**{**fields, **changes})


@pytest.fixture
def selection():
    registry = mmt.open_asset_registry(ROOT / "registry.json", manifest_sha256=PIN)
    return mmt.AssetSelection(registry=registry, asset_ref=REF, root=ROOT)


@pytest.fixture
def no_probes(monkeypatch):
    for module, name in (
        (assets, "_check_files"),
        (catalogue, "is_installed"),
        (catalogue, "inspect_provider"),
    ):
        monkeypatch.setattr(module, name, Mock(side_effect=AssertionError(name)))


@pytest.fixture
def inspected(monkeypatch):
    provider = Mock(
        return_value=mmt.ProviderInspection(
            "boltz-community", "boltz", "identified", True, None, (), version="2.16.2"
        )
    )
    monkeypatch.setattr(catalogue, "inspect_provider", provider)
    return provider


def test_ordered_occurrences_and_independent_observation(selection, inspected):
    request = declaration(evidence={"origin": "A" * 64})
    profile = mmt.get_profile(PROFILE)
    start = datetime.now(timezone.utc)
    checked = mmt.check_request(
        request, profile=profile, assets=selection, limits={"max_inputs": 3}
    )
    inspected.assert_called_once_with("boltz-community")
    resolution = checked.resolution
    assert checked.request == request and request.inputs[0] == request.inputs[2]
    assert request.evidence["origin"] == "a" * 64
    assert resolution.request_id == request.request_id
    assert resolution.requested_profile == PROFILE == resolution.profile.ref
    assert resolution.provider_version == "2.16.2"
    assert resolution.profile.model_revision is None
    assert resolution.manifest_sha256 == PIN and resolution.asset_ref == REF
    assert resolution.assets == selection.registry.get_assets(REF)
    assert checked.capabilities.asset_check.assets == resolution.assets
    assert checked.capabilities.assets_available is True
    assert checked.capabilities.authorized is None and checked.ready is False
    assert sys.executable not in repr(checked)
    assert {
        "no_execution_adapter",
        "authorization_unchecked",
        "resources_unchecked",
        "model_revision_unknown",
        "inputs_unverified",
        "evidence_unverified",
    } <= set(checked.reasons)
    assert start <= checked.checked_at <= datetime.now(timezone.utc)


def test_snapshots_do_not_follow_caller_mutations(no_probes):
    inputs = ["private/example"]
    outputs = ["ptm"]
    evidence = {"receipt": "1" * 64}
    options = {"extra": False, "amount": 0}
    limits = {"max_inputs": 1}
    request = declaration(
        inputs=inputs, outputs=outputs, evidence=evidence, options=options
    )
    checked = mmt.check_request(request, profile=PROFILE, limits=limits)
    assert checked.reasons == ("unsupported_options",) and not checked.ready
    original_id = checked.resolution.resolution_id
    inputs.clear()
    outputs.append("pae")
    evidence.clear()
    options.clear()
    limits["max_inputs"] = 0
    assert request.inputs == ("private/example",) and request.outputs == ("ptm",)
    assert request.evidence["receipt"] == "1" * 64 and request.options["extra"] is False
    assert checked.resolution.limits["max_inputs"] == 1
    assert original_id == checked.resolution.resolution_id
    revised = replace(checked.resolution, limits=limits)
    limits.clear()
    assert revised.limits["max_inputs"] == 0 and revised.resolution_id != original_id
    assert "private/example" not in repr(checked)
    with pytest.raises(TypeError):
        checked.resolution.limits["max_inputs"] = 2
    with pytest.raises(TypeError):
        request.options["extra"] = True
    with pytest.raises(FrozenInstanceError):
        checked.ready = True
    with pytest.raises(FrozenInstanceError):
        checked.resolution.asset_ref = REF


def test_content_identifiers_distinguish_meaning_and_ignore_mapping_order():
    a = declaration(options={"alpha": 0, "beta": True}, evidence={"x": "f" * 64})
    b = declaration(options={"beta": True, "alpha": 0}, evidence={"x": "F" * 64})
    assert a.request_id == b.request_id
    for change in (
        {"inputs": ["example/A", "example/A", "example/B"]},
        {"inputs": ["example/A", "example/B"]},
        {"outputs": ["pae", "coordinates"]},
        {"task": "property_prediction"},
        {"representation": "small_molecule"},
        {"route": "saved_result"},
        {"options": {"alpha": False, "beta": True}},
        {"evidence": {"x": "e" * 64}},
    ):
        assert replace(a, **change).request_id != a.request_id


def test_selection_is_separate_from_request_and_local_observation(
    selection, inspected, tmp_path
):
    request = declaration()
    first = mmt.check_request(request, profile=PROFILE, assets=selection)
    moved = replace(selection, root=tmp_path)
    for file in first.resolution.assets.files:
        shutil.copyfile(ROOT / file.filename, tmp_path / file.filename)
    second = mmt.check_request(request, profile=mmt.get_profile(PROFILE), assets=moved)
    (tmp_path / "first.txt").write_bytes(b"changed")
    changed = mmt.check_request(request, profile=PROFILE, assets=moved)
    assert first.resolution == second.resolution == changed.resolution
    assert first.capabilities.assets_available and second.capabilities.assets_available
    assert changed.capabilities.assets_available is False and not changed.ready
    assert changed.capabilities.asset_check.files[0].status == "size_mismatch"
    assert (
        "assets_unverified" in changed.reasons
        and "assets_unverified" not in second.reasons
    )
    different_limit = mmt.check_request(
        request, profile=PROFILE, assets=selection, limits={"max_inputs": 3}
    )
    inspected.return_value = replace(inspected.return_value, version="2.16.3")
    different_code = mmt.check_request(request, profile=PROFILE, assets=selection)
    assert "unreviewed_version" in different_code.reasons
    additional = (ROOT / "registry.json").read_bytes() + b" "
    registry = mmt.AssetRegistry(
        raw=additional, manifest_sha256=hashlib.sha256(additional).hexdigest()
    )
    different_pin = mmt.check_request(
        request, profile=PROFILE, assets=replace(selection, registry=registry)
    )
    different_profile = mmt.check_request(request, profile=OTHER, assets=selection)
    outcomes = [
        first,
        different_limit,
        different_code,
        different_pin,
        different_profile,
    ]
    assert len({result.resolution.request_id for result in outcomes}) == 1
    assert len({result.resolution.resolution_id for result in outcomes}) == 5


@pytest.mark.parametrize(
    "profile, code",
    [
        ("Boltz-2", "ambiguous_profile"),
        ("example/missing@1", "unknown_profile"),
        ("modelmt/boltz-2-community", "inexact_profile"),
        ("modelmt/boltz-2-community@2", "unknown_revision"),
        (replace(mmt.get_profile(PROFILE), distribution="boltz"), "changed_profile"),
    ],
)
def test_rejects_unresolved_choice_before_probes(profile, code, no_probes, selection):
    outcome = mmt.check_request(declaration(), profile=profile, assets=selection)
    assert outcome.reasons == (code,) and not outcome.ready
    assert outcome.resolution.profile is outcome.capabilities is None
    if code == "ambiguous_profile":
        assert set(outcome.profile_choices) == {
            PROFILE,
            OTHER,
            "modelmt/boltz-2-archive@1",
        }


def test_scope_mismatches_are_reported_together(no_probes):
    request = declaration(
        task="property_prediction",
        representation="small_molecule",
        outputs=["native_predictions", "pae", "findings"],
        route="saved_result",
    )
    result = mmt.check_request(request, profile=PROFILE)
    assert result.reasons == (
        "task_mismatch",
        "representation_mismatch",
        "route_mismatch",
        "unsupported_outputs",
    )
    assert result.unsupported_outputs == ("native_predictions", "findings")
    assert result.resolution.profile.ref == PROFILE and result.capabilities is None
    stored = mmt.check_request(
        replace(request, outputs=["native_predictions"]),
        profile="modelmt/admet-ai-profile@1",
    )
    assert stored.reasons == ("saved_result_only",)
    assert stored.resolution.profile.reader == "viablemt.load_profile"
    assert stored.ready is False and stored.capabilities is None


def test_empty_request_and_count_limits(no_probes):
    empty = mmt.check_request(declaration(inputs=[], outputs=[]), profile=PROFILE)
    assert empty.reasons == ("empty_inputs", "empty_outputs")
    limits = {"max_inputs": 2, "max_outputs": 0, "custom": 4}
    checked = mmt.check_request(declaration(), profile=PROFILE, limits=limits)
    assert checked.unsupported_limits == ("custom",)
    assert set(checked.reasons) == {
        "unsupported_limits",
        "max_inputs_exceeded",
        "max_outputs_exceeded",
    }
    assert checked.resolution.limits["max_outputs"] == 0
    assert not checked.ready and checked.capabilities is None


def test_no_implicit_asset_choice_even_when_only_one_copy_is_present(
    no_probes, selection
):
    request = declaration()
    for ref, code in (
        (None, "asset_choice_required"),
        ("example/inert@9", "asset_ref"),
    ):
        checked = mmt.check_request(
            request, profile=PROFILE, assets=replace(selection, asset_ref=ref)
        )
        assert checked.reasons == (code,) and checked.asset_choices == (REF,)
        assert checked.resolution.assets is checked.capabilities is None
        assert checked.resolution.manifest_sha256 == PIN
        assert checked.resolution.asset_ref == ref
    missing_root = mmt.check_request(
        request, profile=PROFILE, assets=replace(selection, root=None)
    )
    assert missing_root.reasons == ("asset_root_required",)
    assert missing_root.resolution.assets.ref == REF
    wrong_profile = mmt.check_request(request, profile=OTHER, assets=selection)
    assert wrong_profile.reasons == ("asset_profile",)
    document = json.loads((ROOT / "registry.json").read_bytes())
    entry = document["entries"][0]
    document["entries"].append({**entry, "revision": 2})
    raw = json.dumps(document).encode()
    registry = mmt.AssetRegistry(
        raw=raw, manifest_sha256=hashlib.sha256(raw).hexdigest()
    )
    choices = mmt.check_request(
        request, profile=PROFILE, assets=mmt.AssetSelection(registry=registry)
    )
    assert choices.reasons == ("asset_choice_required",)
    assert choices.asset_choices == (REF, "example/inert@2")


def test_missing_implementation_and_assets_stay_independent(inspected):
    inspected.return_value = mmt.ProviderInspection(
        "boltz-community", "boltz", "absent", False, None, ()
    )
    checked = mmt.check_request(declaration(), profile=PROFILE)
    assert {"provider_absent", "no_execution_adapter", "missing_assets"} <= set(
        checked.reasons
    )
    assert checked.capabilities.assets_available is None
    assert checked.resolution.provider_version is checked.resolution.asset_ref is None
    assert checked.resolution.profile.reviewed_version == "2.16.2"
    assert checked.ready is False


@pytest.mark.parametrize(
    "change,rule",
    [
        ({"task": ""}, "request"),
        ({"representation": None}, "request"),
        ({"inputs": "example/A"}, "request"),
        ({"inputs": ["valid", None]}, "request"),
        ({"outputs": {"pae"}}, "request"),
        ({"outputs": ["pae", "pae"]}, "request_outputs"),
        ({"evidence": {"origin": "invalid"}}, "request_evidence"),
        ({"options": {"items": []}}, "request_options"),
        ({"options": {"x": float("nan")}}, "request_options"),
        ({"options": {"x": float("inf")}}, "request_options"),
    ],
)
def test_malformed_declaration(change, rule):
    with pytest.raises(EvidenceError) as exc:
        declaration(**change)
    assert exc.value.rule == rule


@pytest.mark.parametrize(
    "change",
    [
        {"request": {}},
        {"assets": {}},
        {"limits": []},
        {"limits": {"max_inputs": False}},
        {"limits": {"max_outputs": -1}},
        {"limits": {"max_inputs": 0.5}},
        {"limits": {"": 0}},
    ],
)
def test_malformed_arguments_are_errors_before_probes(no_probes, change):
    with pytest.raises(EvidenceError):
        mmt.check_request(**{"request": declaration(), "profile": PROFILE, **change})


def test_reference_check_is_stable_and_offline_in_a_new_process(inspected, selection):
    first = mmt.check_request(declaration(), profile=PROFILE, assets=selection)
    code = """
import os,sys
from pathlib import Path
from modelmt import experimental as mmt
from modelmt.experimental import catalogue
root,pin,request_id,resolution_id = sys.argv[1:]
events=[]
def observe(event,args):
    if (event.startswith(("socket.", "subprocess.", "os.system"))
        or event=="open" and (args[0] in ("example/A","example/B")
        or args[2] & (os.O_WRONLY|os.O_RDWR|os.O_TRUNC|os.O_CREAT))):
        events.append(event)
        raise AssertionError(event)
sys.addaudithook(observe)
def observation(distribution):
    assert distribution == "boltz-community"
    return mmt.ProviderInspection(distribution,"boltz","identified",True,None,(),version="2.16.2")
catalogue.inspect_provider=observation
registry=mmt.open_asset_registry(Path(root)/"registry.json",manifest_sha256=pin)
selection=mmt.AssetSelection(registry=registry,asset_ref="example/inert@1",root=root)
request=mmt.ModelRequest(task="structure_prediction", representation="protein_sequence",
    inputs=("example/A","example/B","example/A"),outputs=("coordinates","pae"))
checked=mmt.check_request(request,profile="modelmt/boltz-2-community@1",assets=selection)
assert request.request_id==request_id and checked.resolution.resolution_id==resolution_id
assert checked.capabilities.assets_available and not checked.ready
assert not {"molsysmt","torch","boltz","viablemt","sabueso"}.intersection(sys.modules)
assert not events, events
"""
    result = subprocess.run(
        [
            sys.executable,
            *(["-P"] if sys.flags.safe_path else []),
            "-B",
            "-c",
            code,
            str(ROOT),
            PIN,
            first.request.request_id,
            first.resolution.resolution_id,
        ],
        capture_output=True,
        text=True,
        timeout=20,
        check=False,
    )
    assert result.returncode == 0, result.stderr
