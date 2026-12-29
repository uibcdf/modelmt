"""Read the three originals of the reviewed AlphaFold DB capture offline."""

import json
from copy import deepcopy
from dataclasses import dataclass, field
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from argdigest import arg_digest
from depdigest import dep_digest
from smonitor import signal

from .._private.manifests import read_manifest
from ..exceptions import EvidenceError, MissingReaderError
from ..technologies.alphafold import _DEPOSIT

_SCHEMA = "modelmt.alphafold-db@1"
_AXES = ("aligned_on", "predicted_position")
_ENTRY = "AF-P52270-F1-prediction-api.json"
_CIF = "AF-P52270-F1-model_v6.cif"
_PAE = "AF-P52270-F1-predicted_aligned_error_v6.json"
# Independent of the incoming directory and its checksum file.
_PINS = (
    (_ENTRY, "f4a42682a479b14597601351fa5cec6402ee8287c7edb86f30f1100deb193917"),
    (_CIF, "5f33a9bc769eed6f07d4e775431d714137fbc7f5a0d1bfcf1609c79683d66c41"),
    (_PAE, "ac8e81cf534efe8a4baa8377d4577779daabf01bcb50b3a77b3ab912876874e8"),
)


@dataclass(frozen=True, slots=True, eq=False)
class AlphaFoldDeposit:
    """A verified snapshot. File names and values travel without local paths."""

    entry_id: str
    revision: int
    accession: str
    sequence_start: int
    sequence_end: int
    pipeline: str
    entry_plddt: float
    modelcif_plddt: float
    reader_version: str | None
    _files: tuple[tuple[str, str], ...] = field(repr=False)
    _pae: object = field(repr=False)

    @property
    def result_id(self) -> str:
        """Identify these three originals under this interpretation, across copies."""
        receipt = json.dumps(dict(self._files), sort_keys=True, separators=(",", ":"))
        return f"{_SCHEMA}:sha256:{sha256(receipt.encode()).hexdigest()}"

    @property
    def plddt_disagrees(self) -> bool:
        """Compare the reported numbers exactly, without guessing a tolerance."""
        return self.entry_plddt != self.modelcif_plddt

    @property
    def pae_axes(self) -> tuple[str, str]:
        """Rows and columns both follow chain A in increasing reference order."""
        return _AXES

    def get_pae(self):
        """Copy the original directed PAE as a PyUnitWizard quantity."""
        return deepcopy(self._pae)

    def to_dict(self) -> dict:
        """Return a detached JSON summary. The full matrix stays with the object."""
        size = self.sequence_end - self.sequence_start + 1
        return {
            "schema": _SCHEMA,
            "result_id": self.result_id,
            "profile": _DEPOSIT.ref,
            "reader": _DEPOSIT.reader,
            "reader_version": self.reader_version,
            "entry_id": self.entry_id,
            "revision": self.revision,
            "accession": self.accession,
            "sequence_start": self.sequence_start,
            "sequence_end": self.sequence_end,
            "pipeline": self.pipeline,
            "checkpoint": None,
            "sha256": dict(self._files),
            "global_plddt": {
                "entry": self.entry_plddt,
                "modelcif": self.modelcif_plddt,
            },
            "plddt_disagrees": self.plddt_disagrees,
            "pae": {
                "axes": list(self.pae_axes),
                "chain": "A",
                "shape": [size, size],
                "unit": "angstrom",
            },
        }

    def explain(self) -> str:
        """Describe the two source claims and what the directed errors mean."""
        lines = [
            f"AlphaFold DB {self.entry_id} v{self.revision} covers {self.accession} "
            f"positions {self.sequence_start}–{self.sequence_end} on chain A.",
            f"The entry names {self.pipeline}. The checkpoint is unknown.",
            "Global pLDDT summarizes predicted local confidence on a 0–100 scale. "
            f"The entry reports {self.entry_plddt} and the ModelCIF reports {self.modelcif_plddt}.",
        ]
        if self.plddt_disagrees:
            lines.append(
                "The values differ. The files do not establish why. Both are retained."
            )
        lines.extend(
            (
                "Predicted aligned error (PAE) is in angstroms. Each row fixes the alignment "
                "position and each column identifies the position being evaluated. Reversing them can change the value.",
                "Neither measure establishes experimental accuracy.",
            )
        )
        return "\n".join(lines)


def _read_entry(raw):
    # Only the exact pinned bytes reach the JSON decoder.
    entries = [row for row in json.loads(raw) if row["entryId"] == "AF-P52270-F1"]
    if len(entries) != 1:
        raise EvidenceError(rule="deposit_entry")
    entry = entries[0]
    if (
        entry["toolUsed"] != _DEPOSIT.model
        or entry["latestVersion"] != 6
        or entry["uniprotAccession"] != "P52270"
        or (entry["sequenceStart"], entry["sequenceEnd"]) != (1, 251)
    ):
        raise EvidenceError(rule="deposit_entry")
    return entry


def _verify_response(fields, block, identity, entry, raw_pae):
    """Check the Sabueso response against the independent deposit receipt."""
    import numpy as np
    import pyunitwizard as puw

    pins = dict(_PINS)
    try:
        model = fields["model"]["value"]
        sources = fields["artifacts"]["value"]
        score = fields["global_confidence"]["value"]["mean_plddt"]
        if (
            any(model[key] != value for key, value in identity.items())
            or sources["coordinates"]["sha256"] != pins[_CIF]
            or sources["pae"]["sha256"] != pins[_PAE]
            or type(score) not in (float, int)
            or not 0 <= score <= 100
            or block["status"] != "acquired"
            or tuple(block["orientation"]) != _AXES
            or block["source"]["sha256"] != pins[_PAE]
            or not puw.is_quantity(block["value"])
        ):
            raise EvidenceError(rule="deposit_reader")
        expected = [
            ("A", i, i) for i in range(entry["sequenceStart"], entry["sequenceEnd"] + 1)
        ]
        for axis in _AXES:
            labels = [
                (row["chain_id"], row["position"], row["reference_position"])
                for row in block[axis]
            ]
            if labels != expected:
                raise EvidenceError(rule="deposit_reader")
        values = puw.get_value(block["value"], to_unit="angstrom")
        (original,) = json.loads(raw_pae)
        if values.shape != (len(expected), len(expected)) or not np.array_equal(
            values, original["predicted_aligned_error"]
        ):
            raise EvidenceError(rule="deposit_reader")
    except (AttributeError, KeyError, TypeError, IndexError) as exc:
        raise EvidenceError(rule="deposit_reader") from exc
    return score


@dep_digest("sabueso")
def _read_confidence(entry, originals):
    import sabueso

    reader = getattr(sabueso, "get_prediction_confidence", None)
    if not callable(reader):
        raise MissingReaderError(
            library="sabueso", operation="get_prediction_confidence"
        )
    identity = {
        "provider": "AlphaFold DB",
        "model_id": entry["entryId"],
        "accession": entry["uniprotAccession"],
        "version": entry["latestVersion"],
    }
    # Sabueso reads paths twice. Give it private copies of the checked bytes.
    pins = dict(_PINS)
    with TemporaryDirectory() as directory:
        artifacts = {}
        for role, name in (("coordinates", _CIF), ("pae", _PAE)):
            path = Path(directory) / name
            path.write_bytes(originals[name])
            artifacts[role] = {"path": path, "sha256": pins[name]}
        tile = reader({**identity, "artifacts": artifacts})
        pae = getattr(tile, "pae", None)
        if not callable(pae):
            raise EvidenceError(rule="deposit_reader")
        block = pae(artifacts["pae"]["path"], ("A", "A"))
        score = _verify_response(
            getattr(tile, "fields", None), block, identity, entry, originals[_PAE]
        )
        version = getattr(sabueso, "__version__", None)
        return score, block["value"], version if isinstance(version, str) else None


@signal(tags=["modelmt", "alphafold"])
@arg_digest()
def open_alphafold_deposit(root, *, skip_digestion=False) -> AlphaFoldDeposit:
    """Verify the local AF-P52270-F1 v6 capture and read it with optional Sabueso.

    Only the three files identified in devguide/alphafold.md are accepted.
    No remote lookup, download or predictor execution is performed.
    """
    if root is None:
        raise EvidenceError(rule="deposit_file")
    originals = {}
    for name, digest in _PINS:
        try:
            raw = read_manifest(Path(root) / name, file_rule="deposit_file")
            if sha256(raw).hexdigest() != digest:
                raise EvidenceError(rule="deposit_pin")
        except EvidenceError as exc:
            exc.add_note(f"Check the original file {name}.")
            raise
        originals[name] = raw
    entry = _read_entry(originals[_ENTRY])
    score, pae, version = _read_confidence(entry, originals)
    return AlphaFoldDeposit(
        entry_id=entry["entryId"],
        revision=entry["latestVersion"],
        accession=entry["uniprotAccession"],
        sequence_start=entry["sequenceStart"],
        sequence_end=entry["sequenceEnd"],
        pipeline=entry["toolUsed"],
        entry_plddt=entry["globalMetricValue"],
        modelcif_plddt=score,
        reader_version=version,
        _files=_PINS,
        _pae=pae,
    )
