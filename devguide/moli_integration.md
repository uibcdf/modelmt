# How a model contributes to a MolI investigation

[Guide](README.md) · Proposed end-to-end receiving case

## A result that a scientist can challenge

A team asks whether two regions have a well-supported relative placement.
A second team uses the same coordinates to examine a local feature.
Both must be able to inspect the original result when an observation
changes. A useful platform preserves which conclusion depended on which
measurement. The model file alone cannot answer that question.

Use MolI's [scientific learning loop](https://git.uibcdf.org/MolI/MolI/src/commit/9217ea61859e09933fef5cfecada3c5c9fe6904d/architecture_1.0/LEARNING_LOOP.md)
and [audit and replay goals](https://git.uibcdf.org/MolI/MolI/src/commit/9217ea61859e09933fef5cfecada3c5c9fe6904d/devguide/REPRODUCIBILITY_AUDIT_AND_REPLAY.md)
as the design references. These are intended relationships. No common
runtime or completed transfer to Nextia is asserted.

| Stage | What the scientist should be able to do | What ModelMT exchanges |
| --- | --- | --- |
| Know | Resolve a deposited assertion through Sabueso, or bring an authorized local file. | A pinned source, evidence roles, identities, scope and source limitations. |
| Model | Choose an explicit method directly or through Praxis. Inspect conditions, cost unknowns and the evaluated domain. | A capability description, effective inputs and a request with explicit provider binding. |
| Do | Import or execute, then inspect individual failures, surviving samples and resulting molecular views. | A typed result, references to original evidence, optional Recorda operations and attribution. |
| Discover | Compare observations and alternatives. Inspect local and cross-region differences in MolSysViewer. Let BindingMT interpret partner relationships. | Separate assessment IDs, maps, coverage, units, unresolved conflicts and view-ready quantities. |
| Learn | Record why a conclusion changed, which question remains open and what merits independent review. | Immutable references for Nextia. A revised assessment can cite its predecessor and the change in evidence. |

Nextia owns a project's candidate role, rationale, conclusions and human
decisions. One ModelMT model can serve several projects without acquiring
a single acceptance state. A useful result can be conflicting or
inconclusive. Curating an observation into Sabueso or generalizing a method
in Praxis requires a separate review. Moli can explain or assist with a
method, while the recorded calculation remains usable directly.

## Change one assumption at a time

| Change after an initial assessment | Expected effect | What stays available |
| --- | --- | --- |
| A database entry is revised | Resolve a new source reference. Inspect whether the changed fields affected interpretation. | Original bytes or retained digest, archived assertion and original result. |
| A site label was mapped to the wrong occurrence | Flag affected projections and dependent analyses. Supply a corrected mapping and repeat those comparisons. | The original run, prior map and the reason for correction. |
| A new reference contradicts the earlier one | Add a comparison on common and reference-specific support. Show the disagreement. | Both observations, including an inconvenient one. |
| A confidence threshold changes | Reevaluate the dependent decision in the consumer. | Raw confidence, unchanged geometry and assessments independent of the threshold. |
| Storage access expires | Identify which artifacts cannot be verified now and what can still be inspected. | Authorized metadata and the prior verification receipt. |
| A provider can no longer run | Keep offline import and assessment available wherever data rights and evidence permit. | Exact implementation history and the unresolved execution prerequisite. |
| A new provider is substituted | Record a distinct method and effective conditions. Test whether the endpoint is comparable. | Previous results and evidence of any shared inputs. |

Represent those relationships by explicit references to inputs, method
versions and consumed fields. A later audit should locate every result
depending on a corrected field without asserting that every sibling
analysis was invalidated. An incomplete dependency record requires a
visible review flag.

## What a receiving team should test

Use one archived result with two distinct assessments and one failure.
Give each consumer a durable reference and an immutable description of
the verified scope. Move the archive and restore it in a fresh process.
Check the original observations and both maps. Then remove access to a
required input and repeat. Report separately whether the history can be
read, the artifacts verified, the method executed, the comparison justified
and a fresh invocation authorized. A success on one question does not
supply the others.

For MolSysViewer, select two copies out of their original order and show
an uncovered region, a genuine zero and a directional pair measurement.
Selecting the opposite direction must change the displayed source cell
where appropriate. A click should resolve the original site and source
candidate. The client renders evidence. Numerical definitions remain with
the scientific owner.

For a portable report, give a scientist the exact question, model and
reference identities, overview, conflicting witnesses, effective units,
denominators, exclusions, provenance and a way to recover the raw results.
Apply the audience's access rights separately to each referenced artifact.
The same evidence should be inspectable from Python, a notebook or a
stored report.

These exercises adapt MolI's [operational stress cases](https://git.uibcdf.org/MolI/MolI/src/commit/9217ea61859e09933fef5cfecada3c5c9fe6904d/architecture_1.0/APPENDIX_OPERATIONAL_EPISTEMIC_STRESS_TESTS.md).
Joint receiving with the relevant owners remains pending.
