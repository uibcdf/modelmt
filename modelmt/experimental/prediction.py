"""Inspect a pinned, single-chain MolSysMT archive without a predictor."""

from collections.abc import Mapping
from copy import deepcopy
from dataclasses import dataclass, field
from pathlib import Path
from types import MappingProxyType

from argdigest import arg_digest
from depdigest import dep_digest
from smonitor import signal

from ..exceptions import EvidenceError, MissingReaderError
from ..technologies.boltz import _ARCHIVE


@dataclass(frozen=True, slots=True)
class Outcome:
    """One requested slot. A source ID can exist without a molecular candidate."""

    slot: int
    source_id: str
    status: str
    reasons: tuple[str, ...]
    candidate_id: str | None


@dataclass(frozen=True, slots=True)
class Candidate:
    """A valid structural output and its source indices."""

    candidate_id: str
    source_rank: int
    output_index: int
    mapping: Mapping


@dataclass(frozen=True, slots=True, eq=False)
class ConfidenceField:
    """A detached value, or an explicit record of absence for this sample."""

    candidate_id: str
    metric: str
    axes: tuple[str, ...]
    scale: str
    status: str
    value: object = field(repr=False)


_METRICS = {
    "ptm": ((), "unit interval"),
    "plddt": (("token",), "unit interval"),
    "pae": (("alignment_token", "evaluated_token"), "angstrom"),
}


def _freeze(value):
    if isinstance(value, dict):
        return MappingProxyType({k: _freeze(v) for k, v in value.items()})
    if isinstance(value, list):
        return tuple(map(_freeze, value))
    return value


@dataclass(frozen=True, slots=True, eq=False)
class Prediction:
    """An eager import. The report retains the archive's own source declarations."""

    manifest: Path
    manifest_sha256: str
    reader_version: str
    outcomes: tuple[Outcome, ...]
    candidates: Mapping[str, Candidate]
    report: Mapping = field(repr=False)
    _models: tuple = field(repr=False)
    _fields: tuple = field(repr=False)

    @property
    def result_id(self):
        """Scope a reference to the pinned manifest and this interpretation."""
        return f"modelmt.molsysmt-import@1:sha256:{self.manifest_sha256}"

    @property
    def prediction_id(self):
        return self.result_id

    def _candidate(self, key):
        if not isinstance(key, str) or key not in self.candidates:
            raise EvidenceError(rule="candidate")
        return self.candidates[key]

    def get_mapping(self, *, candidate_id):
        """Return immutable source labels and zero-based token and group maps."""
        return self._candidate(candidate_id).mapping

    def get_confidence(self, *, candidate_id, metric):
        """Select ptm, plddt or directed pae. A missing value has status unavailable."""
        candidate = self._candidate(candidate_id)
        if not isinstance(metric, str) or metric not in _METRICS:
            raise EvidenceError(rule="metric")
        axes, scale = _METRICS[metric]
        value = self._fields[candidate.output_index][metric]
        status = "unavailable" if value is None else "available"
        return ConfidenceField(
            candidate_id, metric, axes, scale, status, deepcopy(value)
        )

    @signal(tags=["modelmt", "projection"])
    @dep_digest("molsysmt")
    def to_molsys(self, *, candidate_id, return_report=False):
        """Copy one exact candidate. Every projection owns its coordinates."""
        if type(return_report) is not bool:
            raise EvidenceError(rule="boolean")
        candidate = self._candidate(candidate_id)
        import molsysmt as msm

        system = msm.copy(self._models[candidate.output_index])
        if not return_report:
            return system
        return {
            "molecular_system": system,
            "report": {
                "result_id": self.result_id,
                "structures": [
                    {
                        "candidate_id": candidate_id,
                        "output_index": candidate.output_index,
                        "structure_index": 0,
                        "mapping": candidate.mapping,
                    }
                ],
            },
        }


def _receive(saved, pin, reader_version):
    # The owner verifies the files. Check the join between its three returned
    # collections before exposing any identity, including on an empty result.
    report = _freeze(saved["report"])
    models, fields = tuple(saved["candidates"]), tuple(saved["confidence"])
    if (
        saved["manifest_sha256"] != pin
        or report["schema"] != _ARCHIVE.format
        or report["engine"] != _ARCHIVE.model
        or len(models) != len(fields)
        or len(report["candidates"]) != report["n_candidates"]
    ):
        raise EvidenceError(rule="reader")
    rows = sorted(report["candidates"], key=lambda row: row["requested_rank"])
    outcomes, candidates, seen, indices = [], {}, set(), set()
    for slot, row in enumerate(rows):
        key, status, index = row["candidate_id"], row["status"], row["output_index"]
        if key in seen or row["requested_rank"] != slot:
            raise EvidenceError(rule="reader")
        seen.add(key)
        if status == "valid":
            if (
                type(index) is not int
                or not 0 <= index < len(models)
                or index in indices
            ):
                raise EvidenceError(rule="reader")
            indices.add(index)
            mapping = MappingProxyType(
                {
                    name: row[name]
                    for name in (
                        "token_to_position",
                        "position_to_group_index",
                        "position_to_chain_index",
                        "label_seq_id",
                        "group_id",
                        "chain_id",
                        "auth_asym_id",
                    )
                }
            )
            candidates[key] = Candidate(key, row["source_rank"], index, mapping)
        elif index is not None or status not in ("missing", "failed", "invalid"):
            raise EvidenceError(rule="reader")
        outcomes.append(
            Outcome(
                slot, key, status, row["reasons"], key if status == "valid" else None
            )
        )
    if len(indices) != len(models):
        raise EvidenceError(rule="reader")
    return Prediction(
        Path(saved["manifest"]),
        pin,
        reader_version,
        tuple(outcomes),
        MappingProxyType(candidates),
        report,
        models,
        fields,
    )


@signal(tags=["modelmt", "archive"])
@arg_digest()
@dep_digest("molsysmt")
def open_prediction(
    manifest, *, manifest_sha256, return_recorda=False, skip_digestion=False
):
    """Open an externally pinned molsysmt.structure_prediction@1 archive.

    The public MolSysMT reader checks and eagerly loads the local bundle.
    Preserve failed slots even when none are usable. With return_recorda,
    the second value is the reader's actual operation record.
    """
    if manifest_sha256 is None:
        raise EvidenceError(rule="digest")
    import molsysmt as msm

    reader = getattr(getattr(msm, "build", None), "load_structure_prediction", None)
    if not callable(reader):
        raise MissingReaderError(operation="build.load_structure_prediction")
    saved = reader(
        manifest,
        manifest_sha256=manifest_sha256,
        return_report=True,
        return_recorda=return_recorda,
    )
    if return_recorda:
        saved, record = saved
    prediction = _receive(saved, manifest_sha256, msm.__version__)
    return (prediction, record) if return_recorda else prediction
