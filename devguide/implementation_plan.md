# ModelMT implementation plan

[Guide](README.md) · 29 December 2026 · [Package baseline `9199fb0`](https://git.uibcdf.org/MolI/modelmt/commit/9199fb0b9d75867a9d0ec2d560f8a1161bbe8eaf) · [Research roadmap](roadmap.md)

The [saved sample regression](#check-a-saved-sample-reference) and the
[request audit](#audit-one-request) now run offline. The next question
for the Boltz module requires an [original export](#check-an-original-boltz-export).
The [installed reader](#verify-an-installed-reader) and [receiving component](#verify-use-by-another-component)
can be checked independently.

## Order of work

The priorities below are proposed. ModelMT owns the work unless a
receiving team is named. Cross-component work needs agreement with that
team. Each row can advance as its inputs become available.

| Priority | Deliverable | Current state | What it needs |
| --- | --- | --- | --- |
| Completed | [Saved sample regression](#check-a-saved-sample-reference) | [Synthetic check](evidence/README.md#saved-sample-references) | Existing MolSysMT fixture and reader |
| Completed | [Audit of a model request](#audit-one-request) | [Runnable example](requests.md#audit-one-request-across-four-checks) | Two Boltz profiles and the inert asset registry |
| Completed | [AlphaFold DB readback](alphafold.md#alphafold-db-receiving-case) | Original record and two public entry points | The reviewed Sabueso reader and all three pinned files |
| In parallel | [BioEmu2 receiving review](bioemu.md) | Source and format review only | Authorized existing export with separate evidence for sample identities and order |
| First | [Original Boltz-2 sample audit](#check-an-original-boltz-export) | Awaiting files | Authorized export and independent sample records |
| In parallel | [Installed offline operations](#verify-an-installed-reader) | Source integration tested | Clean installation with a compatible MolSysMT reader |
| In parallel | [First receiving component](#verify-use-by-another-component) | ModelMT example only | A receiving team and its own public operation |
| In parallel | [PeptideMT result reviews](peptide_binder_inventory.md#first-three-software-reviews) | [PepMLM source review](pepmlm.md) and [four ModelMT report examples](reports.md) | Independent original records before any claim of native support |
| Next | [Native family operations](#decide-which-family-operations-to-expose) | [Seven modules](technologies.md) share the existing offline operations | A specific native distinction and evidence from two families for any shared behavior |
| Next | [Assessment recovery](#recover-and-compare-assessments) | Recalculation tested | Retained assessments with mappings, references and denominators |
| Later | [BindingMT and Praxis](#3-demonstrate-one-real-cross-component-handoff) | Proposed | Agreed partner roles, joint evidence and a protocol reference |
| Later | [Execution contract](#test-the-execution-contract) | Request checks available | Explicit implementation, resolved settings and a recording substitute |
| Conditional | [Local Boltz execution](#qualify-one-implementation) | Unavailable | Tested contract, verified assets, rights, environment and site allocation |

The [wider scope review](#test-the-design-beyond-structures) can use saved
records now. Its decisions are independent of the first structural delivery.

## 0. Resolve ownership and establish the repository baseline

The [suite decision](https://git.uibcdf.org/MolI/MolSysSuite/src/commit/934d3b2ef2c6f9b91b2a41e992d417c671a1f390/devguide/rollouts/component_admissions_20261227.md#modelmt)
accepted single-chain archive reading and independent structural assessment
for development. [ModelMT #1](https://git.uibcdf.org/MolI/modelmt/issues/1)
tracks the local review. The [package foundation](development.md#package-adoption)
and [optional dependency review](optional_engine_review.md) describe the
installation evidence and its limits.

### What callers can use today

The common operations live in [`modelmt.experimental`](../modelmt/experimental/__init__.py).
Each row names the tested scope. None of the five catalogue profiles
can execute a model.

| Area | Available evidence | Remaining limit |
| --- | --- | --- |
| [Technology modules](technologies.md) · [#19](https://git.uibcdf.org/MolI/modelmt/issues/19) | Seven modules share one registry. Each offers `info` and `capabilities`. Four can verify and explain reviews. Boltz delegates to the archive reader. | Each module exposes only its reviewed operations. No native exports or inference. |
| [AlphaFold](alphafold.md) · [#20](https://git.uibcdf.org/MolI/modelmt/issues/20) | `alphafold.open_deposit` and `open_alphafold_deposit` preserve reported global pLDDT values by source and verify directed PAE. | Only the original AF-P52270-F1 v6 capture. |
| [Assistance](assistance.md) · [#18](https://git.uibcdf.org/MolI/modelmt/issues/18) | `list_technologies` and `assist` combine the guides and catalogue. `ReviewReport.explain_output` checks the selected occurrence. | Only documented operations and one explicitly selected profile per inspection. |
| [Review reports](reports.md) · [#16](https://git.uibcdf.org/MolI/modelmt/issues/16) | `list_report_guides`, `example_report` and `open_report` expose the same evidence as the terminal. | Only ModelMT review files. No provider profiles or native exports are implied. |
| [Providers](providers.md) · [#5](https://git.uibcdf.org/MolI/modelmt/issues/5) | `inspect_provider` checks the selected Boltz distribution without importing the engine. | The installed package cannot identify the producer of an archive. |
| [Catalogue](model_catalogue.md) · [#6](https://git.uibcdf.org/MolI/modelmt/issues/6) | `list_profiles`, `get_profile` and `get_capabilities` distinguish five profiles. Boltz has one archive profile and two local Python profiles. | A family name leaves the implementation or format unresolved. |
| [Assets](assets.md) · [#7](https://git.uibcdf.org/MolI/modelmt/issues/7) | `open_asset_registry` and `verify_assets` check a pinned file set using inert examples. | Actual model files, compatibility and rights remain unverified. |
| [Requests](requests.md) · [#8](https://git.uibcdf.org/MolI/modelmt/issues/8) | `check_request` separates the declaration, selection and current observation. | Input references remain opaque. Every profile returns `ready=False`. |
| [Prediction](offline.md#inspect-a-saved-single-chain-archive) | `open_prediction` delegates to MolSysMT. The [archive checks](evidence/test_profiles.py) cover missing and invalid rows, mappings, confidence and a single candidate projection per call. | The files are synthetic. The reader loads all valid samples on import. |
| [Assessment](offline.md#compare-explicitly-mapped-sites) · [#9](https://git.uibcdf.org/MolI/modelmt/issues/9) | `assess` compares explicitly mapped sites. A [standalone program](evidence/README.md#standalone-consumer) verifies two comparisons of one AlphaFold DB deposit. | The program recomputes both assessments and lives in ModelMT. |

### Audit one request

[ModelMT #11](https://git.uibcdf.org/MolI/modelmt/issues/11) added a
[runnable audit](requests.md#audit-one-request-across-four-checks) of
two local Boltz profiles and the pinned inert file set. The [consumer
test](evidence/test_consumer.py) checks the public observations together.

- Switching profiles preserves the request ID and changes the resolution ID.
- Changing the local bytes under the same pinned selection preserves both
  IDs. A fresh observation identifies the affected file and failed check.
- The [audit](public_api_design.md#what-can-an-audit-establish) distinguishes
  a failed file check, unknown rights and unavailable execution. It
  triggers no download, provider substitution or inference.

The caller selects fields from `CheckedRequest`, its resolution and
capabilities, then compares the observations. The existing operations
supply all four checks. Keep the presentation in the example until
another caller needs the same comparison.

### Decisions that need other owners

Resolve the [single-chain entry point](boundaries.md#open-decision-on-single-chain-prediction)
with [MolSysMT #755](https://git.uibcdf.org/MolI/molsysmt/issues/755)
and reconcile it with [ProteinMT's scope](https://git.uibcdf.org/MolI/MolSysSuite/issues/145).
Record the joint prediction boundary with [BindingMT #55](https://git.uibcdf.org/MolI/bindingmt/issues/55).
Keep MolSysMT's public reader and return value compatible. ModelMT owns
provider implementations, prediction evidence and method validation.
A consumer retains its domain decisions.

## 1. Deliver one verified offline path with a scientific comparison

### Check a saved sample reference

[ModelMT #10](https://git.uibcdf.org/MolI/modelmt/issues/10) added a
[receiver](public_api_design.md#technology-modules-and-diagnostics) to
the [archive controls](evidence/test_profiles.py). Reproduce the three
checks on the [four-slot fixture](evidence/model_cases.md#reading-the-structural-records)
from the repository root with the
[reviewed MolSysMT checkout](evidence/model_cases.md#reproduction).

```bash
export MODELMT_MOLSYSMT=../molsysmt
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 CUDA_VISIBLE_DEVICES=""
python -B -m pytest --receptor=llm \
  devguide/evidence/test_profiles.py::test_modelmt_receives_reordered_archive \
  devguide/evidence/test_profiles.py::test_saved_reference_rejects_another_import \
  devguide/evidence/test_profiles.py::test_modelmt_receives_empty_archive
```

The [saved reference check](evidence/README.md#saved-sample-references)
compares two manifest digests and counts reader calls. Retain these
outcomes across the three checks.

| Change | Expected outcome |
| --- | --- |
| Read slots `2, 1, 2` by candidate ID | Recover pTM `0.65, 0, 0.65`. Slot 1 lacks PAE. Slot 2 retains 3 Å and 7 Å in opposite directions. Count two candidates. |
| Compare the two valid samples | Both share a coordinate digest. Retain the distinct confidence file digests and the correct output indices. |
| Move the complete archive without changing its bytes | The sender's `(result_id, candidate_id)` still resolves. Repeated lookups use the same decoded import. |
| Reorder manifest rows | The old digest fails. Pin the changed synthetic manifest separately. The new import has a different result ID. Reject the old reference before reading its value. |
| Open the all-missing fixture | All four missing outcomes remain inspectable. No failed or missing row can supply coordinates. |

Count one reader call per successful import and zero predictor calls.
Keep the original and changed manifests distinguishable. Repeat the
[offline replay](offline.md#reproduce-the-controls) when the study changes.
This check can close independently of access to original Boltz files.

### Check an original Boltz export

[ModelMT #13](https://git.uibcdf.org/MolI/modelmt/issues/13) exercised
the [association checks on invented files](evidence/README.md#associations-before-archiving).
The example detects changes that predate the archive. An authorized
original and its independent sample records are still needed.

Compare one authorized export with its single-chain archive using an
independent record of the [native file associations](boltz.md#artifact-associations).
Retain the source revision, permitted file references, digests and the
evidence linking each sample to its coordinates, confidence and maps.
Leave unknown producer details and generation order unresolved.

Accept the comparison when a switched confidence file and a transposed
pair field are detected against the independent record, while a genuinely
absent field remains unavailable. Record any information lost in the
archive. A missing independent witness leaves the association unverified.
Use that comparison to decide [what belongs in Boltz](#decide-which-family-operations-to-expose).

### Verify an installed reader

The [editable reader check](optional_engine_review.md#editable-reader-check)
preserved the original import error for a broken package and verified
that optional capture left the imported result unchanged. Repeat these
controls for the installed combination.

Record the exact ModelMT wheel, dependency versions, reader revision and
test results from a clean environment outside the source checkout.
Exercise import, relocation, projection and assessment
with no predictor or network. Distinguish an absent reader, a broken
installation and a corrupt payload. Keep [installation claims](optional_engine_review.md#checks-and-limits)
limited to the combinations actually tested.

### Verify use by another component

Agree with a receiving team on a use case, such as the
[known-monomer question](https://git.uibcdf.org/MolI/praxis/issues/25).
The team runs its own public call, verifies an expected value and map,
and rejects a deliberately wrong association. Record both revisions,
the exact input and the receiving test in the owner's repository.
The [standalone consumer](evidence/README.md#standalone-consumer) supplies
a starting case. It cannot close this item on behalf of another team.

**Complete milestone 1** with the four deliveries above and the
applicable [reader, projection and assessment checks](validation.md#separate-the-claims).
Include failed, damaged and incompatible inputs. Preserve the
[assessment controls](evidence/README.md#two-blind-spots-in-the-distance-comparison)
for local agreement and relative placement. Report the supported scope
of the reader and the assessment separately.

## 2. Compare providers and alternative references

### Decide which family operations to expose

Use the [common API](public_api_design.md#which-api-should-a-caller-use)
for the scientific task and an exact profile for the route. Begin with
the [synthetic comparison](provider_comparison.md#worked-substitution-on-paper).
Repeat with original files before claiming support for a format.

| Proposed area | Deliverable and dependency | Decision check |
| --- | --- | --- |
| `modelmt.experimental.boltz` | Review native labels, ranking and file associations against the original export from milestone 1. | Expose a [sample inspection operation](public_api_design.md#when-would-boltz-need-its-own-operation) only for interpretation callers would duplicate. Keep generic archive lookup with the reader. |
| `modelmt.experimental.alphafold` | Reuse Sabueso for [AlphaFold DB](alphafold.md#alphafold-db-receiving-case). Assess a separately sourced [original export](alphafold.md#alphafold-3-receiving-design) for native sample handling. | Identify a top-ranked copy without double counting it. Preserve atom and token axes. A database receipt cannot establish export support. |
| Shared result access | Compare the two families' native values, units, axes, coverage and missing fields. | Reject incompatible observables and reveal changed effective inputs. Preserve both native definitions when a reduction happens to give equal numbers. |

A documented decision to reuse an existing operation closes the design
question. Where two entry points are justified, [test both](public_api_design.md#how-to-check-both-entry-points)
against one implementation. Keep the task result, diagnostics and effective
settings consistent. Review maintenance cost before adding a shared type.

### Recover and compare assessments

First specify how to retain the evidence for one [assessment](assessment.md).
Reopen two assessments in a fresh process and verify their source hashes,
mappings, exclusions and original denominators. Use the
[two-copy study](evidence/README.md#standalone-consumer)
as an independent check. Recover the same 30 of 248 positions with score
differences above five points after reordering. Switch a map or denominator
and require a refusal. Adding a reference must preserve earlier results.

Once real exports have verified correspondence and ancestry, repeat
the [collection exercise](collective_analysis.md)
under each declared weighting. Repeating a display occurrence must leave
the candidate count and independent support unchanged.

## 3. Demonstrate one real cross-component handoff

This extends the first single-chain consumer check to a joint result.
It needs agreement on [two partner occurrences](reference_cases.md#follow-two-copies-of-the-same-protein),
independent atom witnesses and a supported joint result.

- **BindingMT** retrieves both directed error blocks after molecular
  reordering. Its own test rejects switched partners and reports ambiguity
  when the witnesses cannot decide. BindingMT interprets the interface.
- **Praxis** identifies the selected implementation, archived result and
  exclusions from a stored protocol without rerunning inference. Change
  [one piece of evidence](moli_integration.md#change-one-assumption-at-a-time)
  and identify one affected result and one unaffected sibling.

Close the handoff with checks maintained by the receiving owners. Keep
ModelMT independent of their analysis modules.

## 4. Qualify a first local engine separately

### Test the execution contract

Use a [recording substitute](provider_comparison.md#worked-substitution-on-paper)
before enabling a runtime. Compare the common and specialist paths for
one exact profile. Record one logical run per invocation, the planned
batches and any retries. Unsupported options and a [changed asset](architecture_cases.md#changing-the-weights)
after checking must cause zero dispatches. Preserve failures and both
[partial and completed results](architecture_cases.md#reopening-a-partial-result).
Check cleanup on cancellation. Keep `run` and `predict_structure` proposed
until the selected route passes its own checks.

### Qualify one implementation

Start with the [Boltz scope](boltz.md#proposed-first-live-boundary).
Keep the original and Community distributions separate. The [CPU checks](evidence/boltz_python.md#isolated-cpu-checks)
establish installation and import evidence for Community. Apply the
[execution review](engine_integration.md#preflight-before-any-live-work)
to the exact implementation, assets, effective inputs, rights, offline
behavior and [site limits](development.md#what-can-we-develop-on-ixtlilton).
Leave execution unavailable while any prerequisite is unresolved.

A technical trial must record actual settings, resource use, attempts,
precision, variation and all outcomes. Reopen the result without the
engine and check the original mappings. Keep claims of predictive
performance for a separate [scientific benchmark](scientific_benchmarks.md).

## Test the design beyond structures

Use the [scope exercise](scope_review.md#the-next-review-exercise) before
standardizing [output references](records.md#referring-to-an-exact-result)
across tasks. These are design checks under [MolSysSuite #146](https://git.uibcdf.org/MolI/MolSysSuite/issues/146).

| Consumer | Evidence now | What would justify sharing |
| --- | --- | --- |
| PeptideMT | [Score attribution example](pepmlm.md#what-the-reviewer-retained) and [one identity with two structures](architecture_cases.md#a-proposed-identity-with-two-structures) | Preserve separate occurrences, scores and missing values. Recover one child and two samples. Reject an incorrect parent. Leave selection to PeptideMT. |
| ProteinMT | [Invented ESM-2 example](evidence/model_cases.md#reading-outputs-without-coordinates) | Check an original export for layer, token map and missing positions even when pooled values agree. |
| ViableMT | [Eight retained ADMET-AI profiles](evidence/model_cases.md#reading-outputs-without-coordinates) | Keep all eight results despite four native IDs. Recover occurrences and endpoints without inventing coordinates. ViableMT interprets the findings. |

Record the reusable operation, its users, validation owner and maintenance
cost. Bring any broader scope to the suite separately. For implementation
work, follow the [reporting protocol](reporting_protocol.md) and link
the owning issue, test, revision and remaining limits when updating
this plan.
