# Technology inventory and selection

[Guide](README.md) · [Experimental model catalogue](model_catalogue.md) · Review updated 29 December 2026

Use the [taxonomy](model_taxonomy.md) to distinguish scientific methods,
software implementations, model parameters and structural candidates.
This is a selection of questions to investigate. The [suite survey](https://git.uibcdf.org/MolI/molsysmt/src/commit/121648d181db81272a26846f0fabf99bb18ee77d/devguide/scientific_models/README.md)
contains a broader inventory and its sources. A technology appearing here
does not establish a dependency, license decision, supported version or
performance ranking. No engine has been qualified in ModelMT.

## Where the priorities come from

[ModelMT #1](https://git.uibcdf.org/MolI/modelmt/issues/1) asks for saved
results from two technology families. [MolSysSuite #146](https://git.uibcdf.org/MolI/MolSysSuite/issues/146)
names **Boltz and AlphaFold** in the proposed architecture. Review those
two first. Keep three decisions separate.

| Question | Starting evidence | Still open |
| --- | --- | --- |
| Can we reopen a Boltz-2 prediction? | [MolSysMT #755](https://git.uibcdf.org/MolI/molsysmt/issues/755) reports a single-chain archive reader and synthetic controls. | Receive a provider-produced archive with independent provenance. The proposed local predictor and its owner need separate review. |
| Can we interpret another family's output? | The [AlphaFold DB reader](alphafold.md#alphafold-db-receiving-case) verifies the three files from the [original study](evidence/README.md). | Verify an [original export](alphafold.md#alphafold-3-receiving-design) separately. Database version 6 says nothing about the producing checkpoint. |
| Could another component reuse the same operation? | [BindingMT #55](https://git.uibcdf.org/MolI/bindingmt/issues/55) preserves a proposal for Boltz-2 with multiple declared partners. | Agree on the [division of responsibilities](boundaries.md#open-decision-on-single-chain-prediction) and test the consumer's own checks. A single-chain report cannot settle this. |

The [Tamarind Bio inventory](tamarind_inventory.md) preserves eight tool
or variant names in one article and eleven production labels in another,
plus related names. Counts describe those sources. Labels can overlap,
refer to a workflow or leave the release unspecified.

## Peptide binder studies

The [inventory of molecular AI methods and tools](peptide_binder_inventory.md)
groups 35 entries by the results they report. It includes the original
PeptideMT request below and 20 additional records. Use it to distinguish
a peptide proposal, a retrieved record, an interaction prediction and
a structural candidate. Each row links a primary source and asks what
a reviewer could check in a saved result. See the [limits of the current
profiles](peptide_binder_inventory.md#what-modelmt-can-verify-today).

## Methods requested by PeptideMT

The [15 method records](peptidemt_inventory.md) answer
[ModelMT #12](https://git.uibcdf.org/MolI/modelmt/issues/12). ModelMT
maintains the method references and catalogue decisions. PeptideMT
interprets the peptide evidence. Each record links its primary source
and identifies the evidence still needed for a particular operation.

| Decision | Methods |
| --- | --- |
| Retain the three existing profiles | [Boltz-2](peptidemt_inventory.md#boltz-2) |
| Defer until a specific operation has evidence | [AlphaFold 3](peptidemt_inventory.md#alphafold-3), [BoltzGen](peptidemt_inventory.md#boltzgen), [CAMP](peptidemt_inventory.md#camp), [DiffPepBuilder](peptidemt_inventory.md#diffpepbuilder), [PepFlow (Li et al., ICML 2024)](peptidemt_inventory.md#pepflow), [PepGLAD](peptidemt_inventory.md#pepglad), [PepMLM](peptidemt_inventory.md#pepmlm), [Peptriever](peptidemt_inventory.md#peptriever), [ProteinMPNN](peptidemt_inventory.md#proteinmpnn), [RFdiffusion](peptidemt_inventory.md#rfdiffusion) |
| Keep the workflow as provenance | [BindCraft](peptidemt_inventory.md#bindcraft), [EvoBind2](peptidemt_inventory.md#evobind2), [PepPrCLIP](peptidemt_inventory.md#pepprclip), [RFpeptides](peptidemt_inventory.md#rfpeptides) |

## Structural priorities from 15 December

| Priority | Technology | What it would teach us | Decision before inclusion |
| --- | --- | --- | --- |
| First archive and possible first runtime | [Boltz-2](boltz.md) | Whether a monomer and a declared complex can share output handling. | Verify original outputs, positional maps, optional matrix semantics, local-only execution and runtime compatibility. |
| Independent archive family | [AlphaFold](alphafold.md) | Whether a database record, an export and a run can remain distinct while producing comparable molecular views. | Check sample aliases, token versus atom axes, repeated partners and available evidence. |
| Alternative single-sequence comparison | [ESMFold family](https://github.com/Biohub/esm) | Whether a method with different conditioning can be assessed on the same target without conflating assumptions. | Review precise release, model, input evidence, local feasibility and coverage separately. |
| Heterogeneous data challenge | [Mol-1](https://github.com/molence/Mol-1/blob/main/docs/output_format.md) | Exercise multiple score scales, missing dense outputs and atom-to-token maps. | Require an original example with traceable chemistry, units, mappings and independently verified output fields. |
| Independent structural method | [RoseTTAFold3 and Foundry](https://github.com/RosettaCommons/foundry) | Separate method identity from model distribution, preprocessing and runtime. | Review a structural result from supplied identities. A design application has a different owner. |
| Alternative implementation | [OpenFold3](https://github.com/aqlaboratory/openfold-3), [ColabFold](https://github.com/sokrypton/ColabFold) | Test distinctions between model family, weights, search path and implementation. | Require results attributable to the actual route and independent review of any remote access. |
| Non-neural models | Comparative models and manually repaired structures | Demonstrate independent assessment without learned confidence. | Start with imported structures, declared parentage and matched reference coverage. |

## Cases for the wider proposal

These are proposed **comparisons of saved evidence** for the
[scope review](scope_review.md#the-next-review-exercise). Existing owners
keep their implementations. A reference here gives ModelMT no execution
route. Prefer the existing record or an explicitly invented counterpart.

| Case | Where the name comes from | What to test in ModelMT | Who interprets it |
| --- | --- | --- | --- |
| ESM-2 and ProtT5 | [MolSysMT representation survey](https://git.uibcdf.org/MolI/molsysmt/src/commit/942c8483cfcd63ad5dc864c6caf76323359f27c1/devguide/scientific_models/protein.md#language-models-and-representations) | Can a vector be traced to its layer, input view, covered positions and reduction? Keep ESMFold structure profiles separate. | A direct caller or ProteinMT. |
| DeepFRI | [Two results for 1S3P](scope_review.md#proteins) and [MolSysSuite #145](https://git.uibcdf.org/MolI/MolSysSuite/issues/145) | Can a correction to contacts flag only the outputs that used them, even when identifiers and terms coincide? | ProteinMT for functional claims. |
| LightCPPgen and PerseuCPP | [PeptideMT saved assessments](https://git.uibcdf.org/MolI/peptidemt/src/commit/f2a0d160b8c7d7b42e03df7ce2535a23f46eab28/docs/content/user/common_assessments.md) | Can two records refer to the same peptide while keeping separate input views, native fields and unavailable values? | PeptideMT for assessment and selection. |
| ADMET-AI | [ViableMT experimental profile](https://git.uibcdf.org/MolI/viablemt/src/commit/2138441eac76d0208d05c05ae90b7e551b7af562/devguide/M6_ADMET_AI.md) | Preserve the batch occurrence and all 41 native outputs. Distinguish the eight tasks interpreted by ViableMT. | ViableMT for small-molecule findings. |
| RFD4-like result, later a BioEmu-like collection | [MolI #16](https://git.uibcdf.org/MolI/MolI/issues/16) requests contrasting offline examples. | Distinguish a proposed identity from two structures of it. Preserve sample ancestry independently of a claim about a population. | PeptideMT or ProteinMT for a proposed identity in its domain, LandscapeMT for populations. |

The [four-case comparison](evidence/model_cases.md) exercises saved
ViableMT profiles for four occurrences per device. ViableMT's separate
[batch test](https://git.uibcdf.org/MolI/viablemt/src/commit/2138441eac76d0208d05c05ae90b7e551b7af562/tests/test_admet_profile.py)
already distinguishes one load, two provider calls and three input
occurrences using a substitute. This gives us an independent counting
check alongside the [structural retry](architecture_cases.md#changing-the-weights).
The broader [PeptideMT catalogue](https://git.uibcdf.org/MolI/peptidemt/src/commit/f2a0d160b8c7d7b42e03df7ce2535a23f46eab28/devguide/scientific_resources/README.md)
and the suite survey remain the references for additional candidates.

## Adjacent technologies

- The [BioEmu2 review](bioemu.md) proposes that ModelMT preserve sample
  identity and file provenance. LandscapeMT would interpret distributions
  and time. A saved export and independent associations remain outstanding.
- [PATCHR](https://github.com/DeepFoldProtein/patchr) already serves a local
  reconstruction question in MolSysMT. A conditional repair and a full-chain
  prediction use different evidence.
- Sequence design, inverse folding and protein or peptide function prediction
  have separate scientific owners. A single upstream distribution can serve
  several owners without assigning its full scope to one component.
- [AtomWorks](https://rosettacommons.github.io/atomworks/latest/),
  [Foundry](https://github.com/RosettaCommons/foundry) and
  [Chaperone](https://github.com/RosettaCommons/chaperone) provide points
  of comparison for representation, distribution and execution. See the
  [engineering review](https://git.uibcdf.org/MolI/molsysmt/src/commit/121648d181db81272a26846f0fabf99bb18ee77d/devguide/scientific_models/architecture_review.md).
  Reuse an adapter only after measuring overlap and checking evidence loss.

## Updating an entry

Record the review date, exact source, implemented task, runtime and model
identifiers, permitted uses under review, access path, evidence level,
consumer, failure example and next decision. Distinguish documentation
review, saved-file receiving, local execution and independent validation.
Retain replaced decisions with their reasons. Revisit priorities when a
new consumer demonstrates a gap. Avoid an empty technology module for
each candidate on this list.
