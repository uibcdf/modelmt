# Design review for MolI

[Guide](README.md) · 15 December 2026 · Review of
[the first project definition](https://git.uibcdf.org/MolI/modelmt/commit/31cf9b5f03fb9ba594642ede30f07e951bdae9be)

## Recommendation

Continue the scientific component proposal. ModelMT has a useful job
even when nobody asks for a new prediction. A researcher needs to know
**which structural conclusions survive a change of reference, mapping,
method or observation**. Give that question equal priority with generation.
The two operations can share model identity, evidence and assessment,
while each retains independent users and tests.

The initial plan was strong on native output fidelity and dependency
boundaries. It made the first successful operation resemble another
archive reader. It also made unresolved scientific questions hard for a
consumer to distinguish from unavailable files. The first demonstration
should expose a scientifically significant difference a consumer can
inspect and reproduce. Two working file readers alone would be insufficient
grounds for a new member.

## Findings in priority order

| Risk in the first draft | Why it matters | Proposed correction and receiving check |
| --- | --- | --- |
| A whole score could stand in for local structure, relative placement and plausibility. | Both [constructed controls](evidence/README.md#two-blind-spots-in-the-distance-comparison) have a perfect score on one scope while failing another check. | Retrieve independent findings by region, relation and method. Preserve the conflict and the original score. |
| One word, candidate, meant a requested slot, a surviving model and potentially a project hypothesis. | Failed slots, retries and aliases change the apparent number of independent structures. | Separate the [identity counts](conceptual_data_model.md#worked-sample-ledger) and keep original provider IDs. Repeat one read and one real attempt. Only the latter adds an inference attempt. |
| Assessments were described mostly as model-to-coordinate comparisons. | Many observations restrict only part of a model. Two files can also reuse the same evidence. | Represent [observation roles and dependence](structural_evidence.md) and distinguish internal consistency from held-out agreement. |
| A common interface lacked a concrete test of scientific interchangeability. | Different providers can accept a request yet silently answer different questions. | Compare [two saved profiles](provider_comparison.md) on effective inputs and estimands. Preserve incompatible results without pooling their scores. |
| A single study or API example could imply a capability was ready. | Readable, executable, validated and authorized are independent facts. | Give every supported operation a [scope of evidence](validation.md#what-a-consumer-should-be-able-to-discover). Reject out-of-scope reuse. |
| Cohort operation was implicit. | Partial failures, duplicates and changes of method can distort a comparison. | Use the [collection and recovery case](provider_comparison.md#collections-and-recovery). Recover one failed item without replacing past observations. |
| The replay launcher trusted the exit code of any selected test subset. | It accepted an invalid data path when the data tests were deselected. | [ModelMT #2](https://git.uibcdf.org/MolI/modelmt/issues/2) has an executable regression. The original four checks did run. |

## What a convincing first review would show

A scientist can inspect a reference-sensitive observation, reopen it with
the original inputs absent but their identities preserved, and later
verify it from a different authorized location. A second consumer can
distinguish an unchanged model from a new assessment, an independent
reference from one used for conditioning, and a geometric check from a
decision. A third case with no experimental structure still yields useful
internal checks with explicit limits.

The executed work covers reference sensitivity, geometry and launch
integrity. The [platform journey](moli_integration.md), provider substitution
and specialist APIs remain design targets. The study has one deposited
model and one experimental entry. Its two chains cannot measure predictive
generality. No implementation or admission is implied by this review.

## Decision for the suite

Prefer the separate component if the combination of structural inference,
independent assessment and reuse across domains proves useful in actual
receiving. Keep primitive measurement, format conversion and molecular
editing with MolSysMT. Seek an explicit decision about any change to
the earlier monomer proposal. If only byte verification is common, share
that smaller responsibility. If only a general molecular measurement is
missing, extend its existing owner. The open decision belongs to
[MolSysSuite #146](https://git.uibcdf.org/MolI/MolSysSuite/issues/146).
