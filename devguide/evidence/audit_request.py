"""Compare two provider selections and two observations of the same inert files."""

import json
import shutil
import sys
from dataclasses import asdict
from pathlib import Path
from tempfile import TemporaryDirectory

if __package__:
    from .offline_support import ALL_ENGINES, watch_offline
else:
    from offline_support import ALL_ENGINES, watch_offline

PIN = "40e477a416eb00e60a26d78b118c0a6dd3be0a82fd87e2265de382e8d0edb59a"


def _observation(checked):
    """Keep evidence for this check without copying local paths into the report."""
    resolution = checked.resolution
    support = checked.capabilities
    if support is None or support.provider is None:
        raise ValueError(f"Expected a local provider check, got {checked.reasons}")
    check = support.asset_check
    return {
        "checked_at": checked.checked_at.isoformat(),
        "python": support.python_version,
        "request_id": checked.request.request_id,
        "resolution_id": resolution.resolution_id,
        "profile": support.profile.ref,
        "distribution": support.provider.distribution,
        "provider_status": support.provider.status,
        "provider_version": support.provider.version,
        "asset_ref": resolution.asset_ref,
        "manifest_sha256": resolution.manifest_sha256,
        "files": [asdict(item) for item in check.files] if check else [],
        "assets_available": support.assets_available,
        "authorized": support.authorized,
        "scientifically_evaluated": support.scientifically_evaluated,
        "executable": support.executable,
        "ready": checked.ready,
        "reasons": checked.reasons,
    }


def audit():
    """Make four observations of one invented request through public operations."""
    import modelmt.experimental as mmt

    request = mmt.ModelRequest(
        task="structure_prediction",
        representation="protein_sequence",
        inputs=("example/A",),
        outputs=("coordinates", "pae"),
    )
    original = mmt.get_profile("modelmt/boltz-2-original@1")
    community = mmt.get_profile("modelmt/boltz-2-community@1")
    report = {
        "original": _observation(mmt.check_request(request, profile=original)),
        "community": _observation(mmt.check_request(request, profile=community)),
    }

    source = Path(__file__).with_name("assets")
    registry = mmt.open_asset_registry(source / "registry.json", manifest_sha256=PIN)
    assets = registry.get_assets("example/inert@1")
    with TemporaryDirectory() as folder:
        root = Path(folder)
        for item in assets.files:
            shutil.copyfile(source / item.filename, root / item.filename)
        selection = mmt.AssetSelection(
            registry=registry, asset_ref=assets.ref, root=root
        )
        before = mmt.check_request(request, profile=community, assets=selection)
        report["before"] = _observation(before)
        if report["before"]["assets_available"] is not True:
            raise ValueError("The initial example files could not be verified")

        # Replace the A in the first fixture. Leave its size and the pin intact.
        (root / "first.txt").write_bytes(b"Inert file C\n")
        after = mmt.check_request(request, profile=community, assets=selection)
        if before.resolution != after.resolution:
            raise ValueError("The selected implementation or assets changed")
        report["after"] = _observation(after)
    return {
        "request": {
            "task": request.task,
            "representation": request.representation,
            "route": request.route,
            "inputs": request.inputs,
            "outputs": request.outputs,
        },
        "checks": report,
    }


if __name__ == "__main__":
    # Provider inspection needs find_spec("boltz"). Allow discovery while
    # watching import events separately from the study's other engine probes.
    attempts = watch_offline(ALL_ENGINES - {"boltz"})

    def check_provider(event, args):
        importing = event == "import" and args[0].partition(".")[0] == "boltz"
        if importing or event in {"subprocess.Popen", "os.system", "os.posix_spawn"}:
            attempts.append("boltz" if importing else event)
            raise RuntimeError("Unexpected engine import or command during audit")

    sys.addaudithook(check_provider)
    if "boltz" in sys.modules:
        raise SystemExit("Start a fresh interpreter without Boltz loaded.")
    result = audit()
    if attempts or "boltz" in sys.modules:
        raise SystemExit(f"Offline audit failed, blocked attempts {attempts}")
    print(json.dumps(result, allow_nan=False, indent=2))
