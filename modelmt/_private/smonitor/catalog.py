"""Diagnostics for the provisional offline operations."""

from pathlib import Path

from ...technologies import _REGISTRY


def _choices(names):
    values = list(names)
    if len(values) < 2:
        return "".join(values)
    return ", ".join(values[:-1]) + " or " + values[-1]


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
        "ProfileLookupError": {
            "code": "MMT-PROFILE-001",
            "source": "modelmt",
            "category": "validation",
            "level": "ERROR",
        },
    }
}
CODES = {
    "MMT-PROFILE-001": {"user_message": "{reason}{choices}"},
    "MMT-EVIDENCE-001": {"user_message": "Invalid evidence or selection. {reason}"},
    "MMT-READER-001": {
        "user_message": "This operation requires the reviewed {library} source with {operation}. See devguide/optional_engine_review.md."
    },
}
SIGNALS = {}
REASONS = {
    "deposit_file": "Supply the directory containing the three original regular files for AF-P52270-F1 v6. See devguide/alphafold.md.",
    "deposit_pin": "A file differs from the reviewed AF-P52270-F1 v6 capture. Check the three SHA-256 digests in devguide/alphafold.md.",
    "deposit_entry": "The saved entry does not match the reviewed model, pipeline or sequence interval.",
    "deposit_reader": "Sabueso returned inconsistent deposit identity, evidence or directed PAE axes.",
    "technology": "Choose one name from list_technologies() or run python -m modelmt.experimental to list the choices.",
    "technology_profile": "Select a profile listed for this technology before inspecting the environment.",
    "no_inspection": "Only a review guide is available. There is no software profile to inspect.",
    "technology_report": "The selected technology has no ModelMT review guide. Check its catalogue profiles.",
    "report_mismatch": "The verified report names a different technology. Check the selection and original receipt.",
    "report_technology": f"Choose {_choices(g.technology for g in _REGISTRY.guides)} from list_report_guides().",
    "report_file": "Supply one regular local review file of at most 1 MiB.",
    "report_pin": "The report differs from the expected SHA-256. Check the original receipt.",
    "report_schema": "Supply an unambiguous modelmt.review@1 JSON report. Native exports are unsupported.",
    "report_attempt": "Each attempt needs a unique ID and either a distinct proposal ID with its identity or a failure reason.",
    "report_output": "Check the output kind, definition, source and value. An unavailable output needs a reason and a null value.",
    "report_links": "Give each output a unique ID. Each subject must name an available proposal and every proposal needs an output record.",
    "report_collection": "Check the collection revision, size and one-based position of each reported rank.",
    "report_reference": "Use the result ID and output ID together from the same saved review.",
    "request": "Supply a ModelRequest with a task, representation and ordered input and output references.",
    "request_outputs": "Specify each output name at most once.",
    "request_options": "Use named options with finite scalar values.",
    "request_evidence": "Supply evidence as named SHA-256 digests.",
    "request_assets": "Supply an AssetSelection from a pinned asset registry.",
    "request_limits": "Use a mapping of named limits to nonnegative integer counts.",
    "asset_pin": "The registry bytes do not match the supplied SHA-256.",
    "asset_manifest": "Supply an unambiguous modelmt.asset_registry@1 JSON document.",
    "asset_manifest_file": "Supply a regular local registry file of at most 1 MiB.",
    "asset_conflict": "Each asset revision and each filename within a revision must be unique.",
    "asset_file": "Check the file role, basename, byte count and SHA-256.",
    "asset_selection": "Supply a pinned registry, an exact asset reference and one local root together.",
    "asset_ref": "Choose an exact owner/name@revision from this asset registry.",
    "asset_profile": "The selected assets must belong to this exact local Python profile.",
    "asset_roles": "The file roles must match the selected profile's asset roles.",
    "profile_filter": "Use a nonempty text filter without surrounding whitespace.",
    "profile_distribution": "Filter by Python distribution name without a version constraint.",
    "profile_ref": "Supply an exact profile reference from list_profiles().",
    "unknown_profile": "Unknown profile reference. Consult list_profiles().",
    "unknown_revision": "That profile revision is absent from this catalogue.",
    "ambiguous_profile": "Several profiles match. Choose an exact reference.",
    "inexact_profile": "Use the complete profile reference and revision.",
    "changed_profile": "The supplied profile differs from its catalogue revision.",
    "profile_mismatch": "The selected profile does not meet the requested constraints.",
    "distribution": f"Choose a Python distribution by name, either {_choices(_REGISTRY.providers)}.",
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
