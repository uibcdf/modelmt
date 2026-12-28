"""The catalogue describes evidence. No engine or study data is required."""

import subprocess
import sys
from dataclasses import FrozenInstanceError, replace
from datetime import datetime, timezone
from unittest.mock import Mock

import pytest

from modelmt import experimental as mmt
from modelmt.exceptions import EvidenceError, ProfileLookupError
from modelmt.experimental import catalogue

ARCHIVE = "modelmt/boltz-2-archive@1"
ORIGINAL = "modelmt/boltz-2-original@1"
COMMUNITY = "modelmt/boltz-2-community@1"
DEPOSIT = "modelmt/alphafold-db@1"
PROPERTIES = "modelmt/admet-ai-profile@1"


def test_unique_immutable_revisions_and_sources():
    profiles = mmt.list_profiles()
    assert isinstance(profiles, tuple)
    assert {p.ref for p in profiles} == {
        ARCHIVE,
        ORIGINAL,
        COMMUNITY,
        DEPOSIT,
        PROPERTIES,
    }
    assert len({p.ref for p in profiles}) == len(profiles)
    for profile in profiles:
        assert mmt.get_profile(profile.ref) == profile
        assert profile.owner == "modelmt" and profile.revision == 1
        assert profile.evidence and profile.limitations and profile.asset_roles
        assert "/src/commit/" in profile.source and "#" in profile.source
        assert profile.route in ("saved_result", "local_python")
        assert (
            bool(profile.reader)
            == bool(profile.format)
            == (profile.route == "saved_result")
        )
        with pytest.raises(FrozenInstanceError):
            profile.revision = 2
        with pytest.raises(TypeError):
            profile.outputs[0] = "changed"


def test_offline_browsing_and_lookup_in_a_fresh_process():
    script = """
import sys
from modelmt import experimental as mmt
from modelmt.experimental import catalogue

def unexpected(*args):
    raise AssertionError("Unexpected availability probe")

catalogue.find_spec = catalogue.is_installed = catalogue.inspect_provider = unexpected
events = []
optional = {'molsysmt', 'sabueso', 'viablemt', 'boltz', 'torch', 'admet_ai'}
def observe(event, args):
    if (event == 'import' and args[0].split('.')[0] in optional
            or event.startswith(('socket.', 'subprocess.', 'os.system'))
            or event == 'open'):
        events.append(event)
        raise AssertionError(event)

sys.addaudithook(observe)
profiles = mmt.list_profiles()
assert len(profiles) == 5
assert all(mmt.get_profile(item.ref) == item for item in profiles)
assert not optional.intersection(sys.modules)
assert not events, events
"""
    result = subprocess.run(
        [sys.executable, *(["-P"] if sys.flags.safe_path else []), "-B", "-c", script],
        capture_output=True,
        text=True,
        timeout=20,
        check=False,
    )
    assert result.returncode == 0, result.stderr


def test_intersection_of_filters_keeps_producers_and_readers_distinct():
    choices = mmt.list_profiles(
        model="boltz-2",
        task="structure_prediction",
        route="local_python",
        representation="protein_sequence",
        output="pae",
    )
    assert {p.ref for p in choices} == {ORIGINAL, COMMUNITY}
    assert {p.distribution: p.reviewed_version for p in choices} == {
        "boltz": "2.2.1",
        "boltz-community": "2.16.2",
    }
    assert all(p.asset_roles == ("model_weights",) for p in choices)
    assert mmt.list_profiles(distribution="Boltz_Community") == (
        mmt.get_profile(COMMUNITY),
    )
    saved = mmt.list_profiles(output="pae", route="saved_result")
    assert {p.ref for p in saved} == {ARCHIVE, DEPOSIT}
    assert all("model_weights" not in p.asset_roles for p in saved)
    assert (
        mmt.list_profiles(model="Boltz-2", route="saved_result", distribution="boltz")
        == ()
    )
    assert mmt.list_profiles(family="ESM-2") == ()


def test_exact_profile_explains_every_mismatched_constraint():
    needed = dict(task="structure_prediction", route="saved_result", output="pae")
    assert mmt.get_profile(ARCHIVE, **needed) in mmt.list_profiles(**needed)
    assert mmt.list_profiles(model="ADMET-AI", **needed) == ()
    with pytest.raises(ProfileLookupError) as caught:
        mmt.get_profile(PROPERTIES, **needed)
    assert caught.value.rule == "profile_mismatch"
    assert caught.value.mismatches == ("task", "output")
    assert not caught.value.alternatives
    assert "task" in str(caught.value) and "output" in str(caught.value)


def test_readback_claims_preserve_the_owner_and_known_identity():
    (archive,) = mmt.list_profiles(family="BOLTZ", route="saved_result")
    assert archive.format == "molsysmt.structure_prediction@1"
    assert archive.reader == "modelmt.experimental.open_prediction"
    assert archive.evidence == "synthetic_readback"
    assert archive.distribution is archive.reviewed_version is None
    (deposited,) = mmt.list_profiles(variant="monomer", family="AlphaFold")
    assert (
        deposited.ref == DEPOSIT
        and deposited.model == "AlphaFold Monomer v2.0 pipeline"
    )
    assert deposited.reader == "sabueso.get_prediction_confidence"
    assert deposited.model_revision is deposited.reviewed_version is None
    assert deposited.revision == 1 and "revision 6" in deposited.limitations[0]
    (properties,) = mmt.list_profiles(
        representation="small_molecule", output="findings"
    )
    assert properties.reader == "viablemt.load_profile"
    assert (
        properties.distribution == "admet-ai" and properties.reviewed_version == "2.0.1"
    )
    assert (
        properties.model_revision is None and properties.evidence == "retained_readback"
    )


@pytest.mark.parametrize(
    "ref, rule, expected",
    [
        ("Boltz-2", "ambiguous_profile", {ARCHIVE, ORIGINAL, COMMUNITY}),
        ("modelmt/alphafold-db", "inexact_profile", {DEPOSIT}),
        ("modelmt/alphafold-db@6", "unknown_revision", {DEPOSIT}),
        ("other/alphafold-db@1", "unknown_profile", set()),
        ("example/fold", "unknown_profile", set()),
    ],
)
def test_no_alias_or_implicit_revision(ref, rule, expected, monkeypatch):
    monkeypatch.setattr(catalogue, "PROFILES", catalogue.PROFILES[::-1])
    with pytest.raises(ProfileLookupError) as caught:
        mmt.get_profile(ref)
    error = caught.value
    assert error.rule == rule and set(error.alternatives) == expected
    assert all(name in str(error) for name in expected)
    assert str(ProfileLookupError(*error.args)) == str(error)


@pytest.mark.parametrize(
    "options",
    [
        {"model": 1},
        {"output": ""},
        {"task": " "},
        {"route": []},
        {"distribution": "admet-ai==2.0.1"},
    ],
)
def test_rejects_invalid_filters(options):
    with pytest.raises(EvidenceError):
        mmt.list_profiles(**options)


def test_optional_search_arguments_do_not_weaken_existing_checks():
    assert mmt.list_profiles(distribution=None, model=None) == mmt.list_profiles()
    with pytest.raises(EvidenceError, match="boltz-community"):
        mmt.inspect_provider(None)
    with pytest.raises(EvidenceError, match="native MolSys"):
        mmt.assess(
            None,
            model_id="a",
            reference=object(),
            reference_id="b",
            mapping=[mmt.SiteMatch("x", 0, 0, "r")],
        )


@pytest.fixture
def probes(monkeypatch):
    reader = Mock(side_effect=AssertionError("Unexpected reader discovery"))
    provider = Mock(side_effect=AssertionError("Unexpected provider inspection"))
    monkeypatch.setattr(
        catalogue, "find_spec", Mock(side_effect=AssertionError("Unexpected lookup"))
    )
    monkeypatch.setattr(catalogue, "is_installed", reader)
    monkeypatch.setattr(catalogue, "inspect_provider", provider)
    return reader, provider


def test_only_exact_unchanged_profiles_can_trigger_probes(probes):
    profile = mmt.get_profile(COMMUNITY)
    with pytest.raises(ProfileLookupError) as caught:
        mmt.get_capabilities(replace(profile, distribution="boltz"))
    assert caught.value.rule == "changed_profile"
    with pytest.raises(ProfileLookupError):
        mmt.get_capabilities("Boltz-2")
    with pytest.raises(EvidenceError):
        mmt.get_capabilities(None)


def test_capabilities_are_fresh_observations_and_leave_the_catalogue_unchanged(probes):
    _, provider = probes
    before = mmt.list_profiles()
    provider.side_effect = [
        mmt.ProviderInspection("boltz", "boltz", "absent", False, None, ()),
        mmt.ProviderInspection("boltz", "boltz", "ambiguous", True, None, ()),
    ]
    first = mmt.get_capabilities(ORIGINAL)
    second = mmt.get_capabilities(ORIGINAL)
    assert provider.call_count == 2
    assert first.provider.status == "absent" and second.provider.status == "ambiguous"
    assert first.profile == second.profile == mmt.get_profile(ORIGINAL)
    assert mmt.list_profiles() == before


@pytest.mark.parametrize("ref", [DEPOSIT, PROPERTIES])
def test_external_readers_stay_with_their_owner(ref, probes):
    support = mmt.get_capabilities(ref)
    assert support.reasons == ("external_reader",)
    assert support.provider is support.readable is support.reader_discoverable is None
    assert support.executable is False


@pytest.mark.parametrize("found", [False, True])
def test_archive_probes_only_the_reader(found, probes, monkeypatch):
    reader, _ = probes
    reader.side_effect = None
    reader.return_value = found
    current = Mock(return_value=object() if found else None)
    monkeypatch.setattr(catalogue, "find_spec", current)
    profile = mmt.get_profile(ARCHIVE)
    support = mmt.get_capabilities(profile)
    reader.assert_called_once_with("molsysmt")
    current.assert_called_once_with("molsysmt")
    assert support.reader_discoverable is found and support.provider is None
    assert support.readable is (None if found else False)
    assert support.reasons == (
        ("reader_and_files_unchecked",) if found else ("missing_reader",)
    )
    assert support.profile == profile and support.executable is False


@pytest.mark.parametrize("cached", [False, True])
def test_stale_reader_discovery_stays_unknown(cached, probes, monkeypatch):
    reader, _ = probes
    reader.side_effect = None
    reader.return_value = cached
    monkeypatch.setattr(
        catalogue, "find_spec", Mock(return_value=None if cached else object())
    )
    support = mmt.get_capabilities(ARCHIVE)
    assert support.reader_discoverable is support.readable is None
    assert support.reasons == ("reader_discovery_changed",)


def test_reader_probe_failure_is_distinct_from_absence(probes):
    reader, _ = probes
    reader.side_effect = PermissionError()
    support = mmt.get_capabilities(ARCHIVE)
    assert support.reader_discoverable is support.readable is None
    assert support.reasons == ("reader_probe_failed",)


def test_uninspectable_reader_is_not_loaded(monkeypatch, probes):
    monkeypatch.setitem(sys.modules, "molsysmt", object())
    support = mmt.get_capabilities(ARCHIVE)
    assert support.reader_discoverable is support.readable is None
    assert support.reasons == ("reader_unverified",)


@pytest.mark.parametrize(
    "status, version, reason",
    [
        ("identified", "2.16.2", None),
        ("identified", "3.0", "unreviewed_version"),
        ("absent", None, "provider_absent"),
        ("ambiguous", None, "provider_ambiguous"),
        ("different_distribution", None, "provider_different_distribution"),
        ("incompatible_python", "2.16.2", "provider_incompatible_python"),
    ],
)
def test_provider_identity_never_grants_execution(status, version, reason, probes):
    _, provider = probes
    observation = mmt.ProviderInspection(
        "boltz-community",
        "boltz",
        status,
        status != "absent",
        None,
        (),
        version=version,
    )
    provider.side_effect = None
    provider.return_value = observation
    start = datetime.now(timezone.utc)
    support = mmt.get_capabilities(COMMUNITY)
    provider.assert_called_once_with("boltz-community")
    assert support.provider is observation
    assert support.reader_discoverable is support.readable is None
    assert support.executable is False and "no_execution_adapter" in support.reasons
    if reason:
        assert reason in support.reasons
    else:
        assert support.reasons == ("no_execution_adapter",)
    assert support.profile.reviewed_version == "2.16.2"
    assert (
        support.assets_available
        is support.authorized
        is support.scientifically_evaluated
        is None
    )
    assert start <= support.checked_at <= datetime.now(timezone.utc)
    assert support.prefix == sys.prefix and support.python_executable == sys.executable
    with pytest.raises(FrozenInstanceError):
        support.executable = True
