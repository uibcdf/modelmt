"""Recheck the CPU import study in an isolated interpreter without model assets."""

import argparse
import base64
import hashlib
import os
import sys
from importlib import import_module, metadata
from pathlib import Path


def check_provider():
    """Bind the module and command to the installed wheel's RECORD."""
    dist = metadata.distribution("boltz-community")
    assert dist.version == "2.16.2"
    assert metadata.packages_distributions()["boltz"] == ["boltz-community"]
    (entry,) = metadata.entry_points(group="console_scripts", name="boltz")
    assert entry.dist.name == "boltz-community" and entry.value == "boltz.main:cli"
    files = {item.locate().resolve(): item for item in dist.files}

    def verify(path):
        path = Path(path).resolve()
        assert path.is_relative_to(sys.prefix)
        record = files[path]
        assert record.hash.mode == "sha256"
        digest = hashlib.sha256(path.read_bytes()).digest()
        assert (
            base64.urlsafe_b64encode(digest).decode().rstrip("=") == record.hash.value
        )

    verify(Path(sys.prefix) / "bin" / "boltz")
    verify(dist.locate_file("boltz2_opt_autoload.pth"))
    for name in (
        "boltz",
        "boltz.main",
        "boltz.model.models.boltz1",
        "boltz.model.models.boltz2",
    ):
        verify(import_module(name).__file__)

    import boltz.main
    import torch

    assert boltz.__version__ == dist.version and entry.load() is boltz.main.cli
    assert torch.version.cuda is None and not torch.cuda.is_available()
    assert torch.get_num_threads() == 1
    assert torch.tensor([1, 2, 3], device="cpu").square().sum().item() == 14
    print("Boltz Community", dist.version, "Torch", torch.__version__)


def check_caller():
    import modelmt.experimental as mmt

    assert Path(mmt.__file__).resolve().is_relative_to(sys.prefix)
    assert callable(mmt.open_prediction) and callable(mmt.assess)
    assert mmt.SiteMatch("test", 0, 1, "left").model_atom == 0
    print("ModelMT", metadata.version("modelmt"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("order", choices=("caller-first", "provider-first"))
    order = parser.parse_args().order
    if not __debug__ or not sys.flags.isolated:
        parser.error(
            "Use python -I without optimization in a dedicated CPU environment."
        )
    assert not any(name.startswith("BOLTZ2_OPT") for name in os.environ)
    startup = sorted(
        name for name in sys.modules if name.startswith(("boltz", "torch"))
    )
    print("At startup", startup)
    assert startup == ["boltz2_opt", "boltz2_opt._autoload"]
    attempts = []

    def observe(event, args):
        if event in {"socket.connect", "socket.getaddrinfo", "socket.sendto"}:
            attempts.append(event)

    sys.addaudithook(observe)
    if order == "caller-first":
        check_caller()
        assert not {"torch", "boltz", "molsysmt"}.intersection(sys.modules)
        check_provider()
    else:
        check_provider()
        check_caller()
    print("Observed socket events", attempts)
    assert not attempts


if __name__ == "__main__":
    main()
