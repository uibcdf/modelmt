# What a mature ModelMT should enable

[Guide](README.md) · Scientific direction for MolI

## Which results depend on a changed input?

A researcher has two predictions for the same protein. Both assign the
same function. One used the sequence alone and the other also used a
structure. Someone corrects the structure. Which result needs review?

ModelMT should let the researcher identify the exact inputs of each
prediction, inspect their use by each implementation and follow the
affected outputs. ProteinMT could then reassess the functional claim.
The [1S3P example](scope_review.md#proteins) motivates this question.
If the input history is incomplete, the researcher should be able to
see why the affected set remains uncertain.

The same question applies when a team replaces a checkpoint, changes
the representation of a small molecule or revises an assessment of a
peptide. A scientist working directly and a program calling ModelMT
should recover the same model identity, effective inputs, native output
and limitations. Where a specialist makes a new interpretation, a
reader should be able to trace it back to those facts.

## Families of results to investigate

These are candidate uses. Each row needs a specific method, a receiving
scientist or component and a separate validation plan. One AI model can
contribute to several rows.

| Result | What a researcher should be able to inspect | A test that distinguishes the claims |
| --- | --- | --- |
| Learned representations, including protein language model embeddings | Which molecular entities, positions or tokens contributed, which layer was used and how values were pooled. | Request a position absent from a truncated input. A whole-sequence vector cannot supply that missing position. |
| Structural candidates for supplied identities | Every occurrence, sample, failure, confidence field and mapping to the molecular system. | Exchange two identical copies while retaining evidence that distinguishes their atoms. Detect the contradiction. |
| Property or function predictions | The evaluated peptide, protein or small-molecule state, native task definition, scale, uncertainty and any experimental context actually supplied. | Change an assay description that the model never saw. The original prediction stays fixed while a specialist revisits applicability. |
| Outputs of generative models | Input conditions, the origin of each proposed identity and the link to any associated structures. | Distinguish two structures for one proposed identity from two different proposals. Preserve rejected outcomes. |
| Conformational samples | The sampling method, conditions, related draws and any supplied weights. | Permute a set of unordered samples. Their storage order cannot establish a time axis for LandscapeMT. |

To compare providers, hold the scientific question fixed and make any
change in input information visible. To reuse one provider for different
questions, keep the outputs distinct. For instance, a request-level
score and a structure-specific confidence field can originate in the
same run and have different subjects. See the [shared prediction case](boundaries.md#one-provider-two-interpretations).

## Structural assessment as the first application

A team receives several proposed structures. A colleague challenges a
conclusion six months later, after a new observation and a correction to
one source. The team should be able to locate the affected regions,
recover the competing explanations, revise the comparisons that depended
on the earlier evidence and show which conclusions remain supported.
This should work even if the original predictor is no longer available.

Measure progress by the questions that can be answered independently,
the scope verified for each one and the ability to detect a wrong answer.

| Capability | What the end user receives | A demonstration that could fail |
| --- | --- | --- |
| Structural prediction across methods | Explicitly conditioned candidates for supplied identities through common and specialist interfaces | Substitute an implementation. Inspect every changed input, unsupported condition, outcome and native field. |
| Evidence at multiple scales | Views of atoms, regions, relationships and alternative states with uncertainty and missing coverage | Preserve disagreement between internally correct regions and incorrect relative placement. |
| Comparative and integrative reasoning | Competing structural explanations linked to templates and independent observations, including partial and mixed-resolution evidence | Withhold a reused observation. Any conclusion relying on it must reveal the dependence. |
| Collective analysis | Diversity, reproducible groups, alternative representatives, sensitivity to source imbalance and unexplained disagreement | Duplicate a result or change one ancestry assumption. The result must distinguish display changes from changed evidence. |
| Accountable reanalysis | Scoped assessments that projects can reopen, challenge and update | Correct one mapping. Recover affected comparisons, unchanged siblings and their original versions in another process. |

## A demanding end-to-end demonstration

Use previously authorized archived material before considering any live
campaign. Keep the following demonstration independent of a particular
provider, client or agent.

1. **Recover the evidence.** Resolve a deposited model through Sabueso.
   Import two provider results for the same subject, one with a failed
   slot, and a comparative model with incomplete coverage. Recover the
   originals on another machine with the predictor runtimes unavailable.
2. **Challenge comparability.** Change one assignment in a repeated
   subunit and one information source shared by two methods. Inspect
   which comparisons remain meaningful. Keep incompatible entries visible.
3. **Localize the disagreement.** Find a relation between regions that
   separates alternatives even though their internal geometry agrees.
   Inspect the original measurements, an uncertainty field where supplied
   and at least one independent consistency check.
4. **Distinguish interpretations.** Have BindingMT study a declared
   participant relationship while a second scientist examines one local
   region. Both use the same verified structural evidence. Preserve each
   assessment and show how to inspect it directly and in MolSysViewer.
5. **Revisit the conclusion.** A later observation challenges one of the
   interpretations. Praxis identifies the method versions. Recorda links
   the actual operations. Nextia preserves the investigators' questions,
   decisions and reasons. Reevaluate affected results without silently
   rewriting earlier interpretations.
6. **Report what remains unknown.** Deliver an authorized, portable
   comparison with supporting and conflicting witnesses, the effect of
   alternative mappings, and explicit reasons when the evidence cannot
   distinguish the alternatives.

The [MolI integration guide](moli_integration.md) describes ownership.
Receipt from each participating component remains necessary. A successful
ModelMT demonstration cannot certify the whole platform.

## How to measure maturity

| Dimension | Measures to report | A misleading success |
| --- | --- | --- |
| Fidelity | Verified molecular identities, mapped coverage, unresolved assignments, preserved native observations and losses | One readable file with an incorrect occurrence map |
| Scientific validity | Applicability by endpoint and population, uncertainty, held-out comparisons, calibration where meaningful and failure rates | One aggregate score on submitted successes |
| Dependence | Counts by request, actual model, source and independent target, plus sensitivity to uncertain grouping | More seeds counted as new targets |
| Resilience | Results recoverable without an engine, successful migrations, detected substitutions and explicit gaps in provenance | An archive that opens only in its original directory |
| Scale | Resource use for catalogue queries, selective reads, full comparisons and recovery after interruption | A small response concealing a full dense decode |
| Use across MolI | Revisions received by real consumers, correctly rejected invalid inputs and reproduced decisions under changed evidence | Many names listed as possible consumers |

Each measure needs a denominator, benchmark revision and owner. Set
thresholds for a defined application only after describing its cost of
error. Report regressions and improvements by profile. Retain negative
findings even when a method is retired.

## Boundaries that preserve room to grow

Support a new scientific modality when the observables and validation
responsibility are clear. Keep model training infrastructure, scheduling,
generic molecular storage, project history and domain-specific decisions
with their respective owners. A structural method producing an additional
output does not give ModelMT authority to interpret every downstream
endpoint. A future method may be classical, learned or hybrid.

The [roadmap](roadmap.md) orders the research questions. The
[implementation plan](implementation_plan.md) defines the first bounded
deliveries. Admission, implementation, interoperability and scientific
qualification remain distinct milestones.
