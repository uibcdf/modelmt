# Candidate operations

[Guide](README.md) · Design inventory · [Current experimental calls](offline.md)

The user should be able to ask a question without choosing an archive
layout or installing an unrelated engine. The [model catalogue](model_catalogue.md)
supports offline discovery, exact selection and a limited check of the
selected route in `modelmt.experimental`. A user with a saved result or a
structure to assess can start directly with that evidence. The
[Python proposal](public_api_design.md) shows both routes.

| Question | Proposed operation | Return and decisive guard |
| --- | --- | --- |
| What can I do with this technology today? | [`list_technologies` and `assist`](assistance.md) | Review guides, exact profiles and limitations. Only an explicitly selected profile can trigger a local check. |
| Which profiles fit my task and representation? | `list_profiles`, `get_profile` | List matching [descriptions](model_catalogue.md#what-to-keep-for-a-profile) or retrieve one exact revision. Leave local availability unknown until checked. |
| Can this installation read the files or perform inference? | `get_capabilities` | Separate reader, runtime, asset, permission and validation evidence for the selected profile. Identify the environment and time of each check. |
| Does this copy match the declared asset revision? | `open_asset_registry`, `verify_assets` | [Compare files by role, size and digest](assets.md). Keep byte verification separate from permission and model execution. |
| Does the selected profile match my request? | `check_request` | [Declared references and constraints](requests.md), the resolution so far and reasons. Molecular fidelity and runtime estimates still need separate checks. |
| What does the selected model produce? | `run` | One result of the declared task, with a fixed resolution per run. Recheck actual inputs, assets and limits. Release resources owned by the call. |
| Which structures does a specified method propose? | `predict_structure` | Require a structural task and return its prediction through the same execution path. |
| Can I share one instance across calls? | `load_model` as a context manager | Only for profiles with verified isolation, matching bindings and reliable cleanup. |
| What does this structural archive contain? | `open_prediction` | Structural result and source declarations, including failures. No inference. |
| Can I retain and reopen this exact result? | `save_result`, `open_result` | Preserve result ID, original artifacts where permitted, external references and losses. Verify the saved manifest against the caller's receipt. |
| Which output did a study use? | `result.outputs[output_id]` | Match the result ID first, then the versioned definition, subject and scope. |
| What became of each sample? | `prediction.outcomes` | Slot and attempt history, retained artifacts, failed, missing and unattempted outcomes. Preserve original row IDs. |
| Which structural candidates exist? | `prediction.candidates` | Identified models, eligibility, native locators, ranking context, reasons and links back to outcomes. |
| Which atoms and groups correspond? | `prediction.get_mapping` | Maps with original labels, source and output axes, coverage and ambiguity. Delegate molecular correspondence to MolSysMT. |
| What confidence did the source report? | `prediction.get_confidence` | Typed field or selected block and exact axes. Missing fields require an explicit status. |
| How can I manipulate one structure? | `prediction.to_molsys` | Native MolSys with optional projection report. Verify compatibility before stacking. |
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
