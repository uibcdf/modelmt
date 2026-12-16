# Molecular interchange with MolSysMT

[Guide](README.md) · Proposed integration and existing compatibility surface

## The boundary

A prediction is useful even if all its slots failed. A MolSys is useful
without any prediction history. Let ModelMT request molecular conversion,
storage, selection and measurement through the public MolSysMT API. Keep
MolSysMT importable without ModelMT or a predictor. A future form adapter
requires agreement about loss reporting, dependencies and identification
of its input. Raw JSON or a directory alone is ambiguous.

For a single verified candidate expose a native MolSys. Several candidates
can share its structure axis only when ordered stable inventory, molecular
membership and chemical states are compatible. Check whether a documented
permutation resolves an ordering difference. If aggregation fails, keep all
individual candidates accessible and identify the incompatibility.

## Maps to carry

| Correspondence | Essential check |
| --- | --- |
| Supplied occurrence to provider chain or subunit | Preserve each copy independently of identical sequences and reused chain names. |
| Sequence position to group | Keep missing positions explicit, author numbering, insertion codes and label identifiers separate. |
| Provider atom to molecular atom | Verify occurrence, group, atom identity and original atom ID. Retain forward and reverse maps where defined. |
| Provider token to atom or group | Permit partial and many-to-many mappings. Reject a one-to-one projection when the correspondence lacks that property. |
| Candidate occurrence to structure and chemical state | Preserve order, repeats and the selected state. A structure index is local to its projection. |
| Pairwise matrix to two molecular axes | Project each axis separately and preserve direction. Require evidence for any reduction. |

Use strings for molecular IDs and integers for positions. A MolSysMT chain
is user-defined. Its label alone does not identify a partner occurrence or
a covalent component. Preserve supplied identification independently of
any chain renaming.

Native coordinates use nm and layout `(n_structures, n_atoms, 3)`. Handle
units through PyUnitWizard. Keep source coordinate precision and unit
metadata. An import should expose gaps and ambiguous chemistry without
performing silent repair, inferring scientific support or reassigning state.

## What survives a molecular operation?

- **Selection and permutation.** Follow the actual output indices. Validate
  both axes of a pair matrix and preserve uncovered positions.
- **Extraction.** A retained site can still have a source score. A
  whole-model score stays attached to the source scope. No fragment pTM
  follows from cropping the parent.
- **Coordinate editing.** Mark source assessments as historical for changed
  geometry. Preserve the ability to inspect the parent's assertions.
  An invariant metric may be reused only under its documented invariances.
- **Merge.** Preserve the origin of each occurrence and missing cross-model
  blocks. No pairwise prediction exists between independently merged models.
- **Round trip.** Reopen H5MSM in a different order, including duplicates.
  Require equal source identities and mapped coordinates within declared
  precision. Report anything the chosen storage route cannot preserve.

## Current entry point

[MolSysMT's archived reader](https://git.uibcdf.org/MolI/molsysmt/src/commit/121648d181db81272a26846f0fabf99bb18ee77d/molsysmt/build/load_structure_prediction.py)
accepts the local `molsysmt.structure_prediction@1` manifest. Valid rows
address both candidate and confidence lists through `output_index` in the
report. Failed slots can remain in that report. The native demonstration in
[the existing tests](https://git.uibcdf.org/MolI/molsysmt/src/commit/121648d181db81272a26846f0fabf99bb18ee77d/tests/build/test_load_structure_prediction.py)
uses named scalar columns explicitly. It does not imply universal pTM or
PAE getters, or automatic storage in H5MSM.

Start by consuming that public reader for its supported manifest. Avoid
a second parser. Move responsibility only after parity on old archives,
negative controls, downstream receiving and a documented owner decision.
