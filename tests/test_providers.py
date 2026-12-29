"""Distribution identity controls that do not require an installed predictor."""

import base64
import hashlib
import platform
import subprocess
import sys
from dataclasses import FrozenInstanceError
from datetime import datetime, timezone
from importlib import util
from types import ModuleType

import depdigest
import pytest

from modelmt import experimental as mmt
from modelmt.exceptions import EvidenceError


def _layout(root, name="boltz-community", version="2.16.2", requires=">=3.11"):
    """Construct an inert installed wheel layout, including its local RECORD."""
    package = root / "boltz"
    package.mkdir(exist_ok=True)
    info = root / f"{name.replace('-', '_')}-{version}.dist-info"
    info.mkdir()
    (info / "top_level.txt").write_text("boltz\n")
    (info / "METADATA").write_text(
        f"Metadata-Version: 2.1\nName: {name}\nVersion: {version}\n"
        + (f"Requires-Python: {requires}\n" if requires is not None else "")
    )
    for filename in ("__init__.py", "main.py"):
        (package / filename).write_text("raise AssertionError('Engine imported')\n")
    rows = []
    for path in (package / "__init__.py", package / "main.py", info / "METADATA"):
        data = path.read_bytes()
        digest = base64.urlsafe_b64encode(hashlib.sha256(data).digest()).rstrip(b"=")
        rows.append(
            f"{path.relative_to(root).as_posix()},sha256={digest.decode()},{len(data)}\n"
        )
    (info / "RECORD").write_text("".join(rows))
    return info


@pytest.fixture(scope="module", autouse=True)
def preserve_import_path():
    """No provider fixture may hide dependencies from the next test module."""
    original = sys.path.copy()
    yield
    assert sys.path == original


@pytest.fixture
def site(tmp_path, monkeypatch):
    # Isolate both Python and importlib.metadata from the developer's packages.
    # Mutate only this list. syspath_prepend would restore its contents into
    # the original sys.path after monkeypatch undoes the attribute replacement.
    monkeypatch.setattr(sys, "path", [str(tmp_path)])
    monkeypatch.delitem(sys.modules, "boltz", raising=False)
    depdigest.is_installed.cache_clear()
    yield tmp_path
    depdigest.is_installed.cache_clear()


def test_identifies_selected_distribution_and_active_environment(site):
    _layout(site)
    start = datetime.now(timezone.utc)
    report = mmt.inspect_provider(distribution="Boltz_Community")
    assert report.status == "identified"
    assert report.route == "local_python"
    assert report.distribution == "boltz-community" and report.import_name == "boltz"
    assert report.candidates == (("boltz-community", "2.16.2"),)
    assert report.version == "2.16.2" and report.requires_python == ">=3.11"
    assert report.discoverable and report.origin == site / "boltz" / "__init__.py"
    assert report.executable == sys.executable and report.prefix == sys.prefix
    assert report.python_version == platform.python_version()
    assert start <= report.checked_at <= datetime.now(timezone.utc)
    assert "boltz" not in sys.modules
    with pytest.raises(FrozenInstanceError):
        report.status = "modified"


def test_absence_and_missing_install_hints(site):
    report = mmt.inspect_provider("boltz")
    assert report.status == "absent" and report.discoverable is False
    assert report.candidates == () and report.version is report.origin is None
    inventory = depdigest.get_info("modelmt", format="dict")["dependencies"]
    entry = next(row for row in inventory if row["library"] == "boltz")
    assert entry["type"] == "soft" and not entry["installed"]
    assert entry["install"] == {"pypi": None, "conda": None}


def test_different_distribution_is_never_selected(site):
    _layout(site)
    report = mmt.inspect_provider("boltz")
    assert report.status == "different_distribution" and report.discoverable
    assert report.candidates == (("boltz-community", "2.16.2"),)
    assert report.distribution == "boltz" and report.version is None


@pytest.mark.parametrize("other", ["boltz", "boltz-community", "third-party"])
def test_shared_import_or_duplicate_install_is_ambiguous(site, other):
    _layout(site)
    _layout(site, other, "2.2.1")
    report = mmt.inspect_provider("boltz-community")
    assert report.status == "ambiguous" and report.version is None
    assert sorted(report.candidates) == sorted(
        [("boltz-community", "2.16.2"), (other, "2.2.1")]
    )


def test_repeated_path_to_one_installation(site):
    _layout(site)
    sys.path.insert(0, str(site))
    assert mmt.inspect_provider("boltz-community").status == "identified"


def test_unresolvable_foreign_claim_prevents_attribution(site):
    _layout(site)
    other = _layout(site, "other")
    other.rename(site / "wrong-2.16.2.dist-info")
    assert mmt.inspect_provider("boltz-community").status == "invalid_metadata"


def test_python_requirement_is_separate_from_discovery(site):
    _layout(site, "boltz", "2.2.1", ">=3.10,<3.13")
    report = mmt.inspect_provider("boltz")
    expected = "incompatible_python" if sys.version_info >= (3, 13) else "identified"
    assert report.status == expected and report.discoverable
    assert report.version == "2.2.1" and report.requires_python == ">=3.10,<3.13"


def test_missing_python_declaration_stays_unknown(site):
    _layout(site, requires=None)
    report = mmt.inspect_provider("boltz-community")
    assert report.status == "identified" and report.requires_python is None


def test_unowned_and_shadowing_modules(site):
    shadow = site / "shadow"
    shadow.mkdir()
    source = shadow / "boltz.py"
    source.write_text("raise AssertionError('Shadow imported')\n")
    sys.path.insert(0, str(shadow))
    assert mmt.inspect_provider("boltz-community").status == "unverified"
    _layout(site)
    report = mmt.inspect_provider("boltz-community")
    assert report.status == "shadowed" and report.origin == source
    assert report.version is None and "boltz" not in sys.modules


def test_preloaded_module_needs_consistent_origin(site, monkeypatch):
    _layout(site)
    fake = ModuleType("boltz")
    spec = util.find_spec("boltz")
    monkeypatch.setitem(sys.modules, "boltz", fake)
    assert mmt.inspect_provider("boltz-community").status == "unverified"
    fake.__spec__ = spec
    fake.__file__ = str(site / "elsewhere.py")
    assert mmt.inspect_provider("boltz-community").status == "shadowed"
    fake.__file__ = spec.origin
    assert mmt.inspect_provider("boltz-community").status == "identified"
    shadow = site / "shadow"
    shadow.mkdir()
    (shadow / "boltz.py").write_text("raise AssertionError('Imported')\n")
    sys.path.insert(0, str(shadow))
    assert mmt.inspect_provider("boltz-community").status == "shadowed"


def test_changed_discovery_does_not_clear_application_cache(site):
    assert not depdigest.is_installed("boltz")
    _layout(site)
    assert mmt.inspect_provider("boltz-community").status == "discovery_changed"
    assert not depdigest.is_installed("boltz")


def test_inspection_does_not_activate_a_lazy_module(site, monkeypatch):
    _layout(site)
    spec = util.find_spec("boltz")
    spec.loader = util.LazyLoader(spec.loader)
    lazy = util.module_from_spec(spec)
    monkeypatch.setitem(sys.modules, "boltz", lazy)
    spec.loader.exec_module(lazy)
    # Reading an attribute would run the fixture's failing module body.
    assert mmt.inspect_provider("boltz-community").status == "unverified"


@pytest.mark.parametrize("filename", ["__init__.py", "main.py", "METADATA"])
def test_changed_provider_bytes_are_never_attributed(site, filename):
    info = _layout(site)
    path = (info if filename == "METADATA" else site / "boltz") / filename
    path.write_bytes(path.read_bytes() + b"\n")
    report = mmt.inspect_provider("boltz-community")
    assert report.status == "modified" and report.version is None


def test_missing_record(site):
    info = _layout(site)
    (info / "RECORD").unlink()
    assert mmt.inspect_provider("boltz-community").status == "unverified"


def test_duplicate_file_claim(site):
    record = _layout(site) / "RECORD"
    data = record.read_text()
    record.write_text(data + data.splitlines(keepends=True)[0])
    assert mmt.inspect_provider("boltz-community").status == "unverified"


@pytest.mark.parametrize("top_level", [False, True])
def test_malformed_record(site, top_level):
    info = _layout(site)
    if not top_level:
        (info / "top_level.txt").unlink()
    (info / "RECORD").write_text("boltz/__init__.py,hash,size,unexpected\n")
    assert mmt.inspect_provider("boltz-community").status == "invalid_metadata"


@pytest.mark.parametrize("filename", ["__init__.py", "main.py"])
@pytest.mark.parametrize("keep_record", [False, True])
def test_incomplete_package(site, filename, keep_record):
    info = _layout(site)
    if not keep_record:
        (info / "RECORD").unlink()
    (site / "boltz" / filename).unlink()
    assert mmt.inspect_provider("boltz-community").status == "incomplete"


def test_invalid_python_requirement(site):
    _layout(site, requires="not a specifier")
    assert mmt.inspect_provider("boltz-community").status == "invalid_metadata"


def test_malformed_version_and_duplicate_identity(site):
    info = _layout(site)
    path = info / "METADATA"
    data = path.read_text()
    path.write_text(data + "Version: 2.16.3\n")
    assert mmt.inspect_provider("boltz-community").status == "invalid_metadata"
    path.write_text(data.replace("2.16.2", "invalid"))
    assert mmt.inspect_provider("boltz-community").status == "invalid_metadata"


def test_failed_metadata_read_is_not_absence(site, monkeypatch):
    _layout(site)

    def unavailable():
        raise PermissionError("metadata is not readable")

    monkeypatch.setattr("importlib.metadata.packages_distributions", unavailable)
    report = mmt.inspect_provider("boltz-community")
    assert report.status == "unreadable" and report.version is None


@pytest.mark.parametrize("name", [None, "", "boltz2", "boltz.main", "boltz==2.2.1"])
def test_requires_a_known_distribution(name):
    with pytest.raises(EvidenceError, match="boltz-community"):
        mmt.inspect_provider(name)
    with pytest.raises(EvidenceError):
        mmt.inspect_provider(name, skip_digestion=True)


def test_inspection_issues_no_engine_import_command_or_network_request(tmp_path):
    _layout(tmp_path)
    script = """
import sys
from modelmt import experimental as mmt
sys.path[:] = [sys.argv[1]]
attempts = []
def audit(event, args):
    engine = event == 'import' and args[0].split('.')[0] in {'torch', 'boltz', 'molsysmt'}
    if engine or event.startswith(('socket.', 'subprocess.', 'os.system')):
        attempts.append(event)
        raise AssertionError(event)
sys.addaudithook(audit)
assert mmt.inspect_provider('boltz-community').status == 'identified'
assert not attempts and not {'boltz', 'torch', 'molsysmt'}.intersection(sys.modules)
"""
    result = subprocess.run(
        [
            sys.executable,
            *(["-P"] if sys.flags.safe_path else []),
            "-B",
            "-c",
            script,
            str(tmp_path),
        ],
        text=True,
        capture_output=True,
        timeout=20,
        check=False,
    )
    assert result.returncode == 0, result.stderr


def test_assistance_distinguishes_python_incompatibility_and_no_adapter(site):
    _layout(site, version="2.14.0", requires="<3")
    info = mmt.assist("Boltz", inspect_profile="modelmt/boltz-2-community@1")
    data = info.to_dict()
    local = data["inspection"]
    assert local["provider_status"] == "incompatible_python"
    assert local["version"] == "2.14.0" and local["requires_python"] == "<3"
    assert "unreviewed_version" in local["reasons"]
    assert data["execution_reason"] == "no_execution_adapter"
    assert str(site) not in str(data) and str(site) not in info.explain()
    assert "excludes this Python" in info.explain()
    assert "differs from the one reviewed" in info.explain()
    assert "boltz" not in sys.modules
