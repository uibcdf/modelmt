# Structural assessment and comparison

[Guide](README.md) · Proposed scientific design

## Choose an endpoint before selecting a score

| Question | Evidence | Limit |
| --- | --- | --- |
| Is this model internally consistent? | Molecular inventory, representation, geometry, connectivity and local conflicts with complete eligibility masks. | Agreement with geometric rules alone cannot establish structural accuracy. |
| Where do the candidates disagree? | Mapped structural differences, local contact agreement and a declared alignment or frame convention. | Related methods can agree for the same reason and share an error. |
| How well does a model reproduce an observation? | Independently identified reference and a method suitable for that observation, with missing regions and uncertainty retained. | A selected experimental model represents a particular construct and context. |
| Does the method estimate its error adequately? | Matched predictions and observations from an independent cohort, using a defined target quantity. | A disagreement score may measure a different endpoint from the provider estimate. |
| Which candidate should be examined first? | A declared ranking criterion, alternatives, eligibility and sensitivity to scope. | The decision to use a candidate remains with the caller or protocol. |

Before combining measurements, inspect the [evidence for individual regions
and relationships](structural_evidence.md). The [constructed examples](evidence/README.md#two-blind-spots-in-the-distance-comparison)
show how a perfect local score can coexist with a change of handedness
or an incorrect relative placement.

## Comparison procedure to evaluate

1. Identify the candidate geometry, state, source scope and reference
   version. Record differences in sequence, construct, partners, chemical
   context and visible observations. Explain any use of the reference
   during generation or selection.
2. Establish correspondence before calculating the endpoint. Preserve
   identity-based and symmetry-based alternatives. A symmetry permutation
   valid for comparison must not overwrite original occurrence identity.
   If several maps remain possible, assess sensitivity or return an
   unresolved result. Report budgets that prevent exhaustive evaluation.
3. Define eligible sites, atoms or pairs independently of which candidate
   wins. Keep requested, eligible, observed and evaluated denominators.
   Record masks and why sites were excluded.
4. Compute a specified endpoint with units, method version and effective
   settings. Report local profiles and aggregation weights. Distinguish
   the set used to fit coordinates from the set used to measure error.
5. Repeat with plausible references or justified alternate assumptions.
   Preserve each assessment and report which conclusions change. Do not
   optimize the correspondence against the quantity being claimed without
   disclosing that selection.

For internal checks use public chemistry, geometry and interaction tools.
For a joint result obtain participant assignments from BindingMT. Keep
local model evidence separate from the biological interpretation of an
interface. An assessment may be useful before or after relaxation. Give
each geometry its own identity.

## Ranking example

A covers 100 of 100 requested positions and scores 84 over them. B covers
60 and scores 90 on that subset. Over the same 60 positions A scores 92.
Ranking the raw means puts B first. Matching coverage puts A first, with
40 positions unanswered for B. A whole-target comparison may be inconclusive.

Preserve the three means and their denominators. State the common scope,
the missing region, any threshold and tie rule. In a disconnected comparison
graph return separate comparable sets. A single ordering requires a
defensible common endpoint. Unknown observations carry no automatic penalty
or reward. If the method under review supplied the original ranking, retain
it alongside any independent comparison.

The [1TCD study](evidence/README.md) tests a different source of sensitivity
by varying the reference while preserving the candidate and shared positions.
See [benchmarks](scientific_benchmarks.md) for generalization.
