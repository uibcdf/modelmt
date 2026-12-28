# What survives reopening a model result?

[Guide](../README.md) · [Catalogue proposal](../model_catalogue.md) · Offline checks, 27 December 2026

**Indexing eight saved results by native profile ID alone would leave four.**
ViableMT retained four input occurrences in each of two executions.
Both executions used the same input IDs. Here a profile is ViableMT's
saved result for one input. A [ModelMT catalogue profile](../model_catalogue.md#what-to-keep-for-a-profile)
describes a supported operation. A consumer combining the files needs
a reference to the particular result before it looks up a native field.
Both sets of files passed ViableMT's own readback checks.

We compared four cases for [ModelMT #1](https://git.uibcdf.org/MolI/modelmt/issues/1).
The tests used existing public readers and small invented records.
No predictor ran. No ModelMT implementation or qualified model is implied.

| Case | Evidence used here | What a consumer could distinguish | Still unknown |
| --- | --- | --- | --- |
| Boltz-2 archive | Invented files, actual MolSysMT staging command and reader | Four requested slots, two usable outputs, one missing and one invalid | Original provider export, inference history and accuracy |
| AlphaFold DB | Deposited entry `AF-P52270-F1` v6, through Sabueso | Entry revision, reported pipeline, two global assertions and directed pair values | Producing checkpoint, precise runtime and other samples |
| ESM-2 representation question | Two invented layers with a token map | Two of three requested positions, a special token and equal means with different position values | Any actual ESM-2 output, checkpoint, format or implementation |
| ADMET-AI | Eight retained ViableMT profiles from two device settings | Four input occurrences per setting, three distinct submitted representations, 41 native values and eight findings per profile | Predictive performance, applicability and cause of numerical differences |

## Reading the structural records

**Boltz-2.** The [test](test_model_cases.py) used the same
[invented coordinates](synthetic.cif) twice. MolSysMT assigned distinct
source IDs to all four slots. Only valid slots supplied output indices.
An archive ID or a reserved row ID gives no evidence that a predictor ran.

| Requested slot | Status | Output index | pTM | PAE |
| --- | --- | --- | --- | --- |
| 0 | Missing coordinates | None | — | — |
| 1 | Valid | 0 | 0 | Unavailable |
| 2 | Valid | 1 | 0.65 | 3 Å in one direction, 7 Å in reverse |
| 3 | Invalid pTM of 1.5 | None | — | — |

After moving the archive, reading slots `2, 1, 2` through the report's
`output_index` gave pTM values `0.65, 0, 0.65`. The original group IDs
were 21 and 23 for positions 0 and 1. Replacing the first valid confidence
file with the second after sealing failed integrity verification. The
manifest pin was computed locally before relocation. It tests change
detection and establishes no independent origin for these invented files.

**AlphaFold DB.** The [reference control](test_reference.py) now also
checks the saved metadata's accession, positions 1–251 and reported
`AlphaFold Monomer v2.0 pipeline` alongside entry revision 6. The
[original files](README.md#source-and-provenance) retain global values
97.31 in the saved API response and 97.32 in ModelCIF. PAE aligned on
position 1 and evaluated at 5 is 11 Å. Reversing the roles gives 6 Å.
These are one-based reference positions. Preserve both axes and source
labels before comparing to a zero-based archive. The study concerns
different inputs from the Boltz example, so it supplies no method ranking.

## Reading outputs without coordinates

**Representation.** The [ESM-2 review question](../engine_inventory.md#cases-for-the-wider-proposal)
concerns layer identity and coverage. In the [invented record](representation.json),
layer L gives `[2, 0]` and `[4, 2]` at positions 0 and 1. Layer M reverses
those values. Both means are `[3, 1]`. Including the special token in L
gives `[5, 11/3]`. Neither mean recovers truncated position 2. A valid
comparison of position 0 therefore needs the layer and the token map,
even if the pooled vectors agree.

**ADMET-AI.** The [ViableMT receipt](https://git.uibcdf.org/MolI/viablemt/src/commit/2138441eac76d0208d05c05ae90b7e551b7af562/devguide/evidence/m6-admetai-batch-2026-12-03.json)
separates three single-input controls from four batch entries per device.
We read only the batch entries, in order `3, 1, 0, 2`, using
`viablemt.load_profile`. The stored reports name ADMET-AI 2.0.1 and
ten checkpoint digests. We checked the reports against the receipt.
We did not access the checkpoint files.

- Each device has two chunks of sizes three and one. Row zero occurs in
  both. All eight profiles cite the same ordered input manifest. The
  native ID is the candidate ID followed by `:admet-ai` on both devices.
  Eight distinct file digests and four distinct profile IDs survived.
- We checked the task identities of all 328 native values and compared
  all 64 findings against their native value, representation and ViableMT
  endpoint definition. Saving each profile again reproduced its original
  bytes. Substituting the second file for the first failed the receipt
  check even though the two inputs have the same submitted representation.
- Matching by input occurrence and task yielded 164 CPU/CUDA pairs.
  Exactly 103 pairs differed at stored precision. The largest absolute
  numeric difference was about `6.68e-6`. For the repeated representation
  within each device, zero of 41 values differed on CPU and five on CUDA.
  The fields have different scales. These counts expose the risk of
  matching rows by value. They provide no common error measure or device
  preference.

## Consequences for the proposed interface

1. **Identify the result before its fields.** Preserve the owner's
   namespace, schema and native IDs. Anchor an import to the exact source
   artifacts and interpretation. Digests verify bytes. Equal bytes can
   still describe different occurrences or originate in separate runs.
2. **Preserve the task's addressing rules.** A slot, an output index,
   a reference position, a layer and a batch row answer different
   questions. A consumer should request the task-specific view by a
   [stable reference](../records.md#referring-to-an-exact-result).
3. **Keep domain findings with their owner.** ViableMT interprets eight
   of the 41 fields. ModelMT could preserve the complete native output
   and its links without adopting the specialist's selection policy.

The next independent checks need an original Boltz-2 export, a verified
representation with its positional evidence and a receiving component
using its own API. The [scope exercise](../scope_review.md#the-next-review-exercise)
also requires a separate proposed-identity example and provider substitution.

## Reproduction

Start with the [reference study environment](README.md#reproduce-from-the-repository-root),
including `MODELMT_SAMPLE`, and the reviewed ViableMT installation. Use
trusted source checkouts. The second must retain the files identified
by the receipt under `build/m6-batch-receiving/{cpu,cuda}-final/output/`.
A fresh Git checkout alone lacks those eight profiles.

```bash
export MODELMT_MOLSYSMT=../molsysmt
export MODELMT_VIABLEMT=../viablemt
python devguide/evidence/replay_offline.py --with-model-cases
```

This run used Linux x86-64, Python 3.14.10, NumPy 2.5.5, pytest 9.2.0
and pytest-receptor `1.2.3+6.g4687c72`. The editable source revisions were
[MolSysMT 942c8483](https://git.uibcdf.org/MolI/molsysmt/src/commit/942c8483cfcd63ad5dc864c6caf76323359f27c1/devtools/scripts/archive_structure_prediction.py),
[ViableMT 2138441e](https://git.uibcdf.org/MolI/viablemt/src/commit/2138441eac76d0208d05c05ae90b7e551b7af562/devguide/M6_BATCH_RECEIVING.md),
[Sabueso c75be3c1](https://git.uibcdf.org/MolI/sabueso/src/commit/c75be3c192bcb3e2682813fc16fe95f311549909/README.md)
and [PyUnitWizard e26492d6](https://git.uibcdf.org/MolI/pyunitwizard/src/commit/e26492d6eace02d64307b99e214d533be41fffe6/README.md).
The [case tests](test_model_cases.py) pin the archive script and the
ViableMT receipt by SHA-256. The receipt pins the eight profiles. Temporary
outputs stay under pytest's working directory.

All nine checks passed, including the six reference checks. The extended
[launcher](replay_offline.py) also watches imports of `admet_ai`, `chemprop`,
`esm` and `transformers`. It recorded zero blocked imports or socket attempts.
This diagnostic covers the Python process. Missing inputs, a changed pin
or a reduced test selection prevent a successful extended replay.
