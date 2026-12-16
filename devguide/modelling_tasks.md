# Structural modelling beyond an isolated chain

[Guide](README.md) · Proposed scientific scope, subject to separate qualification

## Separate the molecular question from the technology

Specify the molecular identities, number and identity of occurrences, known
structure, allowed changes, conditioning evidence, expected representation
and the observation that would distinguish alternatives. A request can
combine several of the dimensions below. The number of chains alone
cannot select a protocol.

| Question | What must remain identifiable | What makes a result incomplete |
| --- | --- | --- |
| Complete structure for a supplied sequence | Exact construct, position coverage, presented evidence and all structural alternatives | Missing or substituted positions, undocumented use of external evidence |
| Comparative model | Target, each template, alignment or correspondence revision, covered regions and source contributions | Unresolved alternative mappings or an unknown origin of transferred information |
| Conditional model | Fixed observations, permitted changes, conditioning scope, uncertainty and the method's actual interpretation | A chosen method cannot represent part of the condition or has silently weakened it |
| Joint structure | Ordered participant occurrences, stoichiometry, chemical representation, permitted symmetry and maps to the result | Missing partners, merged copies or an untraceable cross-participant measurement |
| Integrative model | Multiple observation types, states, supported resolution, roles and independent assessment evidence | An observation was reused without disclosure or an apparent agreement depends on unsupported precision |
| Multiple structural alternatives | Shared identity, varying contexts, explicit state assignments if known, common scope and dependence | Collapsing incompatible inventories or treating sample ranks as population weights |

## Comparative modelling

A comparative model can inherit different regions from different sources.
Retain the contributing template identities and alignment alternatives
at the region or site level where available. Distinguish copied coordinates,
newly inferred sites, rebuilt geometry, omitted matter and unknown origin.
Use the public correspondence and molecular operations of MolSysMT.
A gap or a repeated site requires an explicit mapping decision. Never derive
template origin from coordinate similarity alone.

**Receiving case.** Two templates support the internal geometry of
different regions but give incompatible relative placements. Inspect
both region maps and alternative alignments. Preserve the two placement
hypotheses, the sites distinguishing them and the list of observations
already used in construction. Report sensitivity to template choice. A
better match to the source template cannot count as independent validation.

## Conditional modelling and revision of an existing model

Separate an observed coordinate that must remain unchanged, a noisy
observation, a preference, an initialization and a datum reserved for
evaluation. Record what the caller requested and what the implementation
actually enforced. Report unsupported conditions before execution. Even
after a successful call, verify the returned molecular content against
the declared scope. Distinguish absent support, a violated condition
and inability to check it.

**Receiving case.** A caller provides a partial structure, including
two observed positions with the same residue name. A source-to-output
map must distinguish them after reordering. A shifted protected position
and an omitted observation must produce distinct findings. Preserve
the original model, the changed model and the verification result.

MolSysMT owns a local repair or specified edit of an existing system.
ModelMT could own a structural hypothesis conditioned on a partial
observation when several global alternatives are being compared. A
local repair can become one input to a larger comparison. It retains
the provenance of the operation that performed it.

## Multiple components and heterogeneous matter

Model each participant occurrence independently of entity identity and
display chain labels. Preserve chemical state, modifications, non-polymer
membership and explicit connections where known. A joint output can move
all participants. State which relative and internal observations were
preserved. If a provider omits a component, retain the supplied request
and the effective inventory. A reduced system requires a distinct,
explicitly justified comparison.

**Receiving case.** A saved model contains two indistinguishable polymer
sequences, two occurrence labels and a non-polymer observation associated
with one copy. A valid renaming preserves that link and both directional
error blocks. A swap of the copy labels alone should fail when contradictory
atom evidence exists. With no distinguishing evidence, retain the ambiguity.
A symmetry allowed for scoring does not retroactively rename the source.

BindingMT owns the association question, participant roles and interpretation
of the interface. ModelMT would deliver joint structural output and evidence
for a declared set of participants. No docking score or predicted structural
confidence establishes a binding endpoint on its own.

## Integrative modelling and evidence at different resolutions

An experimental observation can describe a region, a relationship, a
mixture or a condition. Preserve the observed quantity, uncertainty,
resolution, alternative assignments, coordinate frame, supported states,
origin and role in construction. Record the forward model used to relate
a structural proposal to an observation and who owns that calculation.
Receive measurements from qualified specialists. Keep definitions and
eligibility explicit when two modalities report apparent disagreement.

**Receiving case.** An observation locates a coarse region but leaves
individual sites unresolved. A second observation distinguishes one
relationship only under a specified state. Assess support separately per
scope. Remove the state assignment and require an inconclusive result
where it matters. A candidate that cannot be represented as a fully atomic
MolSys should retain its original representation and a documented partial
projection or a reason why projection is unavailable.

[Structural evidence](structural_evidence.md) describes possible observation
families. The [PDB-IHM archive](https://pdb-dev.wwpdb.org/about.html)
is a reference for reviewing external representations. This document
makes no claim of support for a particular deposition format.

## Assessing alternative explanations

For each alternative identify the conditions and observations it explains,
the predictions on which the alternatives differ, conflicting evidence
and unknowns. Return the distinguishing regions, relationships and
limitations to the caller. A protocol can decide whether further review
is useful. LandscapeMT interprets statistical populations and dynamics.
ModelMT should keep multiple structural accounts available even when
the current observations cannot discriminate among them.

## Admission of each task

For each additional profile require one original traceable example, a
meaningful negative example, inspectable mappings, a reanalysis after
changing one assumption, cost and access boundaries, a scientific validation
owner and a consumer with a concrete question. A technology's ability to
accept a file is a starting point for this review. See the
[validation matrix](validation.md) and [long-term programme](scientific_vision.md).
