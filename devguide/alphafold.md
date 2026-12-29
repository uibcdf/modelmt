# AlphaFold specialist module

[Guide](README.md) · [ModelMT #20](https://git.uibcdf.org/MolI/modelmt/issues/20) · Reviewed 29 December 2026

**Available now** — [`alphafold.open_deposit`](#alphafold-db-receiving-case)
verifies one historical AlphaFold DB record offline. It answers a question
the database label alone leaves open. Which original file supplied each
confidence value, and do the files agree? The [BioEmu2 review](bioemu.md)
uses the same questions for a collection with multiple sample identities.

## Three different sources

| Starting point | Route | Evidence and limits |
| --- | --- | --- |
| Previously captured database record | ModelMT verifies the three originals. Sabueso reads the ModelCIF and PAE. MolSysMT handles molecular forms in the separate assessment. | Only the reviewed capture below. No accession lookup. |
| Local model files or a supplied export | A future `modelmt.alphafold.open_prediction` could resolve a supported profile against original artifacts. | Record the profile and source claims, including unverified settings. Keep a separate import event. |
| New request with supplied identities | A future specialist executor requires its own dependency, asset, permission, resource and scientific checks. | No execution route follows from having a database reader. Never interpret a sequence as permission to submit it. |

Treat different implementations, generations and server exports as
separate profiles. Resolve the exact source before interpreting a file.
Preserve distinct records for an external prediction and a newly generated
sample even if both yield the same structure.

## Provider evidence and conditions

The [EMBL-EBI tutorial](https://www.ebi.ac.uk/training/online/courses/navigating-alphafold-database/)
teaches browsing and interpreting deposited predictions. The
[AlphaFold DB API](https://alphafold.ebi.ac.uk/api-docs) describes retrieval.
The local case starts after retrieval. It reproduces a read of saved
evidence, with no network request or regeneration of a structure.

| Source | What the public evidence establishes | Limit for ModelMT |
| --- | --- | --- |
| [Google DeepMind and EMBL-EBI, AlphaFold DB](https://alphafold.ebi.ac.uk/download) | The database lists CC BY 4.0 for standard data and CC BY-NC 4.0 for its Kinome collection. Preserve entry credit, revision and any transformations. | Keep authorization and attribution with each collection. The three original files remain outside the package. |
| [AlphaFold 2](https://github.com/google-deepmind/alphafold#license) | The reference implementation distinguishes Apache 2.0 code and CC BY 4.0 parameters. [ColabFold](https://doi.org/10.1038/s41592-022-01488-1) and [OpenFold](https://doi.org/10.1038/s41592-024-02272-z) are distinct software projects. | A pipeline label cannot establish which implementation, environment, parameter set or service produced a file. No local predictor has been qualified. |
| [AlphaFold Server policy, section 2](https://www.gstatic.com/alphafoldserver/app/app/routes/prohibited_use/AlphaFold-Server-Prohibited-Use-Policy.pdf) and [output terms](https://www.gstatic.com/alphafoldserver/app/app/routes/terms_output/AlphaFold-Server-Output-Terms-of-Use.pdf) | Both restrict use in connection with automated prediction of protein interactions with ligands or peptides. Service and output conditions apply separately. | No service integration or transfer of these outputs into such a workflow. Keep the terms associated with the source. |
| [AlphaFold 3 parameters and outputs](https://github.com/google-deepmind/alphafold3/blob/main/WEIGHTS_TERMS_OF_USE.md) | The local model parameters and their outputs have separate eligibility and non-commercial use conditions. | Review the actual source and applicable terms before claiming a supported route. Database readback cannot qualify a local installation. |

## AlphaFold DB receiving case

Use the [reviewed Sabueso source](optional_engine_review.md#alphafold-db-deposit)
and an authorized local directory containing the **three AF-P52270-F1 files**
in the [original receipt with SHA-256 digests](evidence/README.md#source-and-provenance).
The crystal reference in that table is needed only for the separate
assessment. `MODELMT_SAMPLE` below points to the directory. Callers may
pass a path directly.

```python
import os
from modelmt import alphafold

record = alphafold.open_deposit(os.environ["MODELMT_SAMPLE"])
print(record.explain())
summary = record.to_dict()
print(summary["result_id"], summary["global_plddt"])
assert summary["plddt_disagrees"]
assert summary["checkpoint"] is None
assert record.pae_axes == ("aligned_on", "predicted_position")
```

The common entry point is `modelmt.experimental.open_alphafold_deposit(root)`.
Both return an [AlphaFoldDeposit](../modelmt/experimental/alphafold_deposit.py).
The [catalogue](model_catalogue.md) keeps `external_reader` for this profile.
Inspecting it never imports Sabueso. Opening the deposit explicitly does.

| Reading | Observed in the capture | Interpretation |
| --- | --- | --- |
| Entry and bounds | [AF-P52270-F1](https://alphafold.ebi.ac.uk/entry/P52270), revision 6, chain A, P52270 positions 1–251 | The record names `AlphaFold Monomer v2.0 pipeline`. The precise runtime and checkpoint remain unknown. |
| Global pLDDT | Entry JSON `globalMetricValue` **97.31**, ModelCIF through Sabueso `mean_plddt` **97.32** | Both summarize predicted local confidence on the 0–100 scale. The source of the difference is unknown. The reader keeps both numbers without averaging or picking a winner. |
| Predicted aligned error (PAE) | 251 × 251 in Å. Aligning on A1 and evaluating A5 gives 11 Å. Reversing those roles gives 6 Å. | The row identifies the alignment position. The column identifies the evaluated position. An error estimate depends on direction. Neither measure establishes experimental accuracy. |

`record.get_pae()` returns a detached length quantity. Use
`pyunitwizard.get_value(record.get_pae(), to_unit="angstrom")` for numerical
comparison. The [integration check](evidence/test_profiles.py) compares
all 63,001 cells to the original JSON under a picometer preference and
checks both axes against the original positions. Model position,
fragment offset, reference position and internal group index remain
distinct concepts. The one-to-one correspondence here is specific to this
capture.

### Keep a reference in another component

Retain the `modelmt.alphafold-db@1` summary, the independently recorded
result ID and reader revision, and a separately authorized location for
the original files. Reopen the directory and compare the ID before
associating observations. The summary has no coordinates, matrix or local
paths. It cannot replace the original files or authenticate itself.

The ID prefixes the SHA-256 of the compact, sorted JSON map from each
original basename to its lowercase digest with the interpretation version.
The [receipt](evidence/README.md#source-and-provenance) gives
`modelmt.alphafold-db@1:sha256:f1ee95c1252609c1f2323b0ca59c2cd7366d22887ecaa4ce3b595a4a7a33bd87`.
Moving a directory keeps this ID. It identifies the interpreted originals.
It does not identify a run, a model checkpoint or a new import event.

| Failure | Action |
| --- | --- |
| `EvidenceError` with `deposit_file` or `deposit_pin` | Check filenames and original bytes against the independent receipt. Missing files, symbolic links and replacements are rejected. A fresh API response may differ even under the same accession. |
| `MissingReaderError` | Check that this interpreter can import the reviewed Sabueso reader. No installation or fallback is attempted. |
| `deposit_entry` or `deposit_reader` | Check the profile, identity, axes and source correspondence. A parser failure from Sabueso remains distinguishable from missing software. |

The [standalone consumer](offline.md#verify-a-deposit-from-a-separate-program)
independently reads this same deposit through Sabueso to check catalogue
selection, directed errors and two ModelMT assessments. The
[reference study](evidence/README.md) retains its original method.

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
