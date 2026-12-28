# Ownership and collaboration

[Guide](README.md) · Proposed interfaces, subject to central review

## How a specialist would use ModelMT

A scientist could ask ModelMT directly what a particular AI model
produced. A domain operation could use the same public tool, specify
the relevant molecular identities and interpret the returned evidence.
For each proposed integration, name the operation, its implementation
owner and the specialist responsible for evaluating its scientific use.

For example, PeptideMT might ask BindingMT to evaluate an association
involving a supplied peptide. BindingMT would declare the participants
and could delegate a supported joint prediction to ModelMT. ModelMT
would use MolSysMT to obtain molecular views and checked correspondence.
PeptideMT could inspect the resulting candidate by reference without
requesting a second prediction. A peptide operation that only needs
a model representation could use ModelMT directly.

This direction keeps ModelMT independent of its consumers. It also lets
each specialist retain other implementations. Where an owner already
provides the required operation, use its public result or an explicit
exchange of saved evidence. A move of implementation requires agreement
and compatibility checks. See the [review of existing tools](scope_review.md).

## Decisions and exchanged evidence

| Owner | Scientific or technical responsibility | What crosses the boundary |
| --- | --- | --- |
| ModelMT | Access to selected molecular AI models, faithful interpretation of native outputs, comparisons between methods and independent structural assessment. | Supported task and model revision, effective inputs, typed outputs, mappings, limitations, failures and evidence for each comparison. |
| MolSysMT | Molecular representation, form conversion, editing, correspondence, chemical state, general measurements and local reconstruction. | A molecular system, explicit indices, units, maps and primitive measurements. |
| BindingMT | Complex prediction as an association study, docking, partner roles, poses, interfaces and binding endpoints. | Declared partner occurrences, mapped joint candidates and native scores with their original scope. BindingMT verifies partners and interprets binding. |
| ProteinMT | Protein characterization, family, function, variants, biophysical properties and design. | A protein or variant, any learned representation and the exact inputs behind each output. ProteinMT assesses biological meaning. See [MolSysSuite #145](https://git.uibcdf.org/MolI/MolSysSuite/issues/145). |
| PeptideMT | Peptide design, functional assessment and selection, including target-directed cases without a functional filter. | Each input occurrence, its context, provider view, native outputs and missing results. PeptideMT retains the design brief and selection rule. |
| ViableMT | Developability, liabilities and the relevance of predictions to an assay. | Evaluated chemical state, model and original property values for a small molecule. ViableMT selects endpoints and records findings. |
| LandscapeMT | Ensemble interpretation, populations, free energies and kinetics. | Samples with their generation conditions and dependencies. Ranks do not assign statistical weights. |
| TopoMT, PharmacophoreMT, AlloMT | Cavities, pharmacophores and allosteric interpretation in their respective domains. | An identified molecular projection and mapped evidence, including missing coverage. |
| MolSysViewer and MolSysSketcher | Interactive 3D and 2D views respectively. | Identified samples and scoped annotations with units and uncovered regions. |

## Where ModelMT fits in MolI

The [platform responsibility map](https://git.uibcdf.org/MolI/MolI/src/commit/9217ea61859e09933fef5cfecada3c5c9fe6904d/devguide/governance/component_responsibilities.md)
and [MolSysSuite registry](https://git.uibcdf.org/MolI/MolSysSuite/src/commit/20166aa343637df56fb214ebada4d941edb8f626/suite.toml)
describe the surrounding system. The suite admitted both
[ModelMT](https://git.uibcdf.org/MolI/MolSysSuite/src/commit/934d3b2ef2c6f9b91b2a41e992d417c671a1f390/devguide/rollouts/component_admissions_20261227.md#modelmt)
and [ProteinMT](https://git.uibcdf.org/MolI/MolSysSuite/src/commit/934d3b2ef2c6f9b91b2a41e992d417c671a1f390/devguide/rollouts/component_admissions_20261227.md#proteinmt).
The first ModelMT delivery covers reading a single-chain archive and
independent structural assessment. The wider interactions remain proposals.

| Owner | Responsibility | What ModelMT would exchange |
| --- | --- | --- |
| Sabueso | Discovery, versioned database retrieval and external assertions. | Source record, model version, accession or fragment where available, artifacts and digests. |
| Praxis | Reusable Capabilities, Protocols, method applicability and implementation selection. | An explicit method request, the resolved model and evidence of what the implementation actually did. |
| Recorda | Optional observation of executed operations. | References, effective scope, outcomes and links to evidence. |
| Ackredit | Optional scientific attribution. | Credit for the method, software, model assets and data actually used. |
| Nextia | Investigation history and the reasons a scientist accepted or rejected a hypothesis. | Versioned claims, alternatives and decisions. |
| MolSys-AI | Assistance with understanding and operating MolSysSuite. | Descriptions of available operations and inspectable results. |
| Moli | Optional reasoning across a MolI investigation. | The same public operations and evidence available to a direct caller. |

An integration can identify required model assets and verify supplied
files. Storage providers retain custody and access controls. Site
infrastructure owns resource admission and scheduling. Opening a saved
result must never initiate a download, submission or new inference.

## One provider, two interpretations

In a joint calculation the direct ModelMT user should be able to inspect
the structural output. BindingMT could offer its own domain operation that
declares roles, delegates once to ModelMT and receives a candidate with
copy maps. It can then compare poses, interfaces or partner hypotheses.
A ModelMT assessment of the same candidate can ask how well particular
coordinates agree with references. Both results should cite the same
candidate and preserve shared evidence. Counting the same provider score
in both analyses does not constitute replication.

A native affinity file may accompany coordinates. Retain its source and
association with the run. Do not broadcast a request-level value to every
candidate. BindingMT owns task applicability and any interpretation as
affinity. A BindingMT measurement needed for assessment can be supplied as
an identified result with its participant maps. This keeps dependencies
one-way.

## Open decision on single-chain prediction

The [ProteinMT responsibility map](https://git.uibcdf.org/MolI/proteinmt/src/commit/0b56c8602e88171e16e6b5d0641393984a907cf4/devguide/boundaries.md)
directs prediction for a supplied monomer to MolSysMT, following the
proposal in [MolSysMT #755](https://git.uibcdf.org/MolI/molsysmt/issues/755).
The suite decision assigns provider implementations, evidence and method
validation to ModelMT. The remaining question is how the proposed
monomer operation would use that implementation.

The experimental reader `molsysmt.build.load_structure_prediction`
already exists. Keep its contract and reuse it for the archives it
supports under either decision. Molecular correspondence, conversion
and local repair stay in MolSysMT.

For [MolSysSuite #146](https://git.uibcdf.org/MolI/MolSysSuite/issues/146),
compare a single-chain request with a joint request to the same provider.
Keep one implementation for each supported technology. Check which
model selections, input checks and native outputs the two requests can
share. BindingMT defines the association question and interprets the
partners. MolSysMT retains molecular conversion.
Record one owner per operation and reconcile the decision with
[ProteinMT's review](https://git.uibcdf.org/MolI/MolSysSuite/issues/145)
before relying on a new entry point.

## Other receiving cases

[BindingMT #55](https://git.uibcdf.org/MolI/bindingmt/issues/55) provides a
second receiving question. [Praxis #25](https://git.uibcdf.org/MolI/praxis/issues/25)
motivates evidence for known monomers. [MolI #16](https://git.uibcdf.org/MolI/MolI/issues/16)
covers the platform discussion. Potential consumers are design inputs.
A consumer becomes verified only after a recorded test against its own
public API. See [molecular interchange](molecular_interchange.md).
