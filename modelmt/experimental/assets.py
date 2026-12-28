"""Pinned descriptions of model files, independent of local availability."""

import hashlib
import json
import os
import re
import stat
from contextlib import contextmanager
from dataclasses import InitVar, dataclass, field, replace
from datetime import datetime, timezone
from pathlib import Path

from argdigest import arg_digest
from smonitor import signal

from ..exceptions import EvidenceError

_MAX_MANIFEST_BYTES = 1024 * 1024
_NAME = r"[a-zA-Z0-9][a-zA-Z0-9_.-]*"
_ASSET_ID = rf"{_NAME}/{_NAME}"
_PROFILE_REF = rf"{_ASSET_ID}@[1-9][0-9]*"


@dataclass(frozen=True, slots=True)
class AssetFile:
    """A member of one revision, with a role and expected byte identity."""

    role: str
    filename: str
    size_bytes: int
    sha256: str


@dataclass(frozen=True, slots=True)
class ModelAssets:
    """One owner's ordered set of files for one catalogue profile."""

    asset_id: str
    revision: int
    profile_ref: str
    source: str
    permitted_use: str | None
    files: tuple[AssetFile, ...]

    @property
    def ref(self) -> str:
        return f"{self.asset_id}@{self.revision}"


def _unique_object(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("Duplicate field")
    return result


def _text(value):
    return (
        isinstance(value, str)
        and bool(value)
        and value.isprintable()
        and value == value.strip()
    )


def _matches(value, pattern):
    return isinstance(value, str) and re.fullmatch(pattern, value) is not None


def _file(row):
    if not isinstance(row, dict) or set(row) != {
        "role",
        "filename",
        "size_bytes",
        "sha256",
    }:
        raise EvidenceError(rule="asset_file")
    item = AssetFile(**row)
    if not (
        _matches(item.role, _NAME)
        and _matches(item.filename, _NAME)
        and not item.filename.endswith(".")
        and type(item.size_bytes) is int
        and item.size_bytes >= 0
        and _matches(item.sha256, "[0-9a-f]{64}")
    ):
        raise EvidenceError(rule="asset_file")
    return item


def _entry(row):
    keys = {"asset_id", "revision", "profile_ref", "source", "permitted_use", "files"}
    if not (
        isinstance(row, dict)
        and set(row) == keys
        and _matches(row["asset_id"], _ASSET_ID)
        and type(row["revision"]) is int
        and row["revision"] > 0
        and _matches(row["profile_ref"], _PROFILE_REF)
        and _text(row["source"])
        and (row["permitted_use"] is None or _text(row["permitted_use"]))
        and isinstance(row["files"], list)
        and row["files"]
    ):
        raise EvidenceError(rule="asset_manifest")
    files = tuple(_file(item) for item in row["files"])
    if len({f.filename.casefold() for f in files}) != len(files):
        raise EvidenceError(rule="asset_conflict")
    return ModelAssets(**{**row, "files": files})


@dataclass(frozen=True, slots=True, kw_only=True)
class AssetRegistry:
    """A read-only inventory. Retain the manifest pin alongside each chosen ref."""

    manifest_sha256: str
    raw: InitVar[bytes]
    entries: tuple[ModelAssets, ...] = field(init=False)

    def __post_init__(self, raw):
        if not isinstance(raw, bytes) or len(raw) > _MAX_MANIFEST_BYTES:
            raise EvidenceError(rule="asset_manifest_file")
        if hashlib.sha256(raw).hexdigest() != self.manifest_sha256:
            raise EvidenceError(rule="asset_pin")
        try:
            doc = json.loads(raw.decode("utf-8"), object_pairs_hook=_unique_object)
        except (ValueError, RecursionError):
            raise EvidenceError(rule="asset_manifest") from None
        if not (
            isinstance(doc, dict)
            and set(doc) == {"schema", "entries"}
            and doc["schema"] == "modelmt.asset_registry@1"
            and isinstance(doc["entries"], list)
        ):
            raise EvidenceError(rule="asset_manifest")
        entries = tuple(_entry(row) for row in doc["entries"])
        if len({item.ref for item in entries}) != len(entries):
            raise EvidenceError(rule="asset_conflict")
        object.__setattr__(self, "entries", entries)

    def list_assets(self, *, profile_ref=None) -> tuple[ModelAssets, ...]:
        """Filter descriptions by an exact profile reference without probing files."""
        if profile_ref is None:
            return self.entries
        if not _matches(profile_ref, _PROFILE_REF):
            raise EvidenceError(rule="asset_profile")
        return tuple(item for item in self.entries if item.profile_ref == profile_ref)

    def get_assets(self, asset_ref) -> ModelAssets:
        """Resolve one exact asset revision. Never infer a default revision."""
        for item in self.entries:
            if isinstance(asset_ref, str) and item.ref == asset_ref:
                return item
        raise EvidenceError(rule="asset_ref")


@contextmanager
def _regular_file(name, *, directory=None):
    """Open only a regular file and check its identity across the open."""
    before = os.stat(name, dir_fd=directory, follow_symlinks=False)
    if not stat.S_ISREG(before.st_mode):
        raise _UnsafeFile
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
    with os.fdopen(os.open(name, flags, dir_fd=directory), "rb") as stream:
        opened = os.fstat(stream.fileno())
        if not stat.S_ISREG(opened.st_mode) or not os.path.samestat(before, opened):
            raise _UnsafeFile
        yield stream, opened


class _UnsafeFile(OSError):
    """The file is special, a link or was replaced while opening it."""


@signal(tags=["modelmt", "assets"])
@arg_digest()
def open_asset_registry(
    manifest, *, manifest_sha256, skip_digestion=False
) -> AssetRegistry:
    """Check the SHA-256 of the original bytes before parsing a local registry."""
    path = Path(manifest)
    try:
        with _regular_file(path) as (stream, _):
            raw = stream.read(_MAX_MANIFEST_BYTES + 1)
    except OSError:
        raise EvidenceError(rule="asset_manifest_file") from None
    return AssetRegistry(raw=raw, manifest_sha256=manifest_sha256)


@dataclass(frozen=True, slots=True)
class AssetFileCheck:
    """One local observation, retaining the expected role and identity."""

    file: AssetFile
    status: str
    observed_size_bytes: int | None = None
    observed_sha256: str | None = None


@dataclass(frozen=True, slots=True)
class AssetCheck:
    """A point-in-time observation of local files. No model was loaded."""

    manifest_sha256: str
    assets: ModelAssets
    root: Path = field(repr=False)
    files: tuple[AssetFileCheck, ...]
    checked_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    @property
    def available(self) -> bool | None:
        """A known mismatch takes precedence over an inconclusive observation."""
        statuses = {item.status for item in self.files}
        if statuses - {"verified", "unreadable", "unsupported_platform"}:
            return False
        return True if statuses == {"verified"} else None


def _version(info):
    return info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns


def _check_file(item, directory, versions):
    try:
        with _regular_file(item.filename, directory=directory) as (stream, before):
            if before.st_size != item.size_bytes:
                return AssetFileCheck(item, "size_mismatch", before.st_size)
            digest = hashlib.file_digest(stream, "sha256").hexdigest()
            after = os.fstat(stream.fileno())
            if _version(before) != _version(after):
                return AssetFileCheck(item, "changed", after.st_size, digest)
            versions[item.filename] = _version(after)
    except _UnsafeFile:
        return AssetFileCheck(item, "unsafe_file")
    except FileNotFoundError:
        return AssetFileCheck(item, "missing")
    except OSError:
        return AssetFileCheck(item, "unreadable")
    status = "verified" if digest == item.sha256 else "sha256_mismatch"
    return AssetFileCheck(item, status, after.st_size, digest)


def _check_directory(assets, root, directory):
    versions = {}
    reports = [_check_file(item, directory, versions) for item in assets.files]
    # The first member could have changed while hashing the last. Recheck
    # both the selected directory and the names before reporting a match.
    for index, report in enumerate(reports):
        if report.status != "verified":
            continue
        name = report.file.filename
        try:
            current = os.stat(name, dir_fd=directory, follow_symlinks=False)
            if _version(current) == versions[name] and os.path.samestat(
                os.fstat(directory), root.lstat()
            ):
                continue
            status = "changed"
        except FileNotFoundError:
            status = "changed"
        except OSError:
            status = "unreadable"
        reports[index] = replace(report, status=status)
    return tuple(reports)


def _check_files(assets, root):
    # Keep lookup relative to one directory descriptor for the whole set.
    # On hosts without that facility, fail closed before opening any members.
    if not hasattr(os, "O_DIRECTORY") or not hasattr(os, "O_NOFOLLOW"):
        status = "unsupported_platform"
    else:
        try:
            directory = os.open(root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        except FileNotFoundError:
            status = "missing"
        except NotADirectoryError:
            status = "unsafe_root"
        except OSError:
            status = "unreadable"
        else:
            try:
                return _check_directory(assets, root, directory)
            finally:
                os.close(directory)
    return tuple(AssetFileCheck(item, status) for item in assets.files)


def _check_association(profile, assets):
    if profile.route != "local_python" or profile.ref != assets.profile_ref:
        raise EvidenceError(rule="asset_profile")
    if {item.role for item in assets.files} != set(profile.asset_roles):
        raise EvidenceError(rule="asset_roles")


def _verify_selected(profile, registry, assets, root):
    _check_association(profile, assets)
    location = Path(root).absolute()
    return AssetCheck(
        registry.manifest_sha256, assets, location, _check_files(assets, location)
    )
