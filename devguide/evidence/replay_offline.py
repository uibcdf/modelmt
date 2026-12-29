"""Replay the reference study and optional model cases with import and socket checks."""

import argparse
import os
import sys
import tempfile
from collections import Counter
from pathlib import Path

if __package__:
    from .offline_support import ALL_ENGINES, BLOCKED, watch_offline
else:
    from offline_support import ALL_ENGINES, BLOCKED, watch_offline


REQUIRED = (
    "test_strict_thresholds_and_empty_denominator",
    "test_reject_changed_bytes_before_parsing",
    "test_preserve_provider_discrepancy_and_pae_direction",
    "test_same_prediction_two_reference_copies",
    "test_distance_score_cannot_identify_a_reflection",
    "test_identical_internal_distances_can_hide_wrong_relative_placement",
)

MODEL_CASES = (
    "test_boltz_archive_associations",
    "test_esm2_question_with_invented_layers",
    "test_admet_saved_batches",
)

PROFILES = (
    "test_modelmt_receives_deposit",
    "test_modelmt_receives_reordered_archive",
    "test_saved_reference_rejects_another_import",
    "test_associations_before_archiving",
    "test_modelmt_receives_empty_archive",
    "test_modelmt_two_references_and_relative_placement",
)

CONSUMER = (
    "test_audit_request_in_fresh_process",
    "test_receive_deposit_in_fresh_process",
    "test_refuse_replacement_before_reading",
    "test_refuse_reversed_pae",
    "test_refuse_incorrect_assessment_associations",
)


class RequiredChecks:
    """Require successful execution of every reviewed observation exactly once."""

    def __init__(self, suites):
        self.required = [
            f"{file}::{name}" for file, names in suites.items() for name in names
        ]
        self.passed = Counter()

    def pytest_runtest_logreport(self, report):
        if report.passed and not hasattr(report, "wasxfail"):
            name = report.nodeid.rsplit("/", 1)[-1]
            self.passed[name, report.when] += 1

    def incomplete(self):
        return [
            name
            for name in self.required
            if any(
                self.passed[name, phase] != 1 for phase in ("setup", "call", "teardown")
            )
        ]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--with-model-cases",
        action="store_true",
        help="Also check the Boltz-2, representation and ViableMT records.",
    )
    parser.add_argument(
        "--with-modelmt",
        action="store_true",
        help="Also require the ModelMT reader, assessments and standalone examples.",
    )
    args = parser.parse_args()
    suites = {"test_reference.py": REQUIRED}
    blocked = BLOCKED
    if not os.environ.get("MODELMT_SAMPLE"):
        raise SystemExit(
            "Set MODELMT_SAMPLE to the directory with the three pinned source files."
        )
    if args.with_model_cases:
        for variable in ("MODELMT_MOLSYSMT", "MODELMT_VIABLEMT"):
            if not os.environ.get(variable):
                raise SystemExit(f"Set {variable} to the reviewed source checkout.")
        suites["test_model_cases.py"] = MODEL_CASES
        blocked = ALL_ENGINES
    if args.with_modelmt:
        if not os.environ.get("MODELMT_MOLSYSMT"):
            raise SystemExit("Set MODELMT_MOLSYSMT to the reviewed source checkout.")
        suites["test_profiles.py"] = PROFILES
        suites["test_consumer.py"] = CONSUMER
    attempts = watch_offline(blocked)
    import pytest

    checks = RequiredChecks(suites)
    with tempfile.TemporaryDirectory(prefix="modelmt-study-") as tmp:
        status = pytest.main(
            [
                "--receptor=llm",
                "--tb=short",
                "-o",
                f"cache_dir={tmp}/cache",
                f"--basetemp={tmp}/work",
                *(str(Path(__file__).with_name(file)) for file in suites),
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
