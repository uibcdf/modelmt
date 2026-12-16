# Scientific charter

[Guide](README.md) · Proposed scope under [MolSysSuite #146](https://git.uibcdf.org/MolI/MolSysSuite/issues/146)

## Two independent scientific questions

**Generation.** Given specified molecular identities and declared evidence,
what structural hypotheses does a particular method produce? A user can
start with a supplied sequence without a database accession. A future
joint request can contain repeated participants. The result should preserve
every requested sample, the inputs the method actually used, the native
evidence and the parts of the request it could not represent.

**Assessment.** Given one or more structural models, which regions or
relationships are supported by observations, consistency checks or
agreement with other models? What remains uncertain? A user can bring a
comparative model, a repaired structure, several poses or an experimental
model without a predictor confidence file. An assessment has its own scope,
method, inputs and identity.

These questions meet when a scientist wants to understand differences
among candidates. They separate when an archived prediction is reopened
years later, a reference changes, or a model from an unrelated method
needs evaluation. The original result should survive all three events.

## A test of usefulness for MolI

A researcher should be able to ask which structural conclusions survive
a new reference or a different method, inspect the conflicting observations
and find the results affected by an earlier mistake. Treat support for
local structure, relative placement and molecular plausibility separately.
The [design review](design_review.md) explains the implications for the
first delivery. The [investigation example](moli_integration.md) follows
a changed observation across component boundaries.

## Why a component

A molecular system can faithfully represent the observable atoms and
coordinates of one sample. A prediction can also contain failed attempts,
alternative tokenizations, a distribution of errors over ordered pairs,
a ranking computed over other candidates and unresolved links to source
evidence. Two assessments of one model can disagree while referring to
exactly the same coordinates. The [reference experiment](evidence/README.md)
provides a measured instance.

A file reader alone would justify a smaller change in MolSysMT. ModelMT earns
a distinct role if users can independently generate, inspect, compare and
reassess models through one tested treatment of candidate identity, axes,
coverage and uncertainty. The [original architecture review](https://git.uibcdf.org/MolI/molsysmt/src/commit/121648d181db81272a26846f0fabf99bb18ee77d/devguide/scientific_models/architecture_review.md#structural-prediction-and-assessment)
compares that option with distributed readers and assessment alone.

The [scientific vision](scientific_vision.md) proposes what a mature
component should enable. See [modelling tasks](modelling_tasks.md) for
scientific inputs and tests beyond a single chain, and [collective
analysis](collective_analysis.md) for alternatives across methods.

## Scope by maturity

| Horizon | Intended work | Evidence needed |
| --- | --- | --- |
| First | Reopen previously generated structural candidates. Evaluate a model against more than one observation. | Independent files, correspondence checks, sensitivity to a reference and a reproducible failure case. |
| Next | Predict a complete chain of supplied identity. Expose native capabilities through a specialist module and shared semantics through a common API. | Actual provider output, resource and input controls, reproducible readback, independent reference comparisons. |
| Extension | Joint structural modelling of specified participants, local and interdomain confidence, assemblies and alternative hypotheses. | Explicit copy mapping, evidence on both partner axes and independent receiving in BindingMT. |
| Research | Comparative methods, partial observations, nucleic acids, heterogeneous assemblies, calibrated error estimates and comparative benchmarks. | Separate profiles for chemistry, units, representation, method applicability and validation. |

A structural hypothesis can come from a learned or classical method.
Adding a method requires a concrete use and validation plan. General-purpose
foundation model hosting, sequence generation, training infrastructure and
study-level admission policies lie outside this charter. A learned feature
used for a structure prediction may be retained as input evidence. Predicting
function from that feature belongs with the relevant specialist.

## Counterexamples

- If a user supplies a known structure and asks to fill one gap while
  preserving observed atoms, use MolSysMT's reconstruction operations.
- A provider score for a complex does not establish biological assembly,
  binding affinity, functional activity or equilibrium occupancy.
- A ligand, modified group or chain that an engine cannot represent must
  remain visible as an unsupported part of the request. Dropping it would
  create a different scientific question.
- The absence of an experimental reference still permits checks of
  consistency and agreement. A claim of accuracy needs a specified estimator
  or a suitable observation and an explicit scope.

See [responsibilities](boundaries.md), [scientific operations](operations.md)
and [the proposed milestones](roadmap.md).
