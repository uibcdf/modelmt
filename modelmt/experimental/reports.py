"""Read a bounded ModelMT review without importing a producer or opening its artifacts."""

import math
import re
from collections.abc import Mapping
from dataclasses import dataclass, field
from importlib.resources import files
from types import MappingProxyType

from argdigest import arg_digest
from smonitor import signal

from .._private.manifests import decode_manifest, read_manifest
from ..exceptions import EvidenceError
from .report_guides import ReportGuide, _explain, _explain_output, _guide


@dataclass(frozen=True, slots=True)
class ReportSummary:
    """Counts for this review only. A report may cover part of a collection."""

    attempts: int
    failed: int
    proposals: int
    identities: int
    available: int
    unavailable: int


@dataclass(frozen=True, slots=True)
class ReportAttempt:
    """One occurrence. Repeated identities keep different proposal IDs."""

    attempt_id: str
    status: str
    proposal_id: str | None = None
    identity: str | None = None
    reason: str | None = None


@dataclass(frozen=True, slots=True)
class ReportOutput:
    """A reported number, one-based position or opaque structure reference."""

    output_id: str
    subject: str
    kind: str
    definition: str
    producer: str | None
    status: str
    value: int | float | str | None
    reason: str | None = None
    mapping: str | None = None
    collection: str | None = None
    collection_size: int | None = None


def _token(value):
    return (
        isinstance(value, str)
        and re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_./-]{0,127}", value) is not None
    )


def _revision(value):
    return (
        isinstance(value, str)
        and value.count("@") == 1
        and all(_token(part) for part in value.split("@"))
    )


def _attempt(row):
    if isinstance(row, dict) and _token(row.get("attempt_id")):
        if (
            row.keys() == {"attempt_id", "status", "proposal_id", "identity"}
            and row["status"] == "available"
            and _token(row["proposal_id"])
            and _token(row["identity"])
        ) or (
            row.keys() == {"attempt_id", "status", "reason"}
            and row["status"] == "failed"
            and _token(row["reason"])
        ):
            return ReportAttempt(**row)
    raise EvidenceError(rule="report_attempt")


def _collection(row):
    if not (
        isinstance(row, dict)
        and row.keys() == {"ref", "size"}
        and _revision(row["ref"])
        and type(row["size"]) is int
        and row["size"] > 0
    ):
        raise EvidenceError(rule="report_collection")
    return row


def _output(row, guide, collection):
    fields = {
        "output_id",
        "subject",
        "kind",
        "definition",
        "producer",
        "status",
        "value",
    }
    if not (
        isinstance(row, dict)
        and fields <= row.keys()
        and _token(row["output_id"])
        and _token(row["subject"])
        and row["kind"] in guide.outputs
        and _revision(row["definition"])
        and (row["producer"] is None or _revision(row["producer"]))
        and row["status"] in ("available", "unavailable")
    ):
        raise EvidenceError(rule="report_output")
    kind, value = row["kind"], row["value"]
    available = row["status"] == "available"
    if not available:
        fields.add("reason")
        if value is not None or not _token(row.get("reason")):
            raise EvidenceError(rule="report_output")
    if kind == "rank":
        fields.add("collection")
        if row.get("collection") != collection["ref"] or (
            available and not (type(value) is int and 1 <= value <= collection["size"])
        ):
            raise EvidenceError(rule="report_collection")
    elif available and kind == "structure":
        fields.add("mapping")
        if not _token(value) or (
            row.get("mapping") is not None and not _token(row["mapping"])
        ):
            raise EvidenceError(rule="report_output")
    elif available and not (
        type(value) is int or (type(value) is float and math.isfinite(value))
    ):
        raise EvidenceError(rule="report_output")
    if row.keys() != fields:
        raise EvidenceError(rule="report_output")
    return ReportOutput(
        **row, collection_size=collection["size"] if collection else None
    )


@dataclass(frozen=True, slots=True, kw_only=True)
class ReviewReport:
    """A checked review, including the exact original bytes for a subsequent read."""

    manifest_sha256: str
    raw: bytes = field(repr=False)
    guide: ReportGuide = field(init=False)
    example: bool = field(init=False)
    revision: str | None = field(init=False)
    run_id: str | None = field(init=False)
    collection: str | None = field(init=False)
    collection_size: int | None = field(init=False)
    attempts: tuple[ReportAttempt, ...] = field(init=False)
    outputs: Mapping[str, ReportOutput] = field(init=False, hash=False)

    def __post_init__(self):
        doc = decode_manifest(
            self.raw,
            self.manifest_sha256,
            file_rule="report_file",
            pin_rule="report_pin",
            schema_rule="report_schema",
        )
        fields = {
            "schema",
            "technology",
            "example",
            "revision",
            "run_id",
            "attempts",
            "outputs",
        }
        if not isinstance(doc, dict) or not fields <= doc.keys():
            raise EvidenceError(rule="report_schema")
        guide = _guide(doc["technology"])
        collection = None
        if "rank" in guide.outputs:
            fields.add("collection")
            collection = _collection(doc.get("collection"))
        if not (
            doc.keys() == fields
            and doc["schema"] == guide.format
            and doc["technology"] == guide.technology
            and type(doc["example"]) is bool
            and all(
                doc[key] is None or _token(doc[key]) for key in ("revision", "run_id")
            )
            and isinstance(doc["attempts"], list)
            and doc["attempts"]
            and isinstance(doc["outputs"], list)
        ):
            raise EvidenceError(rule="report_schema")

        attempts = tuple(_attempt(row) for row in doc["attempts"])
        proposals = [a.proposal_id for a in attempts if a.proposal_id is not None]
        if len({a.attempt_id for a in attempts}) != len(attempts) or len(
            set(proposals)
        ) != len(proposals):
            raise EvidenceError(rule="report_attempt")
        outputs = {}
        for row in doc["outputs"]:
            output = _output(row, guide, collection)
            if output.output_id in outputs:
                raise EvidenceError(rule="report_links")
            outputs[output.output_id] = output
        if {o.subject for o in outputs.values()} != set(proposals):
            raise EvidenceError(rule="report_links")

        object.__setattr__(self, "guide", guide)
        object.__setattr__(
            self, "collection", collection["ref"] if collection else None
        )
        object.__setattr__(
            self, "collection_size", collection["size"] if collection else None
        )
        for key in ("revision", "run_id", "example"):
            object.__setattr__(self, key, doc[key])
        object.__setattr__(self, "attempts", attempts)
        object.__setattr__(self, "outputs", MappingProxyType(outputs))

    @property
    def result_id(self) -> str:
        """Identify this interpretation of the saved report, independently of its location."""
        return f"{self.guide.format}:sha256:{self.manifest_sha256}"

    @property
    def summary(self) -> ReportSummary:
        """Count proposals separately from identities, outputs and failures."""
        identities = [a.identity for a in self.attempts if a.status == "available"]
        missing = sum(o.status == "unavailable" for o in self.outputs.values())
        return ReportSummary(
            attempts=len(self.attempts),
            failed=len(self.attempts) - len(identities),
            proposals=len(identities),
            identities=len(set(identities)),
            available=len(self.outputs) - missing,
            unavailable=missing,
        )

    def get_output(self, *, result_id, output_id) -> ReportOutput:
        """Resolve both parts of a retained reference, including known missing values."""
        if (
            not isinstance(result_id, str)
            or result_id != self.result_id
            or not isinstance(output_id, str)
            or output_id not in self.outputs
        ):
            raise EvidenceError(rule="report_reference")
        return self.outputs[output_id]

    def explain(self) -> str:
        """Describe the reported evidence, missing observations and limits in plain English."""
        return _explain(self)

    @signal(tags=["modelmt", "reports"])
    def explain_output(self, *, result_id, output_id) -> str:
        """Check a two-part reference and explain only its own occurrence and limits."""
        output = self.get_output(result_id=result_id, output_id=output_id)
        return _explain_output(self, output)


def _check_report_guide(report, guide):
    """Require the same technology when opening or explaining an existing review."""
    if not isinstance(report, ReviewReport) or report.guide != guide:
        raise EvidenceError(rule="report_mismatch")


@signal(tags=["modelmt", "reports"])
@arg_digest()
def open_report(manifest, *, manifest_sha256, skip_digestion=False) -> ReviewReport:
    """Check an independently pinned local modelmt.review@1 report before interpreting it."""
    raw = read_manifest(manifest, file_rule="report_file")
    return ReviewReport(raw=raw, manifest_sha256=manifest_sha256)


@signal(tags=["modelmt", "reports"])
@arg_digest()
def example_report(technology, *, skip_digestion=False) -> ReviewReport:
    """Open one installed, invented example by technology name, ignoring case."""
    guide = _guide(technology)
    path = files(__package__).joinpath("_examples", guide.technology.lower() + ".json")
    report = open_report(path, manifest_sha256=guide.example_sha256)
    if report.guide != guide or not report.example:
        raise EvidenceError(rule="report_schema")
    return report
