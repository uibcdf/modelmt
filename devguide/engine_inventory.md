# Technology inventory and selection

[Guide](README.md) · Review of priorities on 15 December 2026

Use the [taxonomy](model_taxonomy.md) to distinguish scientific methods,
software implementations, model parameters and structural candidates.
This is a selection of questions to investigate. The [suite survey](https://git.uibcdf.org/MolI/molsysmt/src/commit/121648d181db81272a26846f0fabf99bb18ee77d/devguide/scientific_models/README.md)
contains a broader inventory and its sources. A technology appearing here
does not establish a dependency, license decision, supported version or
performance ranking. No engine has been qualified in ModelMT.

The [Tamarind Bio inventory](tamarind_inventory.md) covers both articles,
including technologies outside the first priorities below. Each entry
identifies a question for ModelMT or an exchange with another component.

| Priority | Technology | What it would teach us | Decision before inclusion |
| --- | --- | --- | --- |
| First archive and possible first runtime | [Boltz-2](boltz.md) | Whether a monomer and a declared complex can share output handling. | Verify original outputs, positional maps, optional matrix semantics, local-only execution and runtime compatibility. |
| Independent archive family | [AlphaFold](alphafold.md) | Whether a database record, an export and a run can remain distinct while producing comparable molecular views. | Check sample aliases, token versus atom axes, repeated partners and available evidence. |
| Alternative single-sequence comparison | [ESMFold family](https://github.com/Biohub/esm) | Whether a method with different conditioning can be assessed on the same target without conflating assumptions. | Review precise release, model, input evidence, local feasibility and coverage separately. |
| Heterogeneous data challenge | [Mol-1](https://github.com/molence/Mol-1/blob/main/docs/output_format.md) | Exercise multiple score scales, missing dense outputs and atom-to-token maps. | Require an original example with traceable chemistry, units, mappings and independently verified output fields. |
| Independent structural method | [RoseTTAFold3 and Foundry](https://github.com/RosettaCommons/foundry) | Separate method identity from model distribution, preprocessing and runtime. | Review a structural result from supplied identities. A design application has a different owner. |
| Alternative implementation | [OpenFold3](https://github.com/aqlaboratory/openfold-3), [ColabFold](https://github.com/sokrypton/ColabFold) | Test distinctions between model family, weights, search path and implementation. | Require results attributable to the actual route and independent review of any remote access. |
| Non-neural models | Comparative models and manually repaired structures | Demonstrate independent assessment without learned confidence. | Start with imported structures, declared parentage and matched reference coverage. |

## Adjacent technologies

- [BioEmu2](https://github.com/microsoft/bioemu2) belongs in the LandscapeMT
  discussion when the scientific product is a distribution. ModelMT could
  assess a supplied individual structure without assigning population weights.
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
