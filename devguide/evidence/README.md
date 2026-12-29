# One deposited prediction, two reference copies

[Guide](../README.md) · Observed on 15 December 2026 · Linux x86-64

How much does agreement depend on which experimental copy is used?
This repository reproduced the earlier [MolSysMT experiment](https://git.uibcdf.org/MolI/molsysmt/src/commit/121648d181db81272a26846f0fabf99bb18ee77d/devguide/scientific_models/structure.md#tctim-reference-sensitivity)
using existing public operations. The comparison code is specific to these
data. No ModelMT package, provider runtime or prediction was used.

## Reproduce from the repository root

For the original-file study use an environment with MolSysMT, Sabueso,
PyUnitWizard, NumPy, pytest and pytest-receptor. Set `MODELMT_SAMPLE`
to an authorized local copy of the Sabueso directory. At Ixtlilton this is
the existing shared input. Leave that directory unchanged.

```bash
export MODELMT_SAMPLE=/fast_data_2/MolI/sabueso/local_data/validation/prediction-confidence-164-20261211
export PYTHONDONTWRITEBYTECODE=1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export CUDA_VISIBLE_DEVICES=""
python devguide/evidence/replay_offline.py
```

The [replay command](replay_offline.py) requires the directory setting and
runs [six tests](test_reference.py) with pytest-receptor. It fails on
unexpected Python imports of `boltz`, `alphafold`, `alphafold3`, `torch` or
`jax` and checks Python audit events for socket connection, address lookup
and datagram send attempts. The expanded study passed all six tests with
zero blocked attempts. This process-local diagnostic does not enforce OS
isolation or inspect native network activity.

For ordinary development run `python -m pytest --receptor=llm devguide/evidence`.
Without `MODELMT_SAMPLE`, ordinary pytest skips the original-file tests.
With it set, missing files or failed digests fail the study. No automatic
download is provided. Ordinary pytest also runs [launcher regressions](test_replay_offline.py)
and the four checks of the [synthetic collection](../collective_analysis.md).
The default dedicated replay covers only the six reference checks.

**Extended replay, 27 December 2026.** The [four-case comparison](model_cases.md)
adds three tests around this AlphaFold DB case. Use
[`--with-model-cases`](model_cases.md#reproduction) to require all nine.
The database test now checks the source's pipeline label, accession and
sequence bounds alongside the entry version. Inputs, reference maps,
numerical methods and tolerances are unchanged.

**Experimental package, 27 December 2026.** To check the new reader and
assessment against this study, use [the module command](../offline.md#reproduce-the-controls)
with `--with-modelmt`. This initially added [three checks](test_profiles.py).
The [standalone consumer](#standalone-consumer) adds four more to the
same option. The original six checks remain independent of the ModelMT
implementation.

The [saved reference check](#saved-sample-references), [source comparison](#associations-before-archiving)
and [request audit](#request-audit) joined the `--with-modelmt` selection
on 28 December 2026.

**AlphaFold specialist, 29 December 2026.** The [new integration check](test_profiles.py)
reopens the same three files with [both entry points](../alphafold.md#alphafold-db-receiving-case).
It compares all cells with the original PAE, moves the files and replaces
one byte in each local copy in turn. This adds one required check to
`--with-modelmt`. The independent consumer, reference method, original
files and numerical tolerances are unchanged.

| Options | Required cases |
| --- | ---: |
| Default | 6 |
| `--with-model-cases` | 9 |
| `--with-modelmt` | 17 |
| Both | 20 |

**Separate architecture exercise, 27 December 2026.** Ordinary pytest also
checks the [invented histories](lifecycle.json) from the [worked examples](../architecture_cases.md).
Run these checks alone with
`python -m pytest --receptor=llm devguide/evidence/test_lifecycle.py`.
They cover two issuers and a moving alias, asset roles, partial and final
results, batch retries and the scope of a correction. They require no
original files. These are checks on the example records. They exercise
no installed catalogue, adapter or runtime.

**Separate proposal review, 28 December 2026.** [ModelMT #15](https://git.uibcdf.org/MolI/modelmt/issues/15)
adds an [invented delivery](proposals.json) and a [reader for this example](review_proposals.py).
The [checks](test_proposals.py) verify relocation and detect a changed
assignment between repeated identities. They run under ordinary pytest,
independently of the reference study and its replay counts. See the
[PepMLM review](../pepmlm.md#reproduce-the-example) for commands, expected
results and the distinction from a native export.

**Replay correction, 15 December 2026.** In [the initial revision](https://git.uibcdf.org/MolI/modelmt/commit/31cf9b5f03fb9ba594642ede30f07e951bdae9be)
an inherited `PYTEST_ADDOPTS="-k strict_thresholds"` produced a successful
one-test subset even with an invalid dataset path. The original four-test
receipt remains valid. Under [ModelMT #2](https://git.uibcdf.org/MolI/modelmt/issues/2)
the dedicated command additionally requires one successful setup, call and
teardown per reviewed case. A reduced run can no longer certify the study.
Keep the launcher's required cases in sync with changes to this study.

## Saved sample references

On 28 December 2026 [ModelMT #10](https://git.uibcdf.org/MolI/modelmt/issues/10)
added `test_saved_reference_rejects_another_import` to the
[archive controls](test_profiles.py). It uses the existing [invented
files and pinned staging command](model_cases.md#reading-the-structural-records).
The [example receiver](receive_sample.py) consumes the sender's result
ID and candidate ID. The original study inputs and methods are unchanged.

The same references selected slots `2, 1, 2` after relocation. The two
samples shared coordinate bytes and had distinct confidence file digests.
Both digests matched the expected source files. Reversing only the
manifest rows and pinning the new bytes retained the sample ID, files
and pTM. The receiver rejected the old result ID before requesting
confidence. The three imports called the reader once each. The local
pins test identity under change and establish no producer provenance.

## Associations before archiving

An archive can preserve the wrong association perfectly. On 28 December
2026 [ModelMT #13](https://git.uibcdf.org/MolI/modelmt/issues/13) tested
what an independent record can reveal about changes made **before** the
manifest exists. Run the [control](test_profiles.py) from the repository
root with [MolSysMT 950998d1](https://git.uibcdf.org/MolI/molsysmt/src/commit/950998d1e4703c7ba29ae48ba357726a6b30ad0e/devtools/scripts/archive_structure_prediction.py)
as the editable reader and source of the pinned staging command.

```bash
export MODELMT_MOLSYSMT=../molsysmt
python -B -m pytest --receptor=llm devguide/evidence/test_profiles.py::test_associations_before_archiving
```

For each valid sample in the [four-slot fixture](test_model_cases.py),
retain the input, sequence and source file digests before staging. Declare
the expected source rank, record ID, maps and numerical values directly
from the invented example. Both samples share the same coordinates.
Archive each delivery separately and pass its own correct manifest digest
to `open_prediction`. All three imports retained the same four outcomes
in order, `missing`, `valid`, `valid`, `invalid`.

| Delivery | Comparison with the retained record |
| --- | --- |
| Unchanged | Both samples agree. Slot 1 has pTM zero and no PAE. Slot 2 has pTM 0.65 and PAE of 3 Å and 7 Å in opposite directions. |
| Exchange the two confidence JSON files | The confidence SHA-256 and pTM disagree for **both** samples. |
| Transpose the PAE array for slot 2 | The PAE SHA-256 and ordered values disagree only for slot 2. Slot 1 still agrees. |

The [example receiver](receive_sample.py) checks each source role and
compares decoded values exactly on the declared axes and scales, with
PAE converted to Å. Separate checks vary just a rank, a map, a digest or
the expected PAE direction. With no independent record the comparison
returns `unverified`. A recorded absence of PAE is an explicit expectation.
Both an unexpected matrix and a missing expected matrix give `conflict`.

The example lives in the study. It uses a known two-token fixture and
does not establish producer identity, generation order or the associations
in an [original Boltz export](../implementation_plan.md#check-an-original-boltz-export).

## Request audit

On 28 December 2026 [ModelMT #11](https://git.uibcdf.org/MolI/modelmt/issues/11)
added `test_audit_request_in_fresh_process` to the [consumer controls](test_consumer.py).
The child receives [the program](audit_request.py), [offline diagnostics](offline_support.py)
and the [pinned registry](assets/registry.json) with its two text files.
It uses no molecular inputs. The [four observations](../requests.md#audit-one-request-across-four-checks)
have one request ID and three resolution IDs. The fourth observation
detects a different SHA-256 at unchanged size. The test checks the expected
bytes of both copies, preservation of the originals and temporary cleanup.

The child allows discovery of the `boltz` import name so the public
provider check can use `find_spec`. It checks for a loaded Boltz module
before and after the audit, watches Python import and command events and
uses the existing socket and other engine checks. These diagnostics apply
to the example process. The parent replay retains its original restrictions.

## Standalone consumer

**27 December 2026.** The [receiving test](test_consumer.py) runs a
[separate program](../offline.md#verify-a-deposit-from-a-separate-program)
in a fresh interpreter and temporary directory. Only the program and
[input receipts and offline diagnostics](offline_support.py) travel
together. The child installs its own import and socket checks. The
original study's file digests, numerical method and thresholds are unchanged.

The consumer uses the public catalogue, Sabueso, MolSysMT and
`modelmt.experimental.assess`. Under a picometre session policy it
requests lengths in Å. It checks all 63,001 PAE values against the
pinned JSON, including both labelled axes, and preserves the two global
assertions [below](#method-and-observations).

For each reference the consumer verifies the returned site IDs and atom
indices against the selected Cα atoms. It computes Euclidean distances
directly from the coordinates using NumPy, independently of the distance
operation in `assess`. It checks every eligible pair and its threshold
count, both distances within 10⁻⁹ Å, each site's denominator and score,
and both pair-weighted summaries. The two readers share MolSysMT's
coordinate conversion. The check cannot detect a common conversion error.

The artificial split at positions 127 and 128 is the same as in the
[displacement control](#two-blind-spots-in-the-distance-comparison).
Here both structures retain their original coordinates. Each pair gives
four threshold tests. The percentages below weight each pair once.

| 1TCD copy | Within pairs | Within hits | Within agreement | Between pairs | Between hits | Between agreement |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 5,076 | 20,217 | 99.57% | 1,536 | 6,122 | 99.64% |
| B | 5,016 | 19,442 | 96.90% | 1,532 | 6,062 | 98.92% |

The [reference calculation](test_reference.py), run without ModelMT in
ascending site order, reproduced these counts and the same 30 positions
whose local scores differ by over five points. The consumer deliberately
reverses the order for B. Negative controls reject a substituted file,
a transposed matrix, a wrong length unit, missing or switched maps and a
changed denominator even when the displayed score stays the same.

[ModelMT #9](https://git.uibcdf.org/MolI/modelmt/issues/9) records the
software revisions and validation scope. This consumer lives in ModelMT.
Receiving by another component and an original Boltz-2 export remain
open. The check supplies no evidence of predictive accuracy.

## Source and provenance

The [Sabueso receipt](https://git.uibcdf.org/MolI/sabueso/src/commit/8cc326d07cc713e67739223aa19ea3027d3b23b0/devguide/evidence/prediction_confidence_receiving_20261211.md)
identifies the source capture. Credit Google DeepMind and EMBL-EBI for
[AlphaFold DB entry P52270](https://alphafold.ebi.ac.uk/entry/P52270).
The crystal structure is [1TCD in the Protein Data Bank](https://www.rcsb.org/structure/1TCD)
as distributed in MolSysMT. The input files remain with their providers.

| Original file | SHA-256 |
| --- | --- |
| AF-P52270-F1-model_v6.cif | `5f33a9bc769eed6f07d4e775431d714137fbc7f5a0d1bfcf1609c79683d66c41` |
| AF-P52270-F1-predicted_aligned_error_v6.json | `ac8e81cf534efe8a4baa8377d4577779daabf01bcb50b3a77b3ab912876874e8` |
| AF-P52270-F1-prediction-api.json | `f4a42682a479b14597601351fa5cec6402ee8287c7edb86f30f1100deb193917` |
| 1tcd.pdb | `6a67597ad4d07d36fad72c7059a80b2297dc1218291b06261cae1f072e3c204d` |

Python 3.14.10, NumPy 2.5.5, pytest 9.2.0 and pytest-receptor
`1.2.3+6.g4687c72` were used. The editable imports resolved to the
following checkouts. Their generated version strings can refer to earlier
installation revisions.

| Import | Git revision at replay | Reported version |
| --- | --- | --- |
| molsysmt | `121648d181db81272a26846f0fabf99bb18ee77d` | `0.24.0+8.g50406ff99` |
| sabueso | `9ce4efe81e9a9e20c532dbc712c03678c7460b6d` | `0.17.0+10.g19d9ce72` |
| pyunitwizard | `e26492d6eace02d64307b99e214d533be41fffe6` | `0.29.5+5.g4b68ca4` |

The MolSysMT native extension file had SHA-256
`0a0d24ae5f1c15c47eae91b22a089ff2f2f5f25a66762825437786f6e3e4a78a`.
The study did not verify a clean wheel build or capture a Recorda
prediction event.

## Method and observations

The pinned model contains 251 positions. Ordered Cα labels run from 4 to
251 in 1TCD A and 3 to 251 in B. The test checks ordering and residue
names across the 248 shared positions. It uses this fixture's verified
numbering. An unrelated target requires its own correspondence.

For each site, consider all other selected Cα sites strictly within 15 Å
in the reference. Compute the absolute change in each pair distance.
At each of 0.5, 1, 2 and 4 Å count the fraction strictly below the threshold.
Average the four fractions and multiply by 100. Weight sites equally.
The common-pair comparison uses the intersection of the two reference
neighbourhoods. Pair counts below are unordered. A site with no eligible
neighbours stops this particular control.

| Pair choice | Pairs A | Pairs B | Mean A | Mean B | Sites differing by more than five points |
| --- | ---: | ---: | ---: | ---: | ---: |
| Per reference | 6,612 | 6,548 | 99.58 | 96.77 | 30 of 248 |
| Common pairs | 6,442 | 6,442 | 99.56 | 97.04 | 28 of 248 |

The numerical tests use a tolerance of 0.005 for rounded means.
Self-comparison yields 100 at all sites. Reversing the predicted axis
without changing the declared mapping gives 26.66 against A. The latter
is a negative control for correspondence. A high score alone cannot
certify an atom map.

**Source claims.** The ModelCIF gives 97.32 for global pLDDT and the
metadata capture gives 97.31. The mean of local scores at the shared
positions is 97.68. These assertions have distinct origins or scopes.
Using one-based reference positions, PAE aligned on 1 and evaluated at 5
is 11 Å. Reversing the roles yields 6 Å. A transpose would change the result.

**Limitations.** The Cα comparison follows the idea of a
[local distance test](https://github.com/google-deepmind/alphafold/blob/main/alphafold/model/lddt.py)
on a restricted scope. It excludes side chains, interfaces and chemistry
checks. The copies share a crystal. They do not establish predictive
performance, calibration, independence or a preferred reference. The
five-point contrast describes this example only.

## Two blind spots in the distance comparison

**Additional controls, 15 December 2026.** These constructed examples
exercise interpretation of the same pinned model. They do not simulate
a new prediction or an experimentally observed motion. Each transformation
uses an independent molecular copy. Both tests verify the original
coordinates remain exactly unchanged.

**Handedness.** Compare the model to a rotation by 180° about the z axis
and to a reflection across the yz plane. Both keep the full 248-site
distance matrix within 10⁻¹⁰ Å and give 100 at every selected site.
[MolSysMT's chirality operation](https://git.uibcdf.org/MolI/molsysmt/src/commit/121648d181db81272a26846f0fabf99bb18ee77d/molsysmt/structure/get_alpha_carbon_chirality.py)
on all 251 groups distinguishes the two cases. The original and rotation
have 234 L-like centres. Reflection gives 234 D-like centres, with all
17 glycine positions classified as achiral in every case. This is a
geometric diagnostic. A distance score cannot certify stereochemistry.

**Relative placement.** For this control only, use the deposited model
itself as reference. Split the shared positions into two artificial
124-site blocks, 4–127 and 128–251. Move the latter block rigidly by
1 nm along x. These are index partitions with no domain interpretation.
The altered geometry is deliberately inconsistent. Keep the reference
neighbours fixed.

| Scope | Unordered pairs | Weighting | Agreement on a 0–100 scale |
| --- | ---: | --- | ---: |
| Within blocks | 5,144 | Equal sites | 100.00 |
| Across blocks | 1,580 | Equal pairs | 24.21 |
| All reference neighbours | 6,724 | Equal sites | 84.17 |

Only 203 sites have a crossing neighbour. For 769 of the 1,580 crossing
pairs the discrepancy reaches or exceeds 4 Å. The crossing number uses
each pair once, avoiding a fictitious score for sites without a crossing
neighbour. The whole figure cannot be reconstructed as a pair-weighted
average of the first two rows. Report the denominator and aggregation
rule with every comparison.

**Design consequence.** A local score, a check of molecular plausibility
and a relation between parts of a model answer independent questions.
Retain each result and its scope. See [evidence by region and relationship](../structural_evidence.md).
