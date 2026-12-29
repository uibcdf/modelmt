"""Example consumer of a candidate reference in a MolSysMT archive import."""

from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType


@dataclass(frozen=True, kw_only=True)
class SourceSample:
    """Independent expectations for one valid sample in the two-token study."""

    record_id: str
    input_sha256: str
    sequence_sha256: str
    rank: int
    mapping: Mapping[str, str | tuple]
    mmcif_sha256: str
    confidence_sha256: str
    plddt_sha256: str
    pae_sha256: str | None
    ptm: float
    plddt: tuple[float, ...]
    pae_angstrom: tuple[tuple[float, ...], ...] | None

    def __post_init__(self):
        object.__setattr__(self, "mapping", MappingProxyType(dict(self.mapping)))


def inspect_archived_sample(prediction, reference):
    """Resolve a sender's (result_id, candidate_id) in one verified import."""
    result_id, key = reference
    if prediction.result_id != result_id:
        raise ValueError("Unexpected result")
    candidate = prediction.candidates[key]
    rows = prediction.report["candidates"]
    (row,) = (item for item in rows if item["candidate_id"] == key)
    return {
        "reference": reference,
        "rank": candidate.source_rank,
        "output_index": candidate.output_index,
        "artifacts": row["artifacts"],
        "ptm": prediction.get_confidence(candidate_id=key, metric="ptm"),
        "pae": prediction.get_confidence(candidate_id=key, metric="pae"),
    }


def audit_archived_sample(prediction, reference, source: SourceSample | None):
    """Compare the import with a separate source record, if one is available."""
    sample = inspect_archived_sample(prediction, reference)
    if source is None:
        return {"reference": reference, "status": "unverified", "conflicts": ()}

    import numpy as np
    import pyunitwizard as puw

    conflicts = []
    for name in ("record_id", "input_sha256", "sequence_sha256"):
        if prediction.report[name] != getattr(source, name):
            conflicts.append(name)
    if sample["rank"] != source.rank:
        conflicts.append("rank")
    key = reference[1]
    if prediction.get_mapping(candidate_id=key) != source.mapping:
        conflicts.append("mapping")

    # Compare source bytes and decoded values independently. The native
    # H5MSM copy is created by the archive writer and has no source digest.
    for role in ("mmcif", "confidence", "plddt", "pae"):
        artifact = sample["artifacts"].get(role)
        digest = artifact["sha256"] if artifact is not None else None
        if digest != getattr(source, role + "_sha256"):
            conflicts.append(role + "_sha256")

    plddt = prediction.get_confidence(candidate_id=key, metric="plddt")
    for metric, field, expected, axes, scale in (
        ("ptm", sample["ptm"], source.ptm, (), "unit interval"),
        ("plddt", plddt, source.plddt, ("token",), "unit interval"),
        (
            "pae",
            sample["pae"],
            source.pae_angstrom,
            ("alignment_token", "evaluated_token"),
            "angstrom",
        ),
    ):
        value = field.value
        if metric == "pae" and value is not None:
            value = puw.get_value(value, to_unit="angstrom")
        status = "unavailable" if expected is None else "available"
        if (
            field.candidate_id != key
            or field.metric != metric
            or field.status != status
            or field.axes != axes
            or field.scale != scale
            or not np.array_equal(value, expected)
        ):
            conflicts.append(metric)
    return {
        "reference": reference,
        "status": "conflict" if conflicts else "consistent",
        "conflicts": tuple(conflicts),
    }
