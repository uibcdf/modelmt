# Scientific charter

[Guide](README.md) · Proposed mission · 27 December 2026

## Mission

**ModelMT (Model Multi-Toolkit)** would give scientists and MolSysSuite
components a common way to work with AI models for proteins, peptides,
small molecules and their complexes. A scientist should be able to use a
model directly. A specialist such as PeptideMT, BindingMT or
ProteinMT should be able to call the same operation and build its own
analysis on the result.

An **AI model** uses learned parameters to perform a task. A **structural
model** describes molecular matter and can come from many methods. Some
AI models return structures. Others return representations, scores,
proposed identities or several kinds of output together. Each output
needs a definition, an identifiable subject and evidence for its use.
The [taxonomy](model_taxonomy.md) separates method, implementation,
parameters, execution and result.

## Working with a molecular AI model

| A scientist asks | ModelMT would provide for a supported task |
| --- | --- |
| Can this model answer my question about this molecule? | The supported inputs, outputs, chemical representations and limits of a specific version. Describe separately what can be read, run and scientifically evaluated. |
| What would the model actually see? | A comparison of the supplied and effective inputs, including preprocessing, omitted information, defaults and unsupported conditions. |
| Can I use this implementation here? | Explicit selection of an implementation and access route, checks of the required weights, data and computing resources, and an account of any unresolved requirements. |
| What happened to every input? | Execution or import through a verified route, preserving native results, failures, unknowns and their links to input occurrences. |
| Can I check or reuse the answer? | Offline inspection, mappings, coverage and comparisons on a stated common scope. Explain when a change of model, input or reference changes the question. |

For example, installing a new checkpoint leaves the previous results
tied to their original weights. A scientist should be able to inspect
both revisions, tell which one each run used and request a new comparison.
For an imported result whose checkpoint is unknown, preserve that gap.
The current installation cannot fill it.

ModelMT would be accountable for the fidelity of the operations it
supplies. A domain specialist defines the scientific use of the result.
For example, a model may return one vector for each sequence position.
ModelMT should be able to explain which positions contributed, which
model produced the vectors and how they were summarized. ProteinMT would
justify any claim about function derived from them.

The [scope review](scope_review.md) compares this proposal with existing
tools and the distributed approach in [MolI #16](https://git.uibcdf.org/MolI/MolI/issues/16).
The original [ModelMT review](https://git.uibcdf.org/MolI/modelmt/issues/1)
and [suite proposal](https://git.uibcdf.org/MolI/MolSysSuite/issues/146)
cover structural prediction and assessment. The broader mission awaits
review alongside that first application.

## Structural prediction and independent assessment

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

## Why a scientific component

A molecular system can faithfully represent the observable atoms and
coordinates of one sample. A prediction can also contain failed attempts,
alternative tokenizations, a distribution of errors over ordered pairs,
a ranking computed over other candidates and unresolved links to source
evidence. Two assessments of one model can disagree while referring to
exactly the same coordinates. The [reference experiment](evidence/README.md)
provides a measured instance.

The scientific contribution to test is whether users can distinguish
a change in the molecule, a change in what the model saw and a change
in how an output was assessed. When a provider changes, another component
should be able to verify which comparisons still hold. A format
conversion alone belongs in MolSysMT. The [original architecture review](https://git.uibcdf.org/MolI/molsysmt/src/commit/121648d181db81272a26846f0fabf99bb18ee77d/devguide/scientific_models/architecture_review.md#structural-prediction-and-assessment)
explains the structural case.

The [scientific vision](scientific_vision.md) proposes what a mature
component should enable. See [modelling tasks](modelling_tasks.md) for
scientific inputs and tests beyond a single chain, and [collective
analysis](collective_analysis.md) for alternatives across methods.

## Proposed structural milestones

| Horizon | Intended work | Evidence needed |
| --- | --- | --- |
| First | Reopen saved candidates and independently assess a supplied structure. | Verified files, correspondence checks and a case where local and relative geometry disagree. |
| Comparison | Change the reference or provider. Share a saved joint prediction with BindingMT. | Common coverage, explicit copy maps, directional measurements and an independent consumer check. |
| Local inference | Predict a complete chain of supplied identity through a qualified implementation. | Actual provider output, resource and input controls, reproducible readback and separate accuracy evaluation. |
| Research | Comparative methods, partial observations, nucleic acids, heterogeneous assemblies, calibrated error estimates and comparative benchmarks. | Separate profiles for chemistry, units, representation, method applicability and validation. |

A structural hypothesis can come from a learned or classical method.
Other uses, including learned representations, property predictions and
generative models, need separate [scientific cases](scientific_vision.md).
For a generative model, the specialist owns the design objective,
constraints and assessment of proposed identities. ModelMT could expose
an agreed operation and preserve its original outputs and ancestry.
Training infrastructure, general model hosting, resource scheduling and
study-level acceptance lie outside this proposal.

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

See the [open decision on the first predictor](boundaries.md#open-decision-on-single-chain-prediction),
[scientific operations](operations.md) and [proposed milestones](roadmap.md).
