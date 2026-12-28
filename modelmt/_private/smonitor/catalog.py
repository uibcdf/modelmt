"""Diagnostics for the provisional offline operations."""

from pathlib import Path

PACKAGE_ROOT = Path(__file__).resolve().parents[2]
CATALOG = {
    "exceptions": {
        "EvidenceError": {
            "code": "MMT-EVIDENCE-001",
            "source": "modelmt",
            "category": "validation",
            "level": "ERROR",
        },
        "MissingReaderError": {
            "code": "MMT-READER-001",
            "source": "modelmt",
            "category": "dependency",
            "level": "ERROR",
        },
    }
}
CODES = {
    "MMT-EVIDENCE-001": {"user_message": "Invalid evidence or selection. {reason}"},
    "MMT-READER-001": {
        "user_message": "This operation requires the reviewed MolSysMT source with {operation}. See devguide/offline.md."
    },
}
SIGNALS = {}
REASONS = {
    "distribution": "Choose a Python distribution by name, either boltz or boltz-community.",
    "path": "Supply a local manifest path.",
    "digest": "Supply the independently retained SHA-256 of the manifest.",
    "boolean": "Flags must be booleans.",
    "reader": "The reader returned an incompatible schema, identity or output index.",
    "candidate": "Select one usable candidate ID from this prediction.",
    "metric": "Select ptm, plddt or pae.",
    "identity": "Provide nonempty model, reference, site and region identifiers.",
    "mapping": "Supply a nonempty one-to-one sequence of SiteMatch records.",
    "atoms": "Each mapped atom index must be a nonnegative integer in range.",
    "system": "Supply a native MolSys with exactly one structure.",
    "budget": "The number of distinct site pairs exceeds the requested budget.",
    "limit": "Supply a nonnegative integer pair budget.",
    "distances": "Expected a finite, symmetric distance matrix for the mapped sites.",
}
