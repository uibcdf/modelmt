# Benchmark design and scientific claims

[Guide](README.md) · Prospective validation work

## Define the claim narrowly

A benchmark identifies an implementation, asset revision, task, input
information, target population, endpoint, comparator, missing-data rule
and uncertainty procedure. Freeze these before choosing a winning result.
Keep previously deposited structures, template-conditioned modelling,
single-sequence prediction and methods using supplied alignments as
separate information conditions. Document any deliberate comparison across
conditions.

| Campaign | Primary contrast | Counterexample to include |
| --- | --- | --- |
| Whole chains | Global agreement, local errors, coverage and failure rate on supplied identities | A truncation removes the most difficult region. |
| Multiple domains | Within-domain structure and relative placement reported separately | Both domains match after separate fits while their relative arrangement differs. |
| Repeated partners | Fixed occurrence and permitted symmetry comparisons, with BindingMT | A good fit is achieved only by swapping two declared partners. |
| Local assessment | Provider confidence versus an explicitly matched observation | The global score is unchanged while a selected region disagrees. |
| Reference-free assessment | Prediction of an observable error from model features, with blinded evaluation later | Related models share a wrong conformation. |
| Method selection | Chosen candidate versus first-ranked, fixed baseline and best available in hindsight | A larger candidate budget wins only through more attempts. |

## Independence and uncertainty

- Split by biological target and the relevant similarity, family or
  assembly groups. Track reference dates, overlap with templates, training
  cutoffs when known and possible leakage. Unknown overlap stays unknown.
- Keep development, calibration and final evaluation material separated.
  Report held-out selection rules and counts. Preserve difficult failures,
  timeouts and abstentions as outcomes.
- Report both per-target and pooled estimates with the unit of analysis.
  When resampling, use independent target groups as the primary units.
  Copies from one crystal or many seeds for one sequence cannot replace
  additional independent targets.
- Report reliability by score range, error distributions, coverage and
  uncertainty where the predicted quantity matches the observed endpoint.
  Check discrimination and rank ordering separately from calibration.
  Never treat a generic confidence score as a probability without a
  defined event and validation.
- For repeated measurements report within-target variability separately
  from variation between targets. Inspect reference and map sensitivity.
  Retain results under prespecified and alternative justified analyses.

The [CAMEO project](https://cameo3d.org/) is a useful reference for
prospective assessment. The [CASP16 assessment study](https://pubmed.ncbi.nlm.nih.gov/40810260/)
offers context for distinguishing local and global questions. Neither
source validates ModelMT.

## A publishable benchmark record

Keep the study question, dated cohort manifest, data rights, split
assignments, revisions, original requests, model assets, context, budgets,
baselines, all outcomes, analysis code and machine-readable results.
Report effect sizes, uncertainty, limitations and changed conclusions.
Use [MolSysSuite #144](https://git.uibcdf.org/MolI/MolSysSuite/issues/144)
for cross-component validation policy. Ownership of method claims stays
with the component making them.
