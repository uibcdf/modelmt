"""Study input receipts and process-local diagnostics shared by offline checks."""

import importlib.abc
import sys
from hashlib import sha256

BLOCKED = {"alphafold", "alphafold3", "boltz", "jax", "torch"}
ALL_ENGINES = BLOCKED | {"admet_ai", "chemprop", "esm", "transformers"}
SOCKET_EVENTS = {"socket.connect", "socket.getaddrinfo", "socket.sendto"}


PINS = {
    "AF-P52270-F1-model_v6.cif": "5f33a9bc769eed6f07d4e775431d714137fbc7f5a0d1bfcf1609c79683d66c41",
    "AF-P52270-F1-predicted_aligned_error_v6.json": "ac8e81cf534efe8a4baa8377d4577779daabf01bcb50b3a77b3ab912876874e8",
    "AF-P52270-F1-prediction-api.json": "f4a42682a479b14597601351fa5cec6402ee8287c7edb86f30f1100deb193917",
    "1tcd.pdb": "6a67597ad4d07d36fad72c7059a80b2297dc1218291b06261cae1f072e3c204d",
}


def pin(path):
    digest = sha256(path.read_bytes()).hexdigest()
    if digest != PINS[path.name]:
        raise ValueError(f"Input mismatch for {path.name}")
    return {"path": path, "sha256": digest}


def watch_offline(blocked=BLOCKED):
    """Install the study diagnostics before importing any reader in this process."""
    if blocked.intersection(sys.modules):
        raise SystemExit("Start a fresh interpreter without predictor runtimes.")
    attempts = []

    class CheckImports(importlib.abc.MetaPathFinder):
        def find_spec(self, fullname, path=None, target=None):
            if fullname.partition(".")[0] in blocked:
                attempts.append(fullname)
                raise ModuleNotFoundError(fullname, name=fullname)

    def check_socket(event, args):
        if event in SOCKET_EVENTS:
            attempts.append(event)
            raise RuntimeError("Network attempt during offline study")

    sys.meta_path.insert(0, CheckImports())
    sys.addaudithook(check_socket)
    return attempts
