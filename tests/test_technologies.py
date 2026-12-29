"""The common API and the technology modules must describe the same evidence."""

from dataclasses import replace
from importlib import import_module
from unittest.mock import Mock

import pytest

import modelmt as mmt
from modelmt import bindcraft, boltz, pepmlm
from modelmt import experimental as api
from modelmt.exceptions import EvidenceError, ProfileLookupError
from modelmt.experimental import catalogue
from modelmt.technologies._base import Technology
from modelmt.technologies._registry import build_registry

MODULES = {
    "pepmlm": "PepMLM",
    "diffpepbuilder": "DiffPepBuilder",
    "pepprclip": "PepPrCLIP",
    "bindcraft": "BindCraft",
    "boltz": "Boltz-2",
    "alphafold": "AlphaFold Monomer v2.0 pipeline",
    "admet_ai": "ADMET-AI",
}


def test_public_paths_share_one_inventory():
    assert mmt.list_technologies() == tuple(MODULES.values())
    assert mmt.technologies.__all__ == list(MODULES)
    for key in ("assist", "list_technologies", "get_capabilities"):
        assert getattr(mmt, key) is getattr(api, key)
    for key, name in MODULES.items():
        module = import_module("modelmt.technologies." + key)
        for package in (mmt, api, mmt.technologies):
            assert key in dir(package)
            assert getattr(package, key) is module
        info = mmt.assist(name)
        assert module.info() == info
        summary = module.capabilities()
        assert summary == info.to_dict()
        summary["operations"].clear()
        assert module.capabilities()["operations"]
        assert not hasattr(module, "run")
        assert hasattr(module, "open_prediction") == (module is boltz)
        assert hasattr(module, "open_deposit") == (module is mmt.alphafold)
        assert ("open_alphafold_deposit" in info.operations) == (
            module is mmt.alphafold
        )
        for operation in ("example", "open_report", "explain"):
            assert hasattr(module, operation) == (info.guide is not None)


@pytest.mark.parametrize(
    "module", [pepmlm, mmt.diffpepbuilder, mmt.pepprclip, bindcraft]
)
def test_module_reads_only_its_own_pinned_review(tmp_path, module):
    example = module.example()
    assert example == api.example_report(module.info().technology)
    path = tmp_path / "review.json"
    path.write_bytes(example.raw)
    report = module.open_report(path, manifest_sha256=example.manifest_sha256)
    assert report == example
    assert module.explain(report) == example.explain()
    for key in report.outputs:
        ref = dict(result_id=example.result_id, output_id=key)
        assert module.explain(report, **ref) == example.explain_output(**ref)
    path.write_bytes(example.raw + b" ")
    with pytest.raises(EvidenceError) as error:
        module.open_report(path, manifest_sha256=example.manifest_sha256)
    assert error.value.rule == "report_pin"


def test_shared_output_id_does_not_bind_a_different_review(tmp_path):
    report = pepmlm.example()
    other = bindcraft.example()
    assert "s1" in report.outputs and "s1" in other.outputs
    path = tmp_path / "review.json"
    path.write_bytes(report.raw)
    with pytest.raises(EvidenceError) as error:
        bindcraft.open_report(path, manifest_sha256=report.manifest_sha256)
    assert error.value.rule == "report_mismatch"
    for wrong in (report, None, report.raw):
        with pytest.raises(EvidenceError) as error:
            bindcraft.explain(wrong, result_id=report.result_id, output_id="s1")
        assert error.value.rule == "report_mismatch"
    for ref in (
        dict(result_id=report.result_id, output_id="s1"),
        dict(result_id=other.result_id),
        dict(output_id="s1"),
    ):
        with pytest.raises(EvidenceError) as error:
            bindcraft.explain(other, **ref)
        assert error.value.rule == "report_reference"


def test_only_an_explicit_local_profile_can_inspect_software(monkeypatch):
    provider = api.ProviderInspection(
        "boltz-community", "boltz", "absent", False, None, ()
    )
    probe = Mock(return_value=provider)
    monkeypatch.setattr(catalogue, "inspect_provider", probe)
    monkeypatch.setattr(catalogue, "is_installed", Mock(side_effect=AssertionError))
    ref = "modelmt/boltz-2-community@1"
    assert boltz.capabilities()["inspection"] is None
    for module in (mmt.alphafold, mmt.admet_ai):
        (external,) = module.info().profiles
        check = module.info(inspect_profile=external.ref).inspection
        assert check.reasons == ("external_reader",)
        with pytest.raises(EvidenceError) as error:
            module.capabilities(inspect_profile=ref)
        assert error.value.rule == "technology_profile"
    with pytest.raises(EvidenceError) as error:
        pepmlm.info(inspect_profile=ref)
    assert error.value.rule == "no_inspection"
    with pytest.raises(ProfileLookupError):
        boltz.info(inspect_profile="Boltz")
    probe.assert_not_called()
    checked = boltz.capabilities(inspect_profile=ref)
    assert checked["inspection"]["profile"] == ref
    assert checked["inspection"]["provider_status"] == "absent"
    probe.assert_called_once_with("boltz-community")


def test_registry_rejects_conflicts_and_drops_ambiguous_family_aliases():
    guide = pepmlm.info().guide
    (profile,) = mmt.alphafold.info().profiles
    first = Technology(profiles=(profile,))
    second = Technology(profiles=(replace(profile, model="Demo", profile_id="demo"),))
    registry = build_registry((first, second))
    assert registry.by_name["demo"] is second
    assert profile.family.casefold() not in registry.by_name
    with pytest.raises(TypeError):
        registry.by_name["another"] = first
    with pytest.raises(ValueError, match="Duplicate technology"):
        build_registry(
            (
                Technology(guide=guide),
                Technology(guide=replace(guide, technology="pepmlm")),
            )
        )
    with pytest.raises(ValueError, match="Conflicting profile"):
        build_registry((first, Technology(profiles=(replace(profile, model="Other"),))))
    with pytest.raises(ValueError, match="Conflicting profile"):
        build_registry((Technology(guide=guide, profiles=(profile,)),))
    with pytest.raises(ValueError, match="Family conflicts"):
        build_registry(
            (first, Technology(guide=replace(guide, technology=profile.family)))
        )


def test_registry_limits_discovery_to_reviewed_top_level_imports():
    _, original, community = boltz.info().profiles
    entry = Technology(profiles=(original,), provider=("demo", ("__init__.py",)))
    for provider in (None, ("parent.child", ("__init__.py",)), ("demo", ())):
        with pytest.raises(ValueError, match="Invalid provider"):
            build_registry((replace(entry, provider=provider),))
    other = replace(community, model="Other", distribution=original.distribution)
    conflict = Technology(profiles=(other,), provider=("other", ("__init__.py",)))
    with pytest.raises(ValueError, match="Conflicting provider"):
        build_registry((entry, conflict))
    assert "admet-ai" not in mmt.technologies._REGISTRY.providers
