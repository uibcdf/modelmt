# Classifying methods, implementations and structural models

[Guide](README.md) · Proposed vocabulary for the [technology inventory](engine_inventory.md)

## What does “model” identify?

A scientist may ask for the version of a model while pointing to a structure,
a set of learned parameters or an entry in a database. Name the subject of
each assertion before comparing versions. For an **AI model**, identify
the task, method, implementation and **parameter set** or **checkpoint**
where known. Identify the result separately. A **structural model** is a
proposed representation of specified molecular matter. A **structure
predictor** is a method that can produce such representations.

The examples below concern structural prediction. Other [kinds of output](scientific_vision.md#families-of-results-to-investigate)
have different subjects and axes. For example, an embedding might index
tokens, while a property prediction can refer to an entire chemical state.
Neither requires a structural candidate.

The label `Boltz-2` can narrow a [catalogue search](public_api_design.md#find-and-select-a-model).
On its own it cannot identify the software, checkpoint, input evidence,
numerical conditions or sample that produced a particular structure.
The [model life cycle](model_lifecycle.md) explains how to resolve the
choice and preserve the original selection after an update.

## Independent dimensions

| Dimension | Question for the record | Example of a distinction worth keeping |
| --- | --- | --- |
| Scientific task | What question was asked, for which supplied identities? | One isolated chain, multiple declared occurrences, assessment of a supplied model. |
| Structural representation | What does the output actually describe? | Atoms, a subset of sites, coarse features, mixed resolution, multiple states or alternative assignments. |
| Method family and variant | Which scientific method was requested? | A family can have distinct generations, tasks and variants. Preserve the original designation and a resolved identifier if known. |
| Architecture | Which modelling principles are documented? | Comparative, geometric, learned or hybrid. Record specific architecture details only where evidenced. One method can combine several. |
| Implementation | Which code realized the method? | Distribution, release, source revision, patched build, executable or service build. An import name alone is insufficient. |
| Parameters and assets | Which learned parameters or reference data were used? | Distinguish weight revisions, dictionaries, alignment data, templates and other resources. A method may have no learned parameters. |
| Access route | Through what boundary was the result obtained? | Saved artifact, local Python, executable or explicitly authorized service. Keep the original execution route separate from a later import. |
| Input evidence | What did the method actually see? | Supplied sequence, alignment, templates, partial observations, conditions, masks and their revisions. |
| Execution | What was observed on this attempt? | Effective settings, stochastic controls, numerical precision, limits, elapsed work, failures and unknown runtime facts. |
| Output profile | Which interpretation describes the files? | Producer layout, schema revision, confidence axes, units, score definitions, aliases and optional outputs. |
| Structural candidate | Which proposed structure does a claim concern? | Request, run or import, sample, occurrence maps, coordinate identity, chemical scope and parentage. |
| Qualification | What was demonstrated for this combination? | Reading, running, molecular fidelity, numerical agreement and predictive validation have distinct evidence. |

A **profile** is the documented intersection of task, method, implementation
or readable format, route, supported molecular representation and limits.
A family can have several profiles. Store facts with their origin, such as
caller declaration, provider statement, inspected artifact or observed
execution. Distinguish `unknown`, `not_applicable`, `withheld` and
`conflicting`. Do not choose between incompatible source statements
merely to fill a required field.

## Examples from the first receiving cases

| Evidence in hand | What can be stated | What stays open |
| --- | --- | --- |
| [Deposited AF-P52270-F1 v6](evidence/README.md) | Database model, fragment, entry revision, geometry and separately pinned confidence observations. | Version 6 identifies a deposited revision. It does not identify a sixth architecture, the original runtime or a recoverable checkpoint. |
| [Boltz archive profile](boltz.md) exercised by a synthetic fixture | Which layout and associations the tested reader can check. | Whether the engine can run locally and whether the reader correctly interprets an original provider export. |
| [AlphaFold 3 export](alphafold.md) with a highest-ranked copy | Which native sample a verified alias points to, if source evidence permits. | A second locator is insufficient evidence of another sample. A top-level file alone leaves the sample inventory unknown. |
| A comparative model with a template and alignment record | Which reference regions contributed to a particular proposal. | Template agreement alone cannot establish accuracy on held-out observations. |
| An external coordinate file with no documented method | Its inspected representation, original bytes and identified observation scope. | Architecture, native confidence and execution history can remain unknown while geometric assessment is still possible. |

For interchange, compare the external declarations for
[ModelCIF models](https://mmcif.wwpdb.org/dictionaries/mmcif_ma.dic/Categories/ma_model_list.html),
[model groups](https://mmcif.wwpdb.org/dictionaries/mmcif_ma.dic/Categories/ma_model_group.html)
and [quality measures](https://mmcif.wwpdb.org/dictionaries/mmcif_ma.dic/Categories/ma_qa_metric.html).
Preserve their identifiers in their source namespace. A group of models
in a file does not establish statistical independence or an equilibrium
interpretation.

## What changes the comparison?

| Change | Retain | Recheck |
| --- | --- | --- |
| Same bytes moved to a new location | Model identity and verified digest | Resolution, authorization and new read receipt |
| Parser fixes a reversed axis | Original artifacts and historical reading | Interpretations and assessments consuming the affected field |
| Code revision changes, weights unchanged | Parameter-set identity | Implementation identity, numerical parity, affected qualifications |
| Same executable, different weights | Implementation identity | Method profile, execution identity and claims using learned outputs |
| Different evidence supplied to the same predictor | Target identity if it truly agrees | Effective request, information budget, selection and comparability |
| One candidate reused by two projects | Source candidate and geometry | Project roles, permitted use and interpretation |
| Same inputs, independent invocation | Request equivalence when established | Run, attempts, output identities and dependence assumptions |

A single hash cannot answer these questions. A [catalogue lookup](model_catalogue.md) should
display the actual evidence behind each capability and a reason when
the requested combination is unavailable. See [engine integration](engine_integration.md)
for checks at execution time and [collections](collective_analysis.md)
for the consequences of related methods.
