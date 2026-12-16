"""Run the original-file study under a process-local import and socket check."""

import importlib.abc
import os
import sys
import tempfile
from pathlib import Path

BLOCKED = {"alphafold", "alphafold3", "boltz", "jax", "torch"}
SOCKET_EVENTS = {"socket.connect", "socket.getaddrinfo", "socket.sendto"}


def main():
    if not os.environ.get("MODELMT_SAMPLE"):
        raise SystemExit(
            "Set MODELMT_SAMPLE to the directory with the three pinned source files."
        )
    if BLOCKED.intersection(sys.modules):
        raise SystemExit("Start a fresh interpreter without predictor runtimes.")
    attempts = []

    class CheckImports(importlib.abc.MetaPathFinder):
        def find_spec(self, fullname, path=None, target=None):
            if fullname.partition(".")[0] in BLOCKED:
                attempts.append(fullname)
                raise ModuleNotFoundError(fullname, name=fullname)

    def check_socket(event, args):
        if event in SOCKET_EVENTS:
            attempts.append(event)
            raise RuntimeError("Network attempt during offline study")

    sys.meta_path.insert(0, CheckImports())
    sys.addaudithook(check_socket)
    import pytest

    with tempfile.TemporaryDirectory(prefix="modelmt-study-") as tmp:
        status = pytest.main(
            [
                "--receptor=llm",
                "--tb=short",
                "-o",
                f"cache_dir={tmp}/cache",
                f"--basetemp={tmp}/work",
                str(Path(__file__).with_name("test_reference.py")),
            ]
        )
    print(f"Blocked attempts: {attempts}")
    return status or int(bool(attempts))


if __name__ == "__main__":
    raise SystemExit(main())
