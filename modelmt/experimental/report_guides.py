"""Plain-language explanations of ModelMT review records."""

from collections import defaultdict
from dataclasses import dataclass, field

from smonitor import signal

from ..exceptions import EvidenceError


@dataclass(frozen=True, slots=True)
class ReportGuide:
    """Scope of a review. A technology label describes the subject of the report."""

    technology: str
    kind: str
    outputs: tuple[str, ...]
    interpretation: str
    example_sha256: str
    format: str = field(default="modelmt.review@1", init=False)
    native_reader: bool = field(default=False, init=False)
    executable: bool = field(default=False, init=False)


_GUIDES = (
    ReportGuide(
        "PepMLM",
        "model",
        ("score",),
        "Each score belongs to one proposal. Check which component reported it.",
        "fe8841d5c3afd852744a22091e151adc21b675f2b36937c9b4624b5d4f54f9c3",
    ),
    ReportGuide(
        "DiffPepBuilder",
        "method",
        ("structure",),
        "Several structures can describe one proposal. The report only identifies "
        "the structures and their mappings. It does not verify coordinates.",
        "f049bb1aa7eaa706f00023021b6353eef320a79100d2091cc0eb1c9f115fc76c",
    ),
    ReportGuide(
        "PepPrCLIP",
        "workflow",
        ("rank",),
        "A position only has meaning within the named collection and revision. "
        "It gives no probability of success.",
        "30399b02b4cf3ef31051c919d2682cdd16d55e83e8d1f9f1f652f4bf0063a860",
    ),
    ReportGuide(
        "BindCraft",
        "workflow",
        ("structure", "score"),
        "Each output has its own source. A shared proposal does not establish "
        "which structure a score describes.",
        "ed32e2957bb9a136e98c3cac7ce90eeea45a1bf42563269f67f2a146371e5561",
    ),
)


@signal(tags=["modelmt", "reports"])
def list_report_guides() -> tuple[ReportGuide, ...]:
    """List the four review guides without reading files or probing engines."""
    return _GUIDES


def _guide(name):
    for guide in _GUIDES:
        if isinstance(name, str) and name.casefold() == guide.technology.casefold():
            return guide
    raise EvidenceError(rule="report_technology")


def _describe(output):
    if output.status == "unavailable":
        detail = f"{output.kind} unavailable ({output.reason.replace('_', ' ')})"
    elif output.kind == "structure":
        detail = f"structure {output.value}, mapping {output.mapping or 'unknown'}"
    elif output.kind == "rank":
        detail = f"position {output.value} of {output.collection_size}"
    else:
        detail = f"score {output.value}"
        if output.value == 0:
            detail += " (zero was reported)"
    if output.collection:
        detail += f" in {output.collection}"
    source = output.producer or "unknown"
    return (
        f"  {output.output_id}  {detail}.\n"
        f"      Source {source}, definition {output.definition}."
    )


def _title(report):
    title = "Invented example" if report.example else "Saved review"
    return [
        f"{report.guide.technology} ({report.guide.kind})  |  {title}",
        f"Run {report.run_id or 'unknown'}, revision {report.revision or 'unknown'}.",
    ]


_LIMITS = (
    "ModelMT checked the report bytes and internal links. The sources remain unverified.",
    "These records alone cannot establish binding or biological activity.",
)


def _explain_output(report, output):
    # The reader requires one and only one occurrence for every subject.
    attempt = next(a for a in report.attempts if a.proposal_id == output.subject)
    lines = [
        *_title(report),
        f"Attempt {attempt.attempt_id} recorded proposal {attempt.proposal_id} ({attempt.identity}).",
        _describe(output),
        "",
        report.guide.interpretation,
    ]
    if any(a.identity == attempt.identity and a != attempt for a in report.attempts):
        lines.append(
            "This identity occurs again. The output belongs only to the proposal shown here."
        )
    if output.status == "unavailable":
        lines.append(
            "There is no value for this output. The proposal was recorded successfully."
        )
    elif output.kind == "score":
        lines.append(
            "Check the named definition for the scale. This report gives no uncertainty or calibration."
        )
    elif output.kind == "structure":
        lines.append("Only the reference was read. No coordinates were opened.")
        if output.mapping is None:
            lines.append("The report gives no mapping for this structure.")
    elif output.kind == "rank":
        lines.append(
            "Positions start at one. The collection may include items absent from this report."
        )
    if output.producer is None:
        lines.append("The report does not identify the source of this output.")
    return "\n".join((*lines, "", *_LIMITS))


def _explain(report):
    by_subject = defaultdict(list)
    for output in report.outputs.values():
        by_subject[output.subject].append(output)
    counts = report.summary
    lines = [
        *_title(report),
        f"Attempts {counts.attempts}, failed {counts.failed}. "
        f"Proposals {counts.proposals}, distinct identities {counts.identities}.",
        f"Outputs available {counts.available}, unavailable {counts.unavailable}.",
    ]
    if report.collection:
        lines.append(
            f"Collection {report.collection} contains {report.collection_size} entries."
        )
    lines.extend(("", "How to read this report", report.guide.interpretation))
    if counts.proposals > counts.identities:
        first = {}
        for a in report.attempts:
            if a.identity is None:
                continue
            if a.identity in first:
                lines.append(
                    f"{first[a.identity]} and {a.proposal_id} both describe {a.identity}. "
                    "Keep their outputs separate."
                )
                break
            first[a.identity] = a.proposal_id
    if any(o.kind == "score" for o in report.outputs.values()):
        lines.append(
            "The score definition sets its scale. A larger number need not mean a better outcome."
        )
    if counts.unavailable:
        lines.append("An unavailable output has no value. The proposal still exists.")
    if counts.failed:
        lines.append("A failed attempt produced no recorded proposal.")
    lines.extend(("", "What each attempt recorded"))
    for attempt in report.attempts:
        if attempt.status == "failed":
            lines.append(
                f"{attempt.attempt_id}  Failed ({attempt.reason.replace('_', ' ')})."
            )
            continue
        lines.append(
            f"{attempt.attempt_id}  Proposal {attempt.proposal_id} ({attempt.identity})"
        )
        lines.extend(_describe(o) for o in by_subject[attempt.proposal_id])
    return "\n".join((*lines, "", *_LIMITS))
