"""Local registry controls use two inert text files with the same byte count."""

import hashlib
import json
import os
import shutil
import subprocess
import sys
from copy import deepcopy
from dataclasses import FrozenInstanceError
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import Mock

import pytest

from modelmt import experimental as mmt
from modelmt.exceptions import EvidenceError, ProfileLookupError
from modelmt.experimental import assets, catalogue

ROOT = Path(__file__).resolve().parents[1] / "devguide/evidence/assets"
PIN = "40e477a416eb00e60a26d78b118c0a6dd3be0a82fd87e2265de382e8d0edb59a"
REF = "example/inert@1"
PROFILE = "modelmt/boltz-2-community@1"
OTHER = "modelmt/boltz-2-original@1"


@pytest.fixture
def registry():
    return mmt.open_asset_registry(ROOT / "registry.json", manifest_sha256=PIN.upper())


@pytest.fixture
def entry():
    return json.loads((ROOT / "registry.json").read_bytes())["entries"][0]


def _registry(*entries):
    raw = json.dumps(
        {"schema": "modelmt.asset_registry@1", "entries": entries}
    ).encode()
    return mmt.AssetRegistry(raw=raw, manifest_sha256=hashlib.sha256(raw).hexdigest())


def test_example_selection_and_relocation(registry, tmp_path):
    assert registry.manifest_sha256 == PIN
    (chosen,) = registry.list_assets(profile_ref=PROFILE)
    assert chosen == registry.get_assets(REF) == registry.list_assets()[0]
    assert chosen.ref == REF and chosen.revision == 1
    assert "synthetic" in chosen.source and "Test only" in chosen.permitted_use
    assert registry.list_assets(profile_ref=OTHER) == ()
    with pytest.raises(FrozenInstanceError):
        chosen.revision = 2
    with pytest.raises(FrozenInstanceError):
        chosen.files[0].role = "config"
    start = datetime.now(timezone.utc)
    first = mmt.verify_assets(registry, REF, root=ROOT)
    assert first.available is True and first.manifest_sha256 == PIN
    assert [f.file.filename for f in first.files] == ["first.txt", "second.txt"]
    assert all(
        f.status == "verified" and f.observed_sha256 == f.file.sha256
        for f in first.files
    )
    for file in chosen.files:
        shutil.copyfile(ROOT / file.filename, tmp_path / file.filename)
    moved = mmt.verify_assets(registry, REF, root=str(tmp_path))
    assert first.root != moved.root == tmp_path
    assert first.assets == moved.assets and first.files == moved.files
    assert start <= first.checked_at <= moved.checked_at <= datetime.now(timezone.utc)


def test_exact_revisions_survive_a_replacement(entry, tmp_path):
    newer = deepcopy(entry)
    newer.update(revision=2, permitted_use=None)
    newer["files"][0]["sha256"] = hashlib.sha256(b"Inert file C\n").hexdigest()
    registry = _registry(newer, entry)
    assert registry.get_assets("example/inert@2").permitted_use is None
    for ref in ("inert", "example/inert", "example/inert@3", "other/inert@1"):
        with pytest.raises(EvidenceError) as caught:
            registry.get_assets(ref)
        assert caught.value.rule == "asset_ref"
    for name in ("first.txt", "second.txt"):
        shutil.copyfile(ROOT / name, tmp_path / name)
    old = mmt.verify_assets(registry, REF, root=tmp_path)
    (tmp_path / "first.txt").write_bytes(b"Inert file C\n")
    second = mmt.verify_assets(registry, REF, root=tmp_path)
    assert old.available and second.available is False
    assert [f.status for f in second.files] == ["sha256_mismatch", "verified"]
    assert mmt.verify_assets(registry, "example/inert@2", root=tmp_path).available
    assert old.assets == second.assets and old.files[0].status == "verified"


def test_pin_precedes_decoding_and_no_files_are_opened_for_browsing(
    tmp_path, monkeypatch
):
    path = tmp_path / "registry.json"
    path.write_bytes(b"\xff")
    with pytest.raises(EvidenceError) as caught:
        mmt.open_asset_registry(path, manifest_sha256=PIN)
    assert caught.value.rule == "asset_pin"
    path.write_bytes((ROOT / "registry.json").read_bytes() + b" ")
    with pytest.raises(EvidenceError, match="SHA-256"):
        mmt.open_asset_registry(path, manifest_sha256=PIN)
    path.write_bytes((ROOT / "registry.json").read_bytes())
    registry = mmt.open_asset_registry(path, manifest_sha256=PIN)
    path.unlink()
    monkeypatch.setattr(assets, "_regular_file", Mock(side_effect=AssertionError))
    assert registry.get_assets(REF) in registry.list_assets(profile_ref=PROFILE)


@pytest.mark.parametrize(
    "raw",
    [
        b"\xff",
        b"{",
        b"[]",
        b'{"schema":"modelmt.asset_registry@2","entries":[]}',
        b'{"schema":"modelmt.asset_registry@1","entries":[],"entries":[]}',
        b'{"schema":"modelmt.asset_registry@1","entries":[],"latest":"x"}',
    ],
)
def test_malformed_or_ambiguous_json(raw):
    with pytest.raises(EvidenceError) as caught:
        mmt.AssetRegistry(raw=raw, manifest_sha256=hashlib.sha256(raw).hexdigest())
    assert caught.value.rule == "asset_manifest"


@pytest.mark.parametrize(
    "changes",
    [
        {"asset_id": "unscoped"},
        {"revision": True},
        {"revision": 0},
        {"profile_ref": "Boltz-2"},
        {"source": ""},
        {"permitted_use": True},
        {"files": []},
        {"unexpected": 1},
    ],
)
def test_invalid_entry(entry, changes):
    with pytest.raises(EvidenceError) as caught:
        _registry({**entry, **changes})
    assert caught.value.rule == "asset_manifest"


@pytest.mark.parametrize(
    "changes",
    [
        {"filename": "../outside"},
        {"filename": "/outside"},
        {"filename": "sub/path"},
        {"filename": "a\\b"},
        {"filename": "C:other"},
        {"filename": "https://example.invalid"},
        {"filename": "."},
        {"filename": "a\x00b"},
        {"role": ""},
        {"size_bytes": -1},
        {"size_bytes": True},
        {"sha256": "g" * 64},
        {"url": "unused"},
    ],
)
def test_invalid_member(entry, changes):
    entry["files"][0].update(changes)
    with pytest.raises(EvidenceError) as caught:
        _registry(entry)
    assert caught.value.rule == "asset_file"


def test_conflicting_declarations(entry):
    with pytest.raises(EvidenceError, match="unique"):
        _registry(entry, {**entry, "source": "another source"})
    entry["files"][1]["filename"] = "FIRST.txt"
    with pytest.raises(EvidenceError, match="unique"):
        _registry(entry)


def test_missing_directory_and_short_copy(registry, tmp_path):
    absent = mmt.verify_assets(registry, REF, root=tmp_path / "absent")
    assert absent.available is False and all(
        f.status == "missing" for f in absent.files
    )
    (tmp_path / "first.txt").write_bytes(b"abc")
    check = mmt.verify_assets(registry, REF, root=tmp_path)
    assert [f.status for f in check.files] == ["size_mismatch", "missing"]
    assert check.files[0].observed_size_bytes == 3
    assert check.files[0].observed_sha256 is None
    assert str(tmp_path) not in repr(check)


def test_swapping_two_valid_members_fails_both_checks(registry, tmp_path):
    for src, dst in (("first", "second"), ("second", "first")):
        shutil.copyfile(ROOT / f"{src}.txt", tmp_path / f"{dst}.txt")
    result = mmt.verify_assets(registry, REF, root=tmp_path)
    assert result.available is False
    assert [f.status for f in result.files] == ["sha256_mismatch"] * 2
    assert result.files[0].observed_sha256 == result.files[1].file.sha256


def test_manifest_must_be_a_bounded_regular_file(tmp_path):
    link = tmp_path / "link"
    link.symlink_to(ROOT / "registry.json")
    large = tmp_path / "large"
    large.write_bytes(b" " * (1024 * 1024 + 1))
    for path in (tmp_path, tmp_path / "absent", link, large):
        with pytest.raises(EvidenceError) as caught:
            mmt.open_asset_registry(path, manifest_sha256=PIN)
        assert caught.value.rule == "asset_manifest_file"
        assert str(tmp_path) not in str(caught.value)


def test_links_directories_and_special_files_are_never_read(registry, tmp_path):
    link = tmp_path / "root"
    link.symlink_to(ROOT, target_is_directory=True)
    refused = mmt.verify_assets(registry, REF, root=link)
    assert not refused.available and all(
        f.status == "unsafe_root" for f in refused.files
    )
    (tmp_path / "first.txt").symlink_to(ROOT / "first.txt")
    second = tmp_path / "second.txt"
    second.mkdir()
    result = mmt.verify_assets(registry, REF, root=tmp_path)
    assert [f.status for f in result.files] == ["unsafe_file", "unsafe_file"]
    if hasattr(os, "mkfifo"):
        second.rmdir()
        os.mkfifo(second)
        assert (
            mmt.verify_assets(registry, REF, root=tmp_path).files[1].status
            == "unsafe_file"
        )


@pytest.mark.parametrize("replace_after", [1, 2])
def test_replaced_during_read_is_not_verified(
    monkeypatch, registry, tmp_path, replace_after
):
    for file in registry.get_assets(REF).files:
        shutil.copyfile(ROOT / file.filename, tmp_path / file.filename)
    digest = hashlib.file_digest
    first = tmp_path / "first.txt"
    replacement = tmp_path / "replacement"
    replacement.write_bytes(first.read_bytes())
    count = 0

    def replace_after_read(stream, algorithm):
        nonlocal count
        seen = digest(stream, algorithm)
        count += 1
        if count == replace_after:
            replacement.replace(first)
        return seen

    monkeypatch.setattr(assets.hashlib, "file_digest", replace_after_read)
    report = mmt.verify_assets(registry, REF, root=tmp_path)
    assert report.available is False
    assert [f.status for f in report.files] == ["changed", "verified"]
    assert report.files[0].observed_sha256 == report.files[0].file.sha256


def test_inconclusive_read_is_distinct_from_missing(monkeypatch, registry):
    monkeypatch.setattr(assets, "_regular_file", Mock(side_effect=PermissionError))
    report = mmt.verify_assets(registry, REF, root=ROOT)
    assert report.available is None and all(
        f.status == "unreadable" for f in report.files
    )
    monkeypatch.delattr(os, "O_NOFOLLOW")
    report = mmt.verify_assets(registry, REF, root=ROOT)
    assert report.available is None and report.files[0].status == "unsupported_platform"


def test_role_and_route_fail_before_any_file_or_provider_probe(
    entry, registry, monkeypatch
):
    for module, name in (
        (assets, "_check_files"),
        (catalogue, "inspect_provider"),
        (catalogue, "is_installed"),
    ):
        monkeypatch.setattr(module, name, Mock(side_effect=AssertionError))
    for profile in (OTHER, "modelmt/boltz-2-archive@1"):
        with pytest.raises(EvidenceError) as caught:
            mmt.get_capabilities(profile, registry=registry, asset_ref=REF, root=ROOT)
        assert caught.value.rule == "asset_profile"
    future = _registry({**entry, "profile_ref": "modelmt/boltz-2-community@2"})
    assert future.get_assets(REF).profile_ref.endswith("@2")
    with pytest.raises(ProfileLookupError, match="revision"):
        mmt.verify_assets(future, REF, root=ROOT)
    archive = _registry({**entry, "profile_ref": "modelmt/boltz-2-archive@1"})
    with pytest.raises(EvidenceError, match="local Python profile"):
        mmt.verify_assets(archive, REF, root=ROOT)
    entry["files"][0]["role"] = "config"
    with pytest.raises(EvidenceError) as caught:
        mmt.verify_assets(_registry(entry), REF, root=ROOT)
    assert caught.value.rule == "asset_roles"


def test_selection_requires_all_three_arguments(registry, monkeypatch):
    monkeypatch.setattr(catalogue, "inspect_provider", Mock(side_effect=AssertionError))
    options = dict(registry=registry, asset_ref=REF, root=ROOT)
    for key in options:
        with pytest.raises(EvidenceError) as caught:
            mmt.get_capabilities(
                PROFILE, **{k: v for k, v in options.items() if k != key}
            )
        assert caught.value.rule == "asset_selection"
    for key, value in (("registry", {}), ("asset_ref", ""), ("root", "")):
        with pytest.raises(EvidenceError):
            mmt.get_capabilities(PROFILE, **{**options, key: value})


def test_capabilities_recheck_files_and_never_grant_execution(
    registry, tmp_path, monkeypatch
):
    observation = mmt.ProviderInspection(
        "boltz-community", "boltz", "absent", False, None, ()
    )
    inspect = Mock(return_value=observation)
    monkeypatch.setattr(catalogue, "inspect_provider", inspect)
    profile = mmt.get_profile(PROFILE)
    before = mmt.get_capabilities(profile)
    assert before.asset_check is None and before.assets_available is None
    args = dict(registry=registry, asset_ref=REF, root=tmp_path)
    for item in registry.get_assets(REF).files:
        shutil.copyfile(ROOT / item.filename, tmp_path / item.filename)
    first = mmt.get_capabilities(profile, **args)
    (tmp_path / "second.txt").unlink()
    later = mmt.get_capabilities(PROFILE, **args)
    assert first.assets_available is True and later.assets_available is False
    assert (
        first.asset_check.assets == later.asset_check.assets == registry.get_assets(REF)
    )
    assert later.asset_check.files[1].status == "missing"
    assert (
        "assets_unverified" in later.reasons
        and "assets_unverified" not in first.reasons
    )
    assert inspect.call_count == 3
    for report in (before, first, later):
        assert report.provider == observation
        assert (
            not report.executable
            and report.authorized is report.scientifically_evaluated is None
        )
        assert "provider_absent" in report.reasons


def test_standalone_verification_is_read_only_and_offline():
    code = """
import os, sys
from pathlib import Path
from modelmt import experimental as mmt
from modelmt.experimental import catalogue

def reject(*args):
    raise AssertionError("Unexpected provider or reader inspection")

catalogue.inspect_provider = catalogue.is_installed = reject
events = []
def observe(event, args):
    if (event.startswith(("socket.", "os.system", "subprocess."))
        or event == "open" and args[2] & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC)):
        events.append(event)
        raise AssertionError(event)
sys.addaudithook(observe)
root = Path(sys.argv[1])
registry = mmt.open_asset_registry(root / "registry.json", manifest_sha256=sys.argv[2])
assert mmt.verify_assets(registry, sys.argv[3], root=root).available
assert not {"molsysmt", "boltz", "torch", "sabueso", "viablemt"}.intersection(sys.modules)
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
            REF,
        ],
        capture_output=True,
        text=True,
        timeout=20,
        check=False,
    )
    assert result.returncode == 0, result.stderr
