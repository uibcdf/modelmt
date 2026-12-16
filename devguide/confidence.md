# Interpreting confidence

[Guide](README.md) · Proposed measurement semantics

## Ask who estimated what

Keep each provider claim with its source model, exact method, scope,
definition, axes, units, direction and eligible observations. An intrinsic
quality check, a supervised accuracy estimate and agreement with a selected
reference are different measurements. Labels that look alike can refer
to different experimental questions.

| Quantity | Preserve | Invalid shortcut |
| --- | --- | --- |
| pTM | Subject, global or chain scope, normalization, software and source value | Use the whole model's pTM for an extracted chain. |
| ipTM and related scores | Source definition, participants, aggregation and direction if relevant | Interpret confidence in relative placement as measured affinity. |
| pLDDT | Native atom, token or residue axis, range, eligibility and provenance | Compare a token mean to an atom mean without declaring the weighting. |
| Predicted aligned error (PAE) | Ordered alignment and evaluated axes, length unit, missing cells and any clipping | Symmetrize a directional estimate or replace an unavailable block with zeros. |
| Provider rank | Candidate population, ranking field, direction, tie rule and version | Treat ranks from distinct requests as an absolute scale. |
| Experimental B factor | Site, source convention, physical unit and missing values | Infer pLDDT from a numeric range or assume an overloaded file column always stores displacement. |

The [ModelCIF dictionary](https://mmcif.wwpdb.org/dictionaries/mmcif_ma.dic/Categories/ma_qa_metric_local_pairwise.html)
illustrates a pairwise declaration that retains two distinct position
identities. Confirm the producer's convention before projecting any file.
See the [Boltz](boltz.md) and [AlphaFold](alphafold.md) reviews for
differences between actual outputs.

## Checks with observable failures

In a synthetic directed matrix in Å, let rows mean aligned positions
and columns evaluated positions.

```text
original        rows [2, 0], columns [2, 0]
0 1 2           8 6
3 4 5           2 0
6 7 8
```

Using the transpose would return 2 instead of 6 in the upper right.
If an axis has missing positions, keep the requested shape and validity
mask or return the covered axes explicitly. Bound memory by the requested
block and disclose any full decode that the file format requires.

For a per-atom score a requested group summary must name the eligible
atoms, aggregation, weights and missing policy. A source score of 0.83
on a unit scale can be displayed as 83 on a 100-point scale under an
explicit conversion. That conversion alone cannot establish equivalence
between methods.

The [offline comparison](evidence/README.md) preserves two slightly
different global pLDDT values from the same deposited entry. A consumer
can choose a preferred source with a reason, while both original claims
remain accessible. A mean recomputed over the observed subset is a third
quantity. See [model assessment](assessment.md) for uncertainty and coverage.
