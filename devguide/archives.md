# Portable prediction archives

[Guide](README.md) · Storage proposal, no new file format assigned

## What must be recoverable?

An archive should answer which candidates were sought, what actually
arrived, how each score maps to molecular content and what is missing.
It should survive relocation to a machine with no model runtime. Keep the
original native artifacts where permitted. Reuse existing molecular formats
and verified readers rather than requiring all evidence to fit in one file.

| Part | Minimum content |
| --- | --- |
| Manifest | Version, archive ID, source kind, original references, request when known, outcome ledger, model identities and artifact table. |
| Artifacts | Logical ID, role, owner, media or schema type, relative location or explicit external reference, byte length and SHA-256. |
| Molecular views | Source coordinates, optional H5MSM projection, maps, precision, units and any processing or losses. |
| Confidence | Original field identity, scope, axes, units, shape, encoding and data reference. Preserve native extensions and distinguish optional absence. |
| Provenance | Verified execution or import links, supplied declarations, input digests and lineage. Retain policy and rights limitations. |
| Assessments | Separately versioned records referring to pinned candidates, references and methods. New assessments should leave the prediction intact. |

## Integrity and replay

Store an independent digest of the exact manifest bytes in a trusted
receipt. A checksum stored beside the same data establishes internal
consistency. It cannot independently establish who produced the data.
A valid digest for the wrong file association can still yield a false
scientific result. Check model IDs, axes, ranks and molecular correspondence.

On local import reject duplicate JSON keys, unsafe paths, links escaping
the permitted root, unbounded expansions and unsupported executable
serialization. Validate shape and dtype before allocation. Do not follow
a remote locator implicitly. Report whether verification covered every
artifact or only the requested subset. A required external input that
cannot be resolved prevents a claim of full replay.

Write new results in a run-owned location. Validate files before marking
the manifest complete. On failure retain a clearly identified incomplete
attempt with safe diagnostics. Reopening a complete record must never
trigger generation, repair missing coordinates or reinterpret an old score
with a new default. A migration must identify the old digest, new version,
changed meaning and any loss.

## Compatibility trial

Use the existing [MolSysMT format and controls](molecular_interchange.md)
as an input contract. Start by verifying the original pin and delegating to
its public reader. Compare every retained slot and output, then relocate
the bundle. Swap a confidence file while preserving its shape, update the
internal hash and repeat. A prior external pin should detect changed bytes.
Without it, report exactly which checks can still establish the association.

A future shared schema needs a versioning and ownership decision before
consumers depend on it. Avoid defining a format around a single provider's
file suffixes or assuming all evidence can be redistributed.
