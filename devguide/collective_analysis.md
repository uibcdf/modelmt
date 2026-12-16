# Comparing a collection of structural models

[Guide](README.md) · Scientific design with a [synthetic arithmetic check](evidence/test_collection.py)

## What is the collection supposed to tell us?

Three questions often share the same input files. How many distinct
structural alternatives are represented? Which relationships recur across
different sources? Which of the alternatives agree with an independent
observation? Answer the first two descriptively. The third requires a
suitable reference. Agreement can arise from shared inputs or a shared error.

A set of predicted structures has no inherent time order or equilibrium
weights. LandscapeMT owns population and kinetic inference when the
supporting evidence exists. ModelMT should characterize the diversity and
support of the submitted hypotheses under explicit comparison choices.

## A small example that changes the answer

The [fixture](evidence/collection.json) contains invented separations for
one relationship on one subject. The values are deliberately simple.
There are no molecular coordinates or results from a real provider here.
The fixture is an illustration, independent of any future archive format.

| Source | Models with a measurement | Separation in pm | Other outcomes |
| --- | --- | --- | --- |
| A | 1, 2, 3 | 200, 220, 240 | Model 1 is displayed twice. |
| B | 1 | 800 | None |
| C | 1 | 840 | None |
| D | None | Unavailable | Model 1 lacks a mapped site. Another slot failed. |

The example has seven outcome rows, six structural candidates and five
measured candidates. Seven display occurrences happen to have the same
count as the outcome rows. They represent different inventories. Model
`1` in A differs from model `1` in B. Resolve by prediction and candidate ID.

For this example only, compare two measurements by their absolute difference.
At a tolerance of 50 pm inclusive, every pair within each of two sets agrees
and no pair across them agrees. This gives a short-separation set and a
long-separation set without any ambiguous edges. The example does not
define a general clustering algorithm or a recommended tolerance.

| Counting rule | Short | Long | Interpretation |
| --- | ---: | ---: | --- |
| Measured display rows | 4/6 | 2/6 | Repeating the first image gives it an extra vote. This is a deliberate error control. |
| Distinct measured candidates | 3/5 | 2/5 | Source A supplied more models than B or C. |
| Equal total weight per represented source group | 1/3 | 2/3 | Each of A, B and C gets one unit, split among its eligible candidates. |
| Same weighting if B and C share one source group | 1/2 | 1/2 | A change of ancestry assumptions produces a tie. |

Counting distinct samples favors the short alternative. Showing B/1
four more times would reverse the majority among displayed rows while
leaving the sample count unchanged. Giving each represented source group
equal weight favors the long alternative. Grouping B and C together
produces a tie. Report the sensitivity.
Equal weighting is an analysis choice. It cannot establish independence
or the probability that one structure is correct. D contributes to the
coverage report even though it has no eligible vote.

Across the ten unordered measured pairs the mean absolute difference is
372 pm. The overall mean separation, 460 pm, describes none of the five
samples. Minimizing the sum of within-set differences selects A/2 as the
short set's medoid. Both B/1 and C/1 tie in the long set. Retain both ties
and the candidate references. Averaging coordinates could create an
unobserved structure that needs a separate molecular and scientific review.

Reproduce the arithmetic from the repository root.

```bash
python -m pytest --receptor=llm devguide/evidence/test_collection.py
```

The tests check the ledger, a repeated display, all pair differences,
representatives, changes of weighting and order, within-source disagreement
and zero coverage. These checks use only pytest and the Python standard
library. They qualify the example arithmetic, leaving a general ModelMT
analysis API and empirical validation pending.

## What a future collection operation should do

1. **Declare the question and eligible inventory.** Identify subjects,
   versions, repeated occurrences, state and conditioning. Keep failed
   jobs, unusable models and unknown histories visible. Deduplicate verified
   aliases while retaining distinct runs with coincident geometries.
2. **Match the molecular scope.** Record correspondence and alternative
   allowed permutations. Separate the fit scope from the evaluated scope.
   A per-pair overlap may differ across edges. Use a common mask for a
   common quantitative claim, or report which comparisons remain local.
3. **Select a representation and distance.** A whole-structure discrepancy,
   an internal region comparison, a relation between regions and a change
   in contacts answer different questions. Obtain molecular primitives
   from MolSysMT and partner-specific measurements from BindingMT. Retain
   direction where the source field is asymmetric. Never use missing
   distances as zero or turn a directional confidence matrix into a
   symmetric distance without a separately justified transformation.
4. **Describe diversity.** Report the distance distribution, number of
   evaluated and omitted pairs, local disagreement profiles and any
   grouping. Specify algorithm, linkage, cutoff, initialization, tie
   rules and treatment of unassigned cases. Check sensitivity to ordering,
   threshold and correspondence. A chain of near neighbours can connect
   two endpoints that are far apart. Report that distinction explicitly.
5. **Choose representatives only for a purpose.** A medoid, a highest
   native rank and the best supported candidate against an independent
   reference can differ. Preserve the purpose, score, ties, exclusions and
   the original membership for each choice.
6. **Challenge the conclusion.** Compare equal candidate and declared
   group weights. Leave out one group at a time. Repeat under plausible
   assumptions about unknown dependence. Report unsupported groups and
   whether a conclusion survives, reverses or becomes indeterminate.

## Proposed result

A collection comparison should retain ordered input references, eligible
and excluded counts, map and mask identities, pairwise evidence or a
bounded reference, groups and assignment uncertainty, representatives,
weighting assumptions, sensitivity results and the locations of disagreement.
Allow inspection of any aggregate back to its contributing pairs. Keep
the endpoint and denominator alongside each number.

For large collections, list metadata before opening dense arrays. Publish
whether comparisons are exhaustive, sampled or approximate, with the
sample design, reproducibility information, budget and unevaluated pairs.
A partially observed graph cannot establish that a missing edge separates
two groups. Compare with exact results on a tractable subset before
advertising any approximation. See [collection recovery](provider_comparison.md#collections-and-recovery)
and [study design](scientific_benchmarks.md).
