# AlphaFold specialist module

[Guide](README.md) · Proposed readback profiles

## Three different sources

| Starting point | Route | Evidence and limits |
| --- | --- | --- |
| Database accession or fragment | Sabueso resolves a deposited entry and its revision. MolSysMT handles its molecular forms. | An existing model may be identifiable while its original invocation is unknown. Preserve the source version and fragment. |
| Local model files or a supplied export | A future `modelmt.alphafold.open_prediction` could resolve a supported profile against original artifacts. | Record the profile and source claims, including unverified settings. Keep a separate import event. |
| New request with supplied identities | A future specialist executor requires its own dependency, asset, permission, resource and scientific checks. | No execution route follows from having a database reader. Never interpret a sequence as permission to submit it. |

Treat different implementations, generations and server exports as
separate profiles. Resolve the exact source before interpreting a file.
Preserve distinct records for an external prediction and a newly generated
sample even if both yield the same structure.

## AlphaFold DB receiving case

The [reference study](evidence/README.md) reads an identified ModelCIF,
its PAE and a saved metadata record through local files. Keep model
position, fragment offset, reference sequence position and group index
separate. A matching accession does not prove full sequence coverage.
Preserve global assertions from different files if they disagree.

The [standalone consumer](offline.md#verify-a-deposit-from-a-separate-program)
uses this exact deposit to check the catalogue selection, directed errors
and two ModelMT assessments. Sabueso remains the reader for this profile.

A generic coordinate reader may expose an overloaded B-factor field. Use
declared quality categories and source conventions to identify confidence.
The presence of values in the expected range cannot certify their meaning.

## AlphaFold 3 receiving design

The [upstream output guide](https://github.com/google-deepmind/alphafold3/blob/main/docs/output.md)
describes a top-ranked output alongside per-seed and per-sample directories.
Keep every source locator. Verify whether the top-level copy is an alias of
a sample before counting it. If only the top-level output is present,
preserve the known subset and leave the rest unknown.

- Preserve per-atom pLDDT on its native 0–100 scale. Bind it to the output
  atom order with checked identity. An arbitrary atom ID need not be the
  offset into the array.
- Preserve token chain assignments separately. For this profile PAE row
  `i` supplies the alignment token and column `j` the evaluated token.
  A ligand may require a different mapping from polymer positions.
- Preserve chain-specific scores, pair arrays, source field names and
  ranking formula identifiers. A native aggregate cannot reconstruct a
  missing full matrix. Keep missing and inapplicable values distinct.
- Presentation order can change while copy identity stays fixed. Reindex
  atom and token evidence independently. Fail on contradictory mappings.

Test a top-ranked duplicate, a reordered pair of chains, a missing
summary, repeated source labels, a truncated token matrix and an archive
with one unknown extension. Use the [Sabueso evidence](https://git.uibcdf.org/MolI/sabueso/issues/164)
to identify existing support before writing readers. The local TcTIM study
covers the database case only. No AF3 execution or import by ModelMT has
been verified.
