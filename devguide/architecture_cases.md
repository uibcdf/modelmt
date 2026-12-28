# Worked cases for the model architecture

[Architecture](architecture.md) · [Scope exercise](scope_review.md#the-next-review-exercise)
· Design examples, 27 December 2026

The sample identifiers and values below are invented. These tables describe
expected behavior. They use no provider files, model weights or live
calls. The [synthetic records](evidence/lifecycle.json) and
[offline checks](evidence/test_lifecycle.py) exercise selected identity
and counting rules. They specify neither an archive format nor a public API.

## Changing the weights

An investigator asks for two structures of a supplied subject `S`.
The request `Q` explicitly accepts the publisher's `recommended` revision
of the fictional model `example/fold`. The publisher changes the alias
between two resolutions. The implementation and effective input stay
fixed. Assume each weight label represents a different verified set of
files. In a real record, keep the [asset evidence](model_lifecycle.md#resolve-and-verify-the-assets).

The synthetic records also contain `other/fold`. Both issuers use
`recommended` and their listing order changes. The short name `fold`
alone remains ambiguous in both catalogues.

| Resolution | Request | Model revision | Code | Weights | Effective input |
| --- | --- | --- | --- | --- | --- |
| A | Q | 1 | C7 | W1 | S |
| B | Q | 2 | C7 | W2 | S |

Run `R1` uses A. Its first attempt produces one structure and reports a
failure for the other slot. A retry completes the missing slot. Later,
the investigator explicitly requests a fresh run `R2` using B. The table
shows the final predictions. Candidate labels are local to a prediction.

| Run | Resolution | Attempt | Slot | Outcome | Prediction | Candidate |
| --- | --- | --- | --- | --- | --- | --- |
| R1 | A | 1 | 0 | available | P1 | c0 |
| R1 | A | 1 | 1 | failed | P1 | — |
| R1 | A | 2 | 1 | available | P1 | c1 |
| R2 | B | 1 | 0 | available | P2 | c0 |
| R2 | B | 1 | 1 | available | P2 | c1 |

There is one request with two slots, two resolutions, two runs, three
attempts, five outcome rows and four structural candidates. The failure
still belongs to `R1`. The pair `(P1, c0)` resolves to W1. The pair
`(P2, c0)` resolves to W2. Comparing the results alone cannot establish
that the weights caused a difference between stochastic samples.

**Challenge the history.** If the file selected for A now contains W2,
the preflight for a repeat of A fails. If only the alias changes and W1
is still verified and permitted, a repeat pinned to A can still use W1.
Moving a copy of P1 and reading it on a machine with neither checkpoint
preserves its original association. A record that looks up the alias
again when reading P1 would wrongly attribute the old structure to W2.

## Reopening a partial result

Suppose a consumer reads the interrupted prediction before the retry.
Give it an immutable ID, `P1a`. After the retry, issue `P1` with a link
to `P1a`. The run is still `R1`. The three outcomes have stable IDs
within that run.

| Result | Outcomes visible | Candidates visible | Slots fulfilled | Failed attempts on slot 1 |
| --- | --- | --- | --- | --- |
| P1a | o1, o2 | c0 | 1 of 2 | 1 |
| P1 | o1, o2, o3 | c0, c1 | 2 of 2 | 1 |

Reopening `P1a` must still give the first row. Both `(P1a, c0)` and
`(P1, c0)` cite `(R1, o1)` and the same original sample. They supply
one observation. The same spelling `c0` in P2 refers to a different
origin. An analysis of the partial set stays bound to `P1a`.

If two attempts return different valid outputs for one slot, retain
both. A declared rule with supporting evidence may identify which
fulfilled it. Otherwise mark the assignment unresolved. Arrival order
alone cannot decide it.

## One load and two batches

The [ViableMT example](engine_inventory.md#cases-for-the-wider-proposal)
motivates this separate exercise. Three ordered input occurrences share
a representation. One logical run uses one instance and two planned
subsets. In this **invented** history the second subset needs a retry.

| Attempt | Subset | Input occurrences | Reason | Outcome |
| --- | --- | --- | --- | --- |
| 1 | 0 | i0, i1 | initial | two rows |
| 2 | 1 | i2 | initial | interrupted |
| 3 | 1 | i2 | retry of 2 | one row |

There are three calls, one retry and three fulfilled occurrences.
Preserve each original input index, subset, attempt and returned row.
An output at row zero of the second subset belongs to `i2`. Matching
by molecular identity or row number alone would be ambiguous.

This retry policy applies only where the provider supports independent
subsets. [ViableMT's documented route](https://git.uibcdf.org/MolI/viablemt/src/commit/2138441eac76d0208d05c05ae90b7e551b7af562/devguide/M6_ADMET_AI.md#predict-a-series-of-hits)
raises for the entire call on provider failure. A consumer cannot claim
to have received a partial profile from that failure.

## One structure used twice

Suppose `(P1, c0)` is a joint structural candidate for two declared
participant occurrences. A scientist compares its geometry with reference
X. BindingMT examines the partner assignment and studies the interface.
Both consumers cite the same candidate. Each records its own result and
the evidence it used.

| Change | What should happen |
| --- | --- |
| The scientist substitutes reference Y | Keep both assessments. An interface analysis that used neither reference stays unchanged. |
| The display shows `c1, c0, c1` from P1 | Return three occurrences of two candidates. Preserve the maps for each occurrence. |
| Someone exchanges the two participant labels | Reject a mapping contradicted by independent atom evidence. With no distinguishing evidence, retain the ambiguity. |
| The provider also reports one value for the entire request | Preserve its declared scope. Neither candidate acquires an individual value by inheritance. |

These actions add no model runs. See the existing [projection example](native_objects.md#worked-trace)
for the separate mapping between source rows and molecular structures.

## A proposed identity with two structures

In a different task the supplied subject `S` is a parent. The result
contains one proposed child `T` and two structures of T. Keep the
parent, child, stated constraints and both candidate references. An
assessment of the proposal can remain meaningful even when one structure
cannot be projected.

Returning T in place of S in the first task would violate its fixed
identity requirement. In this task the new identity is expected. A
consumer such as PeptideMT checks its ancestry and constraints. Counting
the two structures as two different proposals would double the number
of identities under review. This distinction survives replacement of
the implementation.

## A representation with partial coverage

A protein representation has two features per token. For this example
the caller requests positions 0, 1 and 2. The provider includes a special
token and truncates the last position. The table shows the saved values
from a single declared model layer.

| Token index | Input position | Feature 1 | Feature 2 |
| --- | --- | --- | --- |
| 0 | special token | 9 | 9 |
| 1 | 0 | 2 | 0 |
| 2 | 1 | 4 | 2 |

ProteinMT could request the mean over covered molecular positions.
The result is `[3, 1]` with coverage 2/3. The unfiltered token mean
would be `[5, 11/3]`. Neither answer supplies a vector for position 2.
Keep the original layer, token map and exclusion reason alongside the
derived mean. Refuse a request for a complete three-position average
when the caller requires full coverage.

## A property with no coordinates

A saved report contains a unitless property score for each of three
input occurrences. Inputs `i0` and `i2` refer to the same small-molecule
state in different contexts. The file lists results out of order.
An accompanying record identifies each source row independently.

| Source row | Input occurrence | Evaluated state | Value | Status |
| --- | --- | --- | --- | --- |
| 0 | i2 | X | 0.4 | available |
| 1 | i0 | X | 0.4 | available |
| 2 | i1 | Y | 0 | available |

Restoring caller order `i0, i1, i2` gives `0.4, 0, 0.4`. All three
occurrences have values. They represent two states. The equal values
cannot establish which row belongs to which occurrence. ViableMT could
inspect the source context and decide whether the score is relevant to
each case. No structural candidate or new inference is required.

**Challenge the reader.** Exchange the identifiers of rows 0 and 1.
The values and state labels still match. Check the row correspondence
against the independent record. If that record is unavailable, report
the source's assignment as unverified. Now remove the value for i1 and
mark the field unavailable with a reason. Coverage falls from three of
three to two of three. A reader that replaces missing values with zero
would report the original numbers and the wrong coverage.

## What the examples suggest sharing

Keep model and implementation identity, the selected assets, input
occurrences, attempts, outcome status and artifact references inspectable
across tasks. Let each task define its own outputs and checks. Even the
meaning of an identity change depends on the request. For a change of
provider within one task, use the [comparison exercise](provider_comparison.md#worked-substitution-on-paper)
to test whether two quantities support the same claim.

These cases leave actual execution, portability and consumer acceptance
open. The [validation plan](validation.md) describes the evidence still
needed from each owner.
