# Ownership and collaboration

[Guide](README.md) · Proposed interfaces, subject to central review

## Decisions and exchanged evidence

| Owner | Scientific or technical responsibility | What crosses the boundary |
| --- | --- | --- |
| ModelMT | Generate and assess structural hypotheses for supplied identities. Maintain specialist implementations and evidence semantics. | A traceable candidate, its native outputs, a molecular projection or a separate assessment. |
| MolSysMT | Molecular representation, form conversion, editing, correspondence, chemical state, general measurements and local reconstruction. | A molecular system, explicit indices, units, maps and primitive measurements. |
| BindingMT | Complex prediction as an association study, docking, participant roles, poses, interface metrics, binding interpretation and affinity. | A declared set of partners and occurrences. ModelMT can execute a joint predictor once. BindingMT checks the mapped partners and interprets the complex. |
| ProteinMT | Proposed owner of protein identity proposals, family, function, variants and biophysical property inference. | A supplied identity or variant and references to the structural evidence actually used. See [scope review](https://git.uibcdf.org/MolI/MolSysSuite/issues/145). |
| PeptideMT | Peptide design, including binders against a target with or without a functional filter, and peptide functional prediction. | A selected peptide identity and its structural evidence. The design brief stays with PeptideMT. |
| LandscapeMT | Ensemble interpretation, populations, free energies and kinetics. | Samples with their generation conditions and dependencies. Ranks do not assign statistical weights. |
| TopoMT, PharmacophoreMT, AlloMT, ViableMT | Cavities, pharmacophores, allosteric interpretation and developability in their respective domains. | An identified molecular projection and mapped evidence, including missing coverage. |
| Sabueso | Discovery, versioned database retrieval and external assertions. | Source record, model version, accession or fragment where available, artifacts and digests. |
| MolSysViewer | Visual interaction and rendering. | Identified samples and scoped overlays with units and uncovered regions. |
| Praxis | Reusable methods, eligibility, protocol choices and study acceptance. | Explicit method requests and scientific results. Preserve the review decision separately. |
| Recorda | Optional observation of executed operations. | References, effective scope, outcomes and links to evidence. |
| Nextia | Investigation history and the reasons a scientist accepted or rejected a hypothesis. | Versioned claims, alternatives and decisions. |
| MolSys-AI and Moli | Assisted use of the suite and platform. | Public operations available equally to direct callers. |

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

## Transition from earlier proposals

[MolSysMT #755](https://git.uibcdf.org/MolI/molsysmt/issues/755) includes an
experimental single-chain reader. Retain its existing public contract while
comparing the proposed richer result. The previous single-chain inference
proposal and the proposed split here require an explicit owner decision.
No additional inference entry point in MolSysMT is assumed.

[BindingMT #55](https://git.uibcdf.org/MolI/bindingmt/issues/55) provides a
second receiving question. [Praxis #25](https://git.uibcdf.org/MolI/praxis/issues/25)
motivates evidence for known monomers. [MolI #16](https://git.uibcdf.org/MolI/MolI/issues/16)
covers the platform discussion. Potential consumers are design inputs.
A consumer becomes verified only after a recorded test against its own
public API. See [molecular interchange](molecular_interchange.md).
