# Candidate operations

[Guide](README.md) · Design inventory, no callable ModelMT functions yet

The user should be able to ask a question without choosing an archive
layout or installing an unrelated engine. The following catalogue groups
operations by independently useful outcomes. It is deliberately broader
than the first delivery.

| Question | Proposed operation | Return and decisive guard |
| --- | --- | --- |
| Can this installation read the files or perform inference? | `get_capabilities` | Per-profile support and reasons. Distinguish known technology, available reader, runtime, assets and tested task. |
| Can my molecular input be represented faithfully? | `check_request` | Resolved identity, unsupported fields, effective defaults, required evidence and resource unknowns. No submission or download. |
| Which structures does a specified method propose? | `predict_structure` | One prediction record containing all outcomes. Fail before dispatch on an unsupported task. |
| What did a previous run produce? | `open_prediction` | Verified result and source declarations, including failures. No inference. |
| Can these original files be retained together? | `archive_prediction` | Relocatable verified record, original byte identities and losses. Never alter the source. |
| What became of each sample? | `prediction.outcomes` | Slot and attempt history, retained artifacts, failed, missing and unattempted outcomes. Preserve original row IDs. |
| Which models exist? | `prediction.candidates` | Identified models, eligibility, native locators, ranking context, reasons and links back to outcomes. |
| Which atoms and groups correspond? | `prediction.get_mapping` | Maps with original labels, source and output axes, coverage and ambiguity. Delegate molecular correspondence to MolSysMT. |
| What confidence did the source report? | `prediction.get_confidence` | Typed field or selected block and exact axes. Missing fields require an explicit status. |
| How can I manipulate one model? | `prediction.to_molsys` | Native MolSys with optional projection report. Verify compatibility before stacking. |
| What evidence supports this region? | `assess` | Independent assessment with method, scope, observations, uncertainty and exclusions. |
| Do two references or methods agree? | `compare` | Comparable endpoints on aligned scopes, disagreement and reasons for incomparability. |
| Which candidates meet a declared ranking objective? | `rank` | Reproducible alternatives, ties, excluded entries and sensitivity to coverage. Preserve native ranking. |
| Is a score informative for this cohort? | Future calibration and benchmark operations | Held-out evaluation, dependence groups and uncertainty. Require a separate scientific protocol. |

## From individual models to scientific comparisons

Develop these questions around independently inspectable results. Add new
public names only after testing what can be expressed with existing operations.

- **Region and relationship assessments.** Separate internal consistency
  from relative placement and determine which mapped observations support
  each. Preserve the underlying evidence for each region pair.
- **Sensitivity analysis.** Hold the model fixed while varying one
  reference, map, mask, weighting or condition. Return the changes and
  invariant conclusions, including inconclusive cases.
- **Evidence dependence.** Expose reuse of templates, reference data,
  provider families and selection evidence where known. A repeated view
  must contribute no additional independent observation.
- **Collection comparison.** Resolve a cohort by durable input IDs, stream
  targeted observations, compare like endpoints and account for every
  excluded or unavailable result.
- **Reassessment.** Identify affected results after a correction. Reuse
  unaffected evidence and preserve the previous interpretation and reason
  for revision. The project owner retains decisions.

See [structural evidence](structural_evidence.md), [provider comparison](provider_comparison.md)
and [the MolI journey](moli_integration.md).

## Which surface should own a new operation?

Use the common API for a durable scientific question with a stable meaning.
Expose a specialist operation if a technology supplies meaningful controls
or outputs outside that contract. An option accepted by one family can
remain exclusive to that family's module. Resist a public function for
every parser step. A general coordinate measurement belongs in MolSysMT.
A trial selecting one protocol and applying an acceptance rule belongs in
Praxis. Scientific callers should be able to inspect ModelMT evidence
without either a study runner or a graphical client.

Use the [modelling task profiles](modelling_tasks.md) to define supported
operations and the [collection example](collective_analysis.md) to test
whether several apparent votes share a source. The [API sketch](public_api_design.md)
and [native object contracts](native_objects.md) show how the parts compose.
The [implementation plan](implementation_plan.md) selects a smaller first set.
