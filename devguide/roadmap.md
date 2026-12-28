# Research and delivery roadmap

[Guide](README.md) · Planning horizons, independent of release numbers

## What exists now

MolSysSuite has admitted ModelMT as an incubating scientific component.
The first [experimental operations](offline.md) build on the independent
[offline study](evidence/README.md). The [implementation plan](implementation_plan.md#order-of-work)
sets priorities and lists the evidence needed for each delivery. See the
[current API and its limits](implementation_plan.md#what-callers-can-use-today)
before relying on an operation.
The [scientific vision](scientific_vision.md) describes the questions
that motivate these milestones.

In parallel with the structural proposal, the [scope review](scope_review.md)
asks which model operations could also serve peptide, protein and
small-molecule specialists. The proposed comparison uses saved results
with different scientific meanings. Each additional capability would need
its own owner, users and evidence.

## What progress would look like

| Horizon | Demonstration | Reason to defer expansion |
| --- | --- | --- |
| Evidence interchange | A scientist can inspect one original candidate, verify a metric and obtain an editable molecular system offline. | The same need is fully satisfied by a public molecular converter or source reader. |
| Independent assessment | A structural model without predictor metadata can be compared against alternative observations. | The result merely republishes an existing distance measurement. |
| Technology interoperability | Two different source families retain their special evidence through one common operation. | A shared option would change the underlying scientific meaning. |
| Domain adoption | BindingMT and Praxis consume a result and reject changed evidence using their own checks. | A hidden dependency cycle, duplicated engine or ambiguous occurrence remains. |
| Live generation | A bounded, attributable local profile produces candidates that can be reopened without the engine. | Code, assets, compatibility, resource limits or data permissions remain unresolved. |
| Scientific evaluation | An independent benchmark quantifies error, uncertainty, abstention and out-of-domain limits. | The evaluation population overlaps development data without a suitable control. |

## Priorities beyond the initial delivery

1. **Spatially resolved evidence.** Separate what is known about a
   region from its placement relative to the rest of the model. Extend
   the two blind-spot controls to independent reference observations.
2. **Methods and collections.** Exercise [a provider substitution](provider_comparison.md)
   with missing outcomes and genuinely different evidence definitions.
   Check [how source dependence affects support](collective_analysis.md).
   Recover a partially completed comparison and measure the cost of
   querying one block from a large result.
3. **Alternative hypotheses.** Preserve conflicting observations and
   identify which differences survive reference and correspondence choices.
   Use the [MolI receiving case](moli_integration.md) to show that a
   scientist can revise one conclusion without replacing unrelated results.
4. **Broader structural evidence.** Evaluate comparative models, partial
   observations and heterogeneous chemistry through [explicit evidence
   profiles](structural_evidence.md#beyond-a-single-reference-structure).
   Use the [modelling tasks](modelling_tasks.md) to identify which
   observations are independent of the inputs. Verify new scopes
   independently before generalizing rankings or confidence.

## Longer-range scientific questions

- Can a modeller distinguish uncertain relative domain placement from
  uncertainty within each domain? Test crops, rigid motions and alternative
  references separately.
- Which portions of a heterogeneous assembly can be compared when
  providers use different tokenizations or leave out molecular groups?
  Require per-component coverage and explicit missing blocks.
- Can an assessment be calibrated for a specified observation without
  privileging one method's internal score? Include classical and repaired
  models in a separate, independently evaluated cohort.
- Which ranking changes are driven by an altered reference, a different
  mask or a different scientific objective? Preserve the original ranking
  and evidence dependence.
- Can large result collections support selective reading, relocation,
  duplicate file reuse and reanalysis without losing candidate ancestry?
  Measure memory, I/O and recovery from interruption alongside fidelity.

## Decisions to revisit

The location of the long-term archive contract, possible general molecular
form adapters, terminology of the first result class and the cost of
maintaining specialist APIs remain open. Revisit these with concrete
receiving results. Adding another engine, a live hosted service or a new
molecular class calls for a separate scope decision. A roadmap item conveys
no obligation to install a provider or publish a release.
