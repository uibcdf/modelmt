"""Inspect a selected Python provider without importing it or running a command."""

import base64
import csv
import hashlib
import platform
import sys
from dataclasses import dataclass, field
from datetime import datetime, timezone
from importlib import metadata, util
from importlib.machinery import ModuleSpec, PathFinder
from pathlib import Path
from types import ModuleType

from argdigest import arg_digest
from depdigest import is_installed
from packaging.specifiers import SpecifierSet
from packaging.utils import canonicalize_name
from packaging.version import Version
from smonitor import signal

from ..exceptions import EvidenceError

# The distribution, import root and identifying files are distinct choices.
# Only top-level names can be discovered without importing a parent package.
_BOLTZ = ("boltz", ("__init__.py", "main.py"))
_PROVIDERS = {"boltz": _BOLTZ, "boltz-community": _BOLTZ}


@dataclass(frozen=True, slots=True)
class ProviderInspection:
    """Local Python package evidence. No assertion about runtime readiness."""

    distribution: str
    import_name: str
    status: str
    discoverable: bool | None
    origin: Path | None
    candidates: tuple[tuple[str, str | None], ...]
    version: str | None = None
    requires_python: str | None = None
    route: str = field(default="local_python", init=False)
    python_version: str = field(default_factory=platform.python_version)
    executable: str = field(default_factory=lambda: sys.executable)
    prefix: str = field(default_factory=lambda: sys.prefix)
    checked_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


def _candidates(module, discoverable):
    """Include broken known installs, duplicate versions and foreign claimants."""
    names = {name for name, (root, _) in _PROVIDERS.items() if root == module}
    claims = set()
    if discoverable:
        # The first distribution returned by distribution(name) can hide a
        # second installation or an unrelated package sharing this import.
        try:
            providers = metadata.packages_distributions().get(module, ())
        except TypeError as error:
            # Inferred owners can require parsing a malformed wheel RECORD.
            raise ValueError("Invalid distribution inventory") from error
        for name in providers:
            claims.add(canonicalize_name(name or "", validate=True))
    # Repeating a search directory does not create a second installation.
    paths = tuple(dict.fromkeys(sys.path))
    owners = []
    for name in sorted(names | claims):
        matches = tuple(metadata.distributions(name=name, path=paths))
        if name in claims and not matches:
            raise ValueError("Cannot resolve distribution claim")
        for dist in matches:
            info = dist.metadata
            if canonicalize_name(info.get("Name") or "", validate=True) != name or any(
                len(info.get_all(key) or ()) > 1
                for key in ("Name", "Version", "Requires-Python")
            ):
                raise ValueError("Inconsistent distribution metadata")
            owners.append(
                (name, info.get("Version"), dist, info.get("Requires-Python"))
            )
    return owners


def _check_files(dist, module, filenames, origin, metadata_path):
    """Bind the import origin and implementation files to the same wheel."""
    root = dist.locate_file(module)
    if not isinstance(root, Path) or root.is_symlink():
        return "unverified"
    required = [metadata_path, *(f"{module}/{filename}" for filename in filenames)]
    paths = {relative: dist.locate_file(relative) for relative in required}
    if not all(path.is_file() for path in paths.values()):
        return "incomplete"
    if origin is None:
        return "unverified"
    if (root / "__init__.py").resolve() != origin:
        return "shadowed"
    try:
        records = dist.files or ()
    except TypeError:
        # importlib.metadata unpacks CSV fields positionally.
        return "invalid_metadata"
    for relative, path in paths.items():
        matches = [item for item in records if str(item) == relative]
        if len(matches) != 1 or path.is_symlink():
            return "unverified"
        digest = matches[0].hash
        if digest is None or digest.mode != "sha256":
            return "unverified"
        with path.open("rb") as stream:
            contents = hashlib.file_digest(stream, "sha256").digest()
        if base64.urlsafe_b64encode(contents).rstrip(b"=").decode() != digest.value:
            return "modified"
    return None


def _safe_to_probe(module):
    # Attribute access on a lazy module can execute its body.
    loaded = sys.modules.get(module)
    return loaded is None or (
        type(loaded) is ModuleType
        and isinstance(vars(loaded).get("__spec__"), ModuleSpec)
    )


@signal(tags=["modelmt", "provider"])
@arg_digest()
def inspect_provider(distribution, *, skip_digestion=False):
    """Identify boltz or boltz-community in this interpreter, without loading it.

    The distribution is required. A version is attributed only after matching
    the origin and file hashes to one owner. An identified package can still
    lack dependencies, assets or a working runtime. No fallback is selected.
    """
    if not isinstance(distribution, str) or distribution not in _PROVIDERS:
        raise EvidenceError(rule="distribution")
    module, filenames = _PROVIDERS[distribution]
    discoverable = origin = None
    candidates = ()

    def report(status, *, version=None, requires_python=None):
        return ProviderInspection(
            distribution,
            module,
            status,
            discoverable,
            origin,
            candidates,
            version=version,
            requires_python=requires_python,
        )

    if not _safe_to_probe(module):
        return report("unverified")
    loaded = sys.modules.get(module)

    # DepDigest caches availability. Recheck the origin without clearing
    # the application's cache or treating stale discovery as identity.
    try:
        discoverable = is_installed(module)
        spec = util.find_spec(module)
        if spec is not None and spec.has_location and spec.origin:
            origin = Path(spec.origin).resolve()
    except OSError:
        return report("unreadable")
    if discoverable != (spec is not None):
        return report("discovery_changed")

    try:
        owners = _candidates(module, discoverable)
        candidates = tuple((name, version) for name, version, _, _ in owners)
        if not owners:
            return report("unverified" if discoverable else "absent")
        if len(owners) > 1:
            return report("ambiguous")
        name, version, dist, requires_python = owners[0]
        if name != distribution:
            return report("different_distribution")
        if not discoverable:
            return report("incomplete")
        if loaded is not None:
            # find_spec returns the cached spec for an already imported
            # module, even when a fresh path lookup would load another file.
            current = PathFinder.find_spec(module)
            source = vars(loaded).get("__file__")
            if (
                current is None
                or not current.origin
                or Path(current.origin).resolve() != origin
                or not source
                or Path(source).resolve() != origin
            ):
                return report("shadowed")
        if not version:
            return report("invalid_metadata")
        Version(version)
        requirement = SpecifierSet(requires_python or "")
        metadata_path = f"{name.replace('-', '_')}-{version}.dist-info/METADATA"
        failure = _check_files(dist, module, filenames, origin, metadata_path)
        if failure:
            return report(failure)
        status = "identified"
        if requires_python and platform.python_version() not in requirement:
            status = "incompatible_python"
        return report(status, version=version, requires_python=requires_python)
    except OSError:
        return report("unreadable")
    except (KeyError, ValueError, csv.Error, metadata.PackageNotFoundError):
        return report("invalid_metadata")
