# Evidence by region and relationship

[Guide](README.md) · Proposed research programme

## Start with the structural question

A scientist may trust the local geometry of two regions and still have
little support for their relative placement. Another may need an observation
about only the mapped part of one region. Represent the support for each
question independently. Keep the same candidate and the underlying
measurements available when a new question is asked.

| Subject | Possible question | Evidence to preserve | Invalid inference |
| --- | --- | --- | --- |
| Molecular identity | Is the supplied construct represented? | Occurrence, sequence, state, modifications, atom inventory and unresolved positions | A matching name proves the same construct. |
| Local region | Which sites have reproducible local geometry? | Eligible sites, atom selection, local discrepancies, confidence axes and missingness | Local agreement certifies the relative pose of two regions. |
| Relation between regions or copies | Is the relative placement supported? | Ordered pair of mapped regions, fixed frame, fitting scope, cross-region measurements and directional uncertainty | A good fit after moving each region separately certifies their placement. |
| Whole candidate | Does the full molecular model satisfy the declared checks? | Component-wise coverage, geometry, stereochemistry and reference agreement | One favorable mean erases a local problem. |
| Model set | Which distinctions are stable across alternatives? | Correspondence, alternatives, shared sources, variation within and between methods | Sample frequency establishes equilibrium population. |
| State or observation | Are apparently contradictory structures conditional on different contexts? | Declared state and experimental conditions, construct and observation uncertainty | Every disagreement is a prediction error. |

The [distance controls](evidence/README.md#two-blind-spots-in-the-distance-comparison)
motivate separate checks. A future operation should expose per-region
observations and cross-region evidence, including empty support. Do not
collapse these into an overall trust score. The intended consumer decides
which aspects matter.

## Evidence can enter more than once

Give each input an identity and a role at each stage, such as conditioning,
fitting, selection, evaluation or later independent review. Record shared
ancestry of a derived observation. Two file hashes can be different because
one structure was renumbered. They can still describe the same observation.

Suppose a comparative model used reference A. Agreement with A is a
consistency check. If a researcher chose the best candidate by looking at
B, agreement with B also reflects selection. A new experimental observation
C can support an independent test subject to the stated overlap checks.
If the earlier history is unknown, mark independence unknown. A matching
coordinate file or an accession with a new version cannot resolve it alone.

Retain the distinction between variation across samples, disagreement
among methods, reference sensitivity and error against an observation.
Estimate each on a declared population. Report shared training information
as unknown when unavailable. Calibration transfers only within an evaluated
endpoint and domain. The [benchmark plan](scientific_benchmarks.md) defines
the needed comparisons.

## Beyond a single reference structure

Start with a source-specific observable, its permitted interpretation and
an owner for computing it. Do not invent missing atoms or silently turn a
coarse observation into atom-level truth. Preserve masks, uncertainty,
conditions, units, maps and alternatives wherever applicable.

| Evidence family for later review | ModelMT's proposed contribution | Required control |
| --- | --- | --- |
| Comparative models, templates and partial structures | Explain retained, copied, inferred and uncovered regions. Compare the coverage of competing accounts. | Change a template while holding target identity fixed. Dependence and unsupported sites remain visible. |
| Experimental restraints | Relate a declared measured observable to predicted values with their experimental scope and ambiguity. | A datum used during fitting must be identifiable in a later assessment. Ambiguous assignments retain alternatives. |
| Maps and densities | Consume a qualified specialist's local agreement measurements with map revision, frame, mask and fit history. | A changed transform invalidates the old spatial association. A fit to one map cannot be reported as an independent comparison to that same map. |
| Alternative states or resolutions | Describe where competing accounts can and cannot be distinguished. Keep the observation model and supported granularity. | A coarse representation must leave unsupported atom-level endpoints unavailable. |
| Nucleic acids and heterogeneous systems | Test whether identities, stereochemistry, ions, modifications, components and inter-component axes survive interchange. | Include a repeated participant and an unsupported chemical component. Unmapped parts must affect coverage. |

The [ModelCIF protocol description](https://mmcif.wwpdb.org/dictionaries/mmcif_ma.dic/Categories/ma_protocol_step.html)
and [feature-level quality metrics](https://mmcif.wwpdb.org/dictionaries/mmcif_ma.dic/Categories/ma_qa_metric_feature.html)
provide precedents for describing methods and scoped results.
[PDB-IHM](https://pdb-dev.wwpdb.org/about.html) is a useful comparison for
integrative models and associated observations. Evaluate the existing
representations and specialist owners before proposing new storage or
numerical engines. These are research questions, with no modality-specific
support claimed.

## When the available measurements cannot decide

Report which alternatives remain compatible, which evidence conflicts,
which region or relationship distinguishes them and which uncertainties
prevent a conclusion. Distinguish unresolved correspondence from genuine
agreement across all admissible mappings. Changing a constraint, a reference
or an eligibility rule should produce a new assessment. A research protocol
can use these differences to prioritize a further comparison. ModelMT
must leave the project decision with the investigator.
