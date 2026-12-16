"""Run the original-file study under a process-local import and socket check."""

import importlib.abc
import os
import sys
import tempfile
from collections import Counter
from pathlib import Path

BLOCKED = {"alphafold", "alphafold3", "boltz", "jax", "torch"}
SOCKET_EVENTS = {"socket.connect", "socket.getaddrinfo", "socket.sendto"}


REQUIRED = (
    "test_strict_thresholds_and_empty_denominator",
    "test_reject_changed_bytes_before_parsing",
    "test_preserve_provider_discrepancy_and_pae_direction",
    "test_same_prediction_two_reference_copies",
    "test_distance_score_cannot_identify_a_reflection",
    "test_identical_internal_distances_can_hide_wrong_relative_placement",
)


class RequiredChecks:
    """Require successful execution of every reviewed observation exactly once."""

    def __init__(self):
        self.passed = Counter()

    def pytest_runtest_logreport(self, report):
        if report.passed and not hasattr(report, "wasxfail"):
            name = report.nodeid.rsplit("/", 1)[-1]
            self.passed[name, report.when] += 1

    def incomplete(self):
        return [
            name
            for name in REQUIRED
            if any(
                self.passed[f"test_reference.py::{name}", phase] != 1
                for phase in ("setup", "call", "teardown")
            )
        ]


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

    checks = RequiredChecks()
    with tempfile.TemporaryDirectory(prefix="modelmt-study-") as tmp:
        status = pytest.main(
            [
                "--receptor=llm",
                "--tb=short",
                "-o",
                f"cache_dir={tmp}/cache",
                f"--basetemp={tmp}/work",
                str(Path(__file__).with_name("test_reference.py")),
            ],
            plugins=[checks],
        )
    print(f"Blocked attempts: {attempts}")
    incomplete = checks.incomplete()
    if incomplete:
        print(
            "Incomplete or repeated study checks:",
            ", ".join(incomplete),
            file=sys.stderr,
        )
    return status or int(bool(attempts or incomplete))


if __name__ == "__main__":
    raise SystemExit(main())
