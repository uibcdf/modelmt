# Peptide and protein methods requested by PeptideMT

[Method index](engine_inventory.md#methods-requested-by-peptidemt) · [ModelMT #12](https://git.uibcdf.org/MolI/modelmt/issues/12) · Reviewed 28 December 2026

ModelMT maintains these **15 method records** and the corresponding
catalogue decisions. Only **Boltz-2** has [experimental profiles](model_catalogue.md#browse-and-select-a-profile)
among them. None of the 15 can run through ModelMT. PeptideMT maintains
its own resource cards and owns peptide interpretation and selection.
The [component boundaries](boundaries.md)
also place protein interpretation with ProteinMT and association claims
with BindingMT.

- [One method has three profiles](#existing-profiles) covering an archive
  format and two software distributions.
- [Ten methods await evidence](#methods-awaiting-evidence) for a
  specific operation.
- [Four workflow names](#workflow-records) help trace the origin of a
  result. The complete workflows remain outside the current catalogue.

For the wider literature, see the [peptide binder inventory](peptide_binder_inventory.md)
under [ModelMT #14](https://git.uibcdf.org/MolI/modelmt/issues/14). It
includes these 15 decisions and 20 additional records. The decisions
below retain the scope of the original request.

## What the records establish

The [PeptideMT index at f2a0d16](https://git.uibcdf.org/MolI/peptidemt/src/commit/f2a0d160b8c7d7b42e03df7ce2535a23f46eab28/devguide/scientific_resources/tools/README.md)
covers 13 names. The request adds CAMP and Peptriever. Each entry links
the primary publication. The linked PeptideMT records identify the source
snapshots that PeptideMT reviewed. A snapshot is a bibliographic reference.
Attributing a particular file to that revision requires separate evidence.

Unless an entry names a ModelMT check, **evidence is documentary only**.
For all 15 methods, the producing build, checkpoint and settings of any
particular run remain unknown. Permissions for code, weights, data,
services and redistribution each need verification for the intended use.
The rights to a paper, software and a particular output can differ.

To [revisit a decision](model_catalogue.md#adding-or-revising-an-integration),
identify the consumer and independently useful operation, pin the format
or software revision, and record a reproducible observation and its limits.
Reading a saved result, inspecting a distribution, running a model and
validating a scientific claim each require their own evidence.

For example, compare three model names through the public catalogue.

```python
import modelmt.experimental as mmt

for name in ("Boltz-2", "BoltzGen", "AlphaFold 3"):
    print(name, [profile.ref for profile in mmt.list_profiles(model=name)])
```

The first lookup returns the three references below. The other two
return no matches. The search reads the catalogue without checking
installed providers. A family query, `mmt.list_profiles(family="AlphaFold")`,
returns the profile for a [database record](#alphafold-3).

## Existing profiles

### Boltz-2

The [Boltz-2 preprint](https://doi.org/10.1101/2025.06.14.659707)
describes structural predictions and affinity estimates. The
[PeptideMT record](https://git.uibcdf.org/MolI/peptidemt/src/commit/f2a0d160b8c7d7b42e03df7ce2535a23f46eab28/devguide/scientific_resources/tools/boltz.md)
covers two generations. **Retain only these Boltz-2 profiles** from
[ModelMT #6](https://git.uibcdf.org/MolI/modelmt/issues/6).

| Profile | Observation | Limit |
| --- | --- | --- |
| `modelmt/boltz-2-archive@1` | [Synthetic readback](evidence/README.md#saved-sample-references) of a single-chain MolSysMT archive with coordinates and optional confidence fields | The archive leaves the producer unknown. |
| `modelmt/boltz-2-original@1` | [Wheel metadata](evidence/boltz_python.md#distribution-inspection) for `boltz` 2.2.1 | Describes the distribution. No prediction was checked. |
| `modelmt/boltz-2-community@1` | [CPU imports](evidence/boltz_python.md#isolated-cpu-checks) of `boltz-community` 2.16.2 in two test environments | Import success gives no evidence of model execution. |

ModelMT still needs an [original export](implementation_plan.md#check-an-original-boltz-export)
with independently recorded sample associations and permitted use.
The three observations cover neither joint prediction nor affinity.
[BindingMT #55](https://git.uibcdf.org/MolI/bindingmt/issues/55)
tracks the separate question of partners in a complex.

## Methods awaiting evidence

### AlphaFold 3

[Abramson et al. (2024)](https://doi.org/10.1038/s41586-024-07487-w)
describe predicted structures. The [PeptideMT record](https://git.uibcdf.org/MolI/peptidemt/src/commit/f2a0d160b8c7d7b42e03df7ce2535a23f46eab28/devguide/scientific_resources/tools/af3.md)
identifies one source revision. ModelMT's [AlphaFold DB observation](alphafold.md#alphafold-db-receiving-case)
concerns entry revision 6 with the label `AlphaFold Monomer v2.0 pipeline`.
**Defer** until ModelMT can check an [AlphaFold 3 export](alphafold.md#alphafold-3-receiving-design),
including whether the top-ranked copy duplicates a sample. Establish
whether the file came from a service or local software before reviewing terms.

### BoltzGen

The [BoltzGen preprint](https://doi.org/10.1101/2025.11.20.689494)
describes proposed molecular identities and structures. The
[Tamarind inventory](tamarind_inventory.md#protein-design-agent-article)
lists this method separately from [Boltz-2](#boltz-2). **Defer**
until ModelMT can distinguish the original proposal from a later
assessment of it. The
[PeptideMT record](https://git.uibcdf.org/MolI/peptidemt/src/commit/f2a0d160b8c7d7b42e03df7ce2535a23f46eab28/devguide/scientific_resources/tools/boltzgen.md)
flags separate software and asset terms for additional stages.

### CAMP

[Lei et al. (2021)](https://doi.org/10.1038/s41467-021-25772-4)
report two results, an interaction prediction for a pair and predictions
for individual peptide residues. The acronym here refers to that study.
**Defer** until ModelMT can associate both levels with the same recorded
pair and residue numbering. The distribution, parameter set and usage
terms are unresolved. PeptideMT interprets the peptide evidence.

### DiffPepBuilder

The [2024 journal article](https://doi.org/10.1021/acs.jcim.4c00975)
describes proposed peptide sequences and structures. The
[PeptideMT record](https://git.uibcdf.org/MolI/peptidemt/src/commit/f2a0d160b8c7d7b42e03df7ce2535a23f46eab28/devguide/scientific_resources/tools/diffpepbuilder.md)
also cites a preprint and a separate parameter deposit. DiffPepDock in
the same repository addresses a different task. **Defer** until
ModelMT can link a saved sequence to its own structural candidate.
Review code and deposit terms separately. A publication revision alone
cannot identify the files used.

### PepFlow

This entry means [Li et al., ICML 2024, PMLR 235](https://proceedings.mlr.press/v235/li24o.html).
It covers proposed peptide identities and structures. The
[other PepFlow study](https://doi.org/10.1038/s42256-024-00860-4)
addresses conformations of a given peptide. Keep their records separate.
**Defer** until ModelMT can distinguish supplied fields from predicted
fields in a saved result. The [PeptideMT record](https://git.uibcdf.org/MolI/peptidemt/src/commit/f2a0d160b8c7d7b42e03df7ce2535a23f46eab28/devguide/scientific_resources/tools/pepflow.md)
leaves checkpoint identity and data terms open.

### PepGLAD

[Kong et al., NeurIPS 2024](https://proceedings.neurips.cc/paper_files/paper/2024/hash/88ad9774ffcb7a272457e9396f793a07-Abstract-Conference.html)
describe peptide sequences and full-atom structures. The
[PeptideMT record](https://git.uibcdf.org/MolI/peptidemt/src/commit/f2a0d160b8c7d7b42e03df7ce2535a23f46eab28/devguide/scientific_resources/tools/pepglad.md)
cites a v1.0 parameter release and distinguishes later software.
**Defer** until ModelMT can verify the residue and atom correspondence
in a saved result for one identified version. Parameter and dataset
terms remain open.

### PepMLM

The [article published online in 2025](https://doi.org/10.1038/s41587-025-02761-2)
describes proposed peptide sequences. Sequence scores do not establish
a measured interaction. The [PeptideMT record](https://git.uibcdf.org/MolI/peptidemt/src/commit/f2a0d160b8c7d7b42e03df7ce2535a23f46eab28/devguide/scientific_resources/tools/pepmlm.md)
reports differing use statements for an earlier manuscript and the
650M model metadata. **Defer** until ModelMT can identify the exact
artifact, check the applicable terms and attribute a saved score to
the correct proposal.

The [follow-up review](pepmlm.md) distinguishes the publication, code
snapshot and model card. The [invented example](pepmlm.md#reproduce-the-example)
checks attribution while leaving the original decision in place.

### Peptriever

[Gurvich et al. (2024)](https://doi.org/10.1093/bioinformatics/btae303)
describe a ranked retrieval result. For [PeptideMT #23](https://git.uibcdf.org/MolI/peptidemt/issues/23),
the peptide is fixed and the returned items are proteins. **Defer**
until ModelMT can verify the search direction, collection revision,
coverage and returned ranks in a saved result. The software build,
index identity and reuse terms remain unresolved.

Consider an invented report for one peptide. Protein A ranks first
with no measurement. B lies outside the collection. C was in the
collection but absent from the returned list. Only D has a separate
negative assay record under the stated conditions. A rank, an omission
and an observation carry different evidence. PeptideMT owns the
interpretation of those records and the reverse lookup decision.

### ProteinMPNN

[Dauparas et al. (2022)](https://doi.org/10.1126/science.add2187)
describe proposed protein sequences associated with a structure.
The [PeptideMT record](https://git.uibcdf.org/MolI/peptidemt/src/commit/f2a0d160b8c7d7b42e03df7ce2535a23f46eab28/devguide/scientific_resources/tools/proteinmpnn.md)
lists several parameter variants. **Defer** until ModelMT can identify
the variant and match a saved sequence to its chains and positions.
Check terms for the chosen assets. ProteinMT owns protein interpretation.

### RFdiffusion

This entry covers the method in [Watson et al. (2023)](https://doi.org/10.1038/s41586-023-06415-8).
A proposed backbone and a later sequence assignment are distinct results.
Keep later generations and [RFpeptides](#rfpeptides) separate.
**Defer** until ModelMT can verify the provenance of a saved backbone
and the specific parameter variant. Check which files the notice in the
[PeptideMT record](https://git.uibcdf.org/MolI/peptidemt/src/commit/f2a0d160b8c7d7b42e03df7ce2535a23f46eab28/devguide/scientific_resources/tools/rfdiffusion.md)
covers. See also the [earlier inventory](tamarind_inventory.md#protein-design-agent-article).

## Workflow records

For these four names the decision concerns the **whole workflow**.
One name can cover several producers and outputs. A documented
component of a workflow can receive its own review if a consumer needs
to inspect it independently. This preserves [the link between a proposal
and its structures](architecture_cases.md#a-proposed-identity-with-two-structures).

### BindCraft

[Pacesa et al. (2025)](https://doi.org/10.1038/s41586-025-09429-6)
report proposed protein designs and their assessments. **Keep the
original workflow as provenance** because a single name hides the
sources of its scores. The [PeptideMT record](https://git.uibcdf.org/MolI/peptidemt/src/commit/f2a0d160b8c7d7b42e03df7ce2535a23f46eab28/devguide/scientific_resources/tools/bindcraft.md)
distinguishes BindCraft2 and flags separate terms for third-party
software and parameters. ProteinMT owns protein design decisions.
ModelMT would review an identified result from an individual stage.

### EvoBind2

[Li, Vlachos and Bryant (2025)](https://doi.org/10.1038/s42004-025-01601-3)
report proposed peptides and associated model evaluations. **Keep the
search history as provenance** because a proposal and an evaluation
of it can have different producers. The [PeptideMT record](https://git.uibcdf.org/MolI/peptidemt/src/commit/f2a0d160b8c7d7b42e03df7ce2535a23f46eab28/devguide/scientific_resources/tools/evobind2.md)
distinguishes protocol, software and parameter terms. PeptideMT owns
selection. ModelMT would review a separately attributable evaluation.

### PepPrCLIP

[Bhat et al. (2025)](https://doi.org/10.1126/sciadv.adr8638)
describe peptide proposals and their prioritization. **Keep the workflow
as provenance** because a rank applies to a particular candidate set
and scoring method. The [PeptideMT record](https://git.uibcdf.org/MolI/peptidemt/src/commit/f2a0d160b8c7d7b42e03df7ce2535a23f46eab28/devguide/scientific_resources/tools/pepprclip.md)
flags changes in source location and unresolved asset terms. PeptideMT
owns prioritization. ModelMT would review a saved score with an identified
producer and collection.

### RFpeptides

The [2025 paper](https://doi.org/10.1038/s41589-025-01929-w) concerns
macrocyclic peptide proposals and structural models. **Keep the protocol
as provenance** because a generic [RFdiffusion](#rfdiffusion) label
leaves the proposal and its subsequent assessments ambiguous.
The [PeptideMT record](https://git.uibcdf.org/MolI/peptidemt/src/commit/f2a0d160b8c7d7b42e03df7ce2535a23f46eab28/devguide/scientific_resources/tools/rfpeptides.md)
distinguishes the archived protocol from the evolving implementation.
Verify their respective revisions and terms separately. PeptideMT owns
the interpretation of the cyclic identity. ModelMT would review a
saved structure linked to that exact identity.
