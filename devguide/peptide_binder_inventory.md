# Molecular AI technologies for peptide binder studies

[Guide](README.md) · [Technology inventory](engine_inventory.md) · [ModelMT #14](https://git.uibcdf.org/MolI/modelmt/issues/14) · 28 December 2026

**What does a method actually report about a peptide?** A proposed sequence,
a retrieved example, a structural pose and a measured interaction answer
different questions. This inventory helps PeptideMT and ModelMT identify
the evidence behind each claim in a saved report.

The 35 entries cover the [15 records requested by PeptideMT](peptidemt_inventory.md)
and 20 additional records. The selection draws on the [PeptideMT index at
`f2a0d16`](https://git.uibcdf.org/MolI/peptidemt/src/commit/f2a0d160b8c7d7b42e03df7ce2535a23f46eab28/devguide/scientific_resources/tools/README.md) and primary studies.
The questions in the tables are proposed checks on saved results. The
review provides no performance ranking. See the [first three software
reviews](#first-three-software-reviews) and [what ModelMT can verify
today](#what-modelmt-can-verify-today).

| What are you looking for? | Entries |
| --- | ---: |
| [Proposed peptide identities and structures](#peptide-proposals) | 7 |
| [Peptide workflows with several outputs](#peptide-workflows) | 3 |
| [Search results, pair predictions, site annotations and affinity estimates](#search-and-interaction-evidence) | 10 |
| [Poses and conformations of supplied peptides](#peptide-poses-and-conformations) | 3 |
| [Related chemistry and representation methods](#peptide-chemistry-and-representations) | 3 |
| [General structure prediction](#general-structure-prediction) | 5 |
| [Broader design methods](#broader-design-methods) | 4 |

## Reading the inventory

Each name links to a primary source. **Kind** describes what the name
identifies here. A **model** uses learned parameters. A **model family**
includes several variants. A **method** describes a scientific approach,
a **tool** provides software and a **workflow** combines several operations.
These roles can overlap. The [taxonomy](model_taxonomy.md) separates the
method from the exact implementation, weights and run. The two 2024
studies called PepFlow count separately because they describe different
methods.

The **Review** column names the evidence or decision available here.
The first three labels preserve the [original decisions](https://git.uibcdf.org/MolI/modelmt/issues/12).

| Review | Entries | Meaning for ModelMT |
| --- | ---: | --- |
| Profiles | 1 | Boltz-2 has [three experimental profiles](#what-modelmt-can-verify-today) with limited evidence. |
| Deferred | 10 | The original review identifies evidence missing for a specific operation. |
| Workflow | 4 | Keep the workflow name as provenance. Attribute individual outputs to their producers. |
| Card | 11 | Additional entry with a linked PeptideMT resource card and a primary study. |
| Paper | 9 | Additional entry reviewed from the cited study. No claim about software availability. |

Both **Card** and **Paper** mean documentary evidence only. For example,
the PeptideMT review of [BOND-PEP](https://git.uibcdf.org/MolI/peptidemt/src/commit/f2a0d160b8c7d7b42e03df7ce2535a23f46eab28/devguide/scientific_resources/tools/bondpep.md)
identified an embedding deposit. The exact program and generator weights
remain unverified. The [High-PepBinder review](https://git.uibcdf.org/MolI/peptidemt/src/commit/f2a0d160b8c7d7b42e03df7ce2535a23f46eab28/devguide/scientific_resources/tools/highpepbinder.md)
leaves the software, data and weight terms open. The
[PepFGLD proceedings](https://proceedings.mlr.press/v306/niu26e.html)
confirm the publication mentioned in PeptideMT's card. Each source
answers a different question about availability.

The first four groups cover peptide proposals, workflows, interactions
and structures. The remaining 12 entries provide context on chemistry,
general structure prediction and broader design methods.

## Peptide proposals

These publications describe new peptide identities. A single proposed
identity can have several structural candidates.

| Name and source | Kind | Reported result | Question for a saved record | Review |
| --- | --- | --- | --- | --- |
| [BOND-PEP](https://doi.org/10.1002/advs.77125) | Method | Retrieved examples and proposed sequences | Can a reader tell a retrieved example from a new proposal? | [Card](https://git.uibcdf.org/MolI/peptidemt/src/commit/f2a0d160b8c7d7b42e03df7ce2535a23f46eab28/devguide/scientific_resources/tools/bondpep.md) |
| [DiffPepBuilder](https://doi.org/10.1021/acs.jcim.4c00975) | Method | Peptide sequences and structures | Does each structure refer to the right sequence, even when the files change order? | [Deferred](peptidemt_inventory.md#diffpepbuilder) |
| [High-PepBinder](https://doi.org/10.1021/acs.jcim.6c00253) | Model | Proposed sequences and computational evaluations | Which values came from the generator and which from a separate assessment? | [Card](https://git.uibcdf.org/MolI/peptidemt/src/commit/f2a0d160b8c7d7b42e03df7ce2535a23f46eab28/devguide/scientific_resources/tools/highpepbinder.md) |
| [PepFGLD](https://proceedings.mlr.press/v306/niu26e.html) | Method | Peptide designs with atomic coordinates | Can two conformations of one proposal be distinguished from two proposals? | [Card](https://git.uibcdf.org/MolI/peptidemt/src/commit/f2a0d160b8c7d7b42e03df7ce2535a23f46eab28/devguide/scientific_resources/tools/pepfgld.md) |
| [PepFlow (ICML 2024)](https://proceedings.mlr.press/v235/li24o.html) | Model | Peptide identities and all-atom structures | Which fields were supplied and which were generated? | [Deferred](peptidemt_inventory.md#pepflow) |
| [PepGLAD](https://proceedings.neurips.cc/paper_files/paper/2024/hash/88ad9774ffcb7a272457e9396f793a07-Abstract-Conference.html) | Model | Sequence and structure proposals or conformations | Does each atom map to the recorded residue in the corresponding proposal? | [Deferred](peptidemt_inventory.md#pepglad) |
| [PepMLM](https://doi.org/10.1038/s41587-025-02761-2) | Model | Peptide sequences with language model scores | Can a score be traced to the exact proposed sequence and scoring model? | [Deferred](peptidemt_inventory.md#pepmlm) |

## Peptide workflows

The original review keeps each workflow name as provenance. A workflow
can produce several results with different authors, software revisions
or units.

| Name and source | Kind | Reported result | Question for a saved record | Review |
| --- | --- | --- | --- | --- |
| [EvoBind2](https://doi.org/10.1038/s42004-025-01601-3) | Workflow | Linear or cyclic peptide proposals and evaluations | Do the history and its evaluations refer to the same chemical identity and revision? | [Workflow](peptidemt_inventory.md#evobind2) |
| [PepPrCLIP](https://doi.org/10.1126/sciadv.adr8638) | Workflow | Proposals and a ranking of candidates | Which collection, scoring model and candidate does each rank refer to? | [Workflow](peptidemt_inventory.md#pepprclip) |
| [RFpeptides](https://doi.org/10.1038/s41589-025-01929-w) | Workflow | Macrocyclic peptide proposals and structures | Is the ring closure preserved in the identity associated with each structure? | [Workflow](peptidemt_inventory.md#rfpeptides) |

## Search and interaction evidence

A search returns a list, a classifier makes a claim about a pair, and a
residue annotation refers to positions on a particular molecule. An
affinity estimate needs its own definition and scale. The search direction
matters. In the [Peptriever example](peptidemt_inventory.md#peptriever),
the peptide is fixed and proteins are the returned items. A review of
peptides for a fixed protein asks the reverse question.

| Name and source | Kind | Reported result | Question for a saved record | Review |
| --- | --- | --- | --- | --- |
| [CAMP](https://doi.org/10.1038/s41467-021-25772-4) | Model | A pair prediction and peptide residue annotations | Are the residue labels attached to the peptide from the same pair? | [Deferred](peptidemt_inventory.md#camp) |
| [IIDL-PepPI](https://pubmed.ncbi.nlm.nih.gov/40100664/) | Model | Interaction and binding residue predictions | Do the pair prediction and the residue annotations retain separate definitions? | Paper |
| [PepBAN](https://pubmed.ncbi.nlm.nih.gov/40854162/) | Model | Interaction predictions for peptide–protein pairs | Can the reader recover the peptide representation and its chemical scope? | Paper |
| [PepBCL](https://pubmed.ncbi.nlm.nih.gov/35604077/) | Model | Peptide-binding residue predictions on a protein | Do the indices refer to the original protein sequence? | Paper |
| [PepNN](https://doi.org/10.1038/s42003-022-03445-2) | Model family | Protein site annotations from sequence or structure | Which variant produced the values, and how are positions mapped to residues? | Paper |
| [PepPAP](https://pubmed.ncbi.nlm.nih.gov/38996881/) | Model | Affinity estimates and binary interaction predictions | Can a quantitative estimate be distinguished from a class label? | Paper |
| [Peptriever](https://doi.org/10.1093/bioinformatics/btae303) | Method | Ranked proteins for a peptide query in the reviewed use case | Are the query direction, collection revision and omissions explicit? | [Deferred](peptidemt_inventory.md#peptriever) |
| [PPI-Affinity](https://pubmed.ncbi.nlm.nih.gov/35654412/) | Tool | Affinity estimates for different classes of complexes | Which type of pair, predictor and scale does a value describe? | Paper |
| [TPepPro](https://doi.org/10.1093/bioinformatics/btae708) | Model | Peptide–protein interaction classifications | Can two occurrences of the same pair retain their separate predictions? | Paper |
| [UMPPI](https://pubmed.ncbi.nlm.nih.gov/40077987/) | Method | Pair predictions and residue annotations on both partners | Are the peptide and protein residue axes kept separate? | Paper |

## Peptide poses and conformations

A pose describes how the peptide sits relative to its partner. A peptide
conformation can be reported without a partner. Contrast the PepFlow
study here with the [ICML study](#peptide-proposals).

| Name and source | Kind | Reported result | Question for a saved record | Review |
| --- | --- | --- | --- | --- |
| [DiffPepDock](https://doi.org/10.1002/pro.70338) | Method | Predicted poses for a supplied peptide | Is a pose linked to the supplied identity and distinguished from a DiffPepBuilder proposal? | [Card](https://git.uibcdf.org/MolI/peptidemt/src/commit/f2a0d160b8c7d7b42e03df7ce2535a23f46eab28/devguide/scientific_resources/tools/diffpepdock.md) |
| [InterPep2](https://doi.org/10.1093/bioinformatics/btaa005) | Method | Template-based complex models with predicted quality | Can a reader distinguish the template, a predicted pose and a refined copy? | [Card](https://git.uibcdf.org/MolI/peptidemt/src/commit/f2a0d160b8c7d7b42e03df7ce2535a23f46eab28/devguide/scientific_resources/tools/interpep2.md) |
| [PepFlow (Nature Machine Intelligence, 2024)](https://doi.org/10.1038/s42256-024-00860-4) | Model | Conformations of a supplied peptide | Do different samples retain the same peptide identity and distinct sample IDs? | Paper |

## Peptide chemistry and representations

These studies help interpret chemical identities, representations and
scores in a peptide report. Their presence here makes no claim of
binding to a particular partner.

| Name and source | Kind | Reported result | Question for a saved record | Review |
| --- | --- | --- | --- | --- |
| [PepINVENT](https://pubmed.ncbi.nlm.nih.gov/40248248/) | Tool | Peptide proposals that can include noncanonical chemistry | Can two chemical variants with the same abbreviated sequence be distinguished? | [Card](https://git.uibcdf.org/MolI/peptidemt/src/commit/f2a0d160b8c7d7b42e03df7ce2535a23f46eab28/devguide/scientific_resources/tools/pepinvent.md) |
| [PeptideCLM-2](https://pubmed.ncbi.nlm.nih.gov/42443143/) | Model family | Learned chemical representations and property predictions | Which record contains an embedding and which contains a prediction from a downstream model? | [Card](https://git.uibcdf.org/MolI/peptidemt/src/commit/f2a0d160b8c7d7b42e03df7ce2535a23f46eab28/devguide/scientific_resources/tools/peptideclm2.md) |
| [PepTune](https://proceedings.mlr.press/v267/tang25n.html) | Method | Peptide SMILES and several predicted properties | Can each score be traced to its own definition and source for the same molecule? | [Card](https://git.uibcdf.org/MolI/peptidemt/src/commit/f2a0d160b8c7d7b42e03df7ce2535a23f46eab28/devguide/scientific_resources/tools/peptune.md) |

## General structure prediction

These records describe structure prediction for supplied molecular
identities. A predicted complex and the evidence for a physical
interaction belong in separate records.

| Name and source | Kind | Reported result | Question for a saved record | Review |
| --- | --- | --- | --- | --- |
| [AlphaFold 3](https://doi.org/10.1038/s41586-024-07487-w) | Model | Biomolecular structures and confidence estimates | Is the top-ranked file a copy of an existing sample? | [Deferred](peptidemt_inventory.md#alphafold-3) |
| [AlphaFold-Multimer](https://doi.org/10.1101/2021.10.04.463034) (preprint) | Model | Multichain structures and confidence estimates | Can two copies of an identical chain retain distinct partner IDs? | [Card](https://git.uibcdf.org/MolI/peptidemt/src/commit/f2a0d160b8c7d7b42e03df7ce2535a23f46eab28/devguide/scientific_resources/tools/af2.md) |
| [Boltz-2](https://doi.org/10.1101/2025.06.14.659707) (preprint) | Model | Structure predictions and a separate small-molecule affinity task | Which claims did the producer make and which did the archive reader verify? | [Profiles](peptidemt_inventory.md#boltz-2) |
| [Chai-1](https://doi.org/10.1101/2024.10.10.615955) (preprint) | Model | Biomolecular structures and confidence fields | Are token-level and atom-level values associated with the correct molecular view? | [Card](https://git.uibcdf.org/MolI/peptidemt/src/commit/f2a0d160b8c7d7b42e03df7ce2535a23f46eab28/devguide/scientific_resources/tools/chai1.md) |
| [ColabFold](https://doi.org/10.1038/s41592-022-01488-1) | Tool | A record of a prediction made through a software front end | Can a reader identify the software front end and the underlying predictor separately? | [Card](https://git.uibcdf.org/MolI/peptidemt/src/commit/f2a0d160b8c7d7b42e03df7ce2535a23f46eab28/devguide/scientific_resources/tools/colabfold.md) |

## Broader design methods

These names also occur in peptide studies or their comparisons. General
protein design evidence has a different scope from an observation on a
peptide.

| Name and source | Kind | Reported result | Question for a saved record | Review |
| --- | --- | --- | --- | --- |
| [BindCraft](https://doi.org/10.1038/s41586-025-09429-6) | Workflow | Protein binder proposals and assessments | Which components produced the structure and the reported scores? | [Workflow](peptidemt_inventory.md#bindcraft) |
| [BoltzGen](https://doi.org/10.1101/2025.11.20.689494) (preprint) | Model | Proposed molecular identities and structures, including peptides | Is an original proposal distinguishable from a later prediction of its structure? | [Deferred](peptidemt_inventory.md#boltzgen) |
| [ProteinMPNN](https://doi.org/10.1126/science.add2187) | Model | Sequences associated with a supplied protein structure | Which chains and positions belong to the supplied structure and to each sequence? | [Deferred](peptidemt_inventory.md#proteinmpnn) |
| [RFdiffusion](https://doi.org/10.1038/s41586-023-06415-8) | Model | Protein backbone proposals in the original study | Can a later sequence assignment be traced to the right backbone and producer? | [Deferred](peptidemt_inventory.md#rfdiffusion) |

## First three software reviews

[ModelMT #15](https://git.uibcdf.org/MolI/modelmt/issues/15) records the
engineering priorities for PeptideMT. Each review asks a different
question about attribution. The order reflects the scope of the records
to compare. Each case stands alone.

1. **[PepMLM](pepmlm.md)**. Can two occurrences of the same identity
   retain distinct scores, with no coordinates required? The [invented
   example](pepmlm.md#reproduce-the-example) checks this. A native export,
   terms for specific artifacts and Python compatibility remain open.
2. **[DiffPepBuilder](peptidemt_inventory.md#diffpepbuilder)**. Can a
   reader associate a proposal with its own structures and mappings
   after files change order? The [PeptideMT card](https://git.uibcdf.org/MolI/peptidemt/src/commit/f2a0d160b8c7d7b42e03df7ce2535a23f46eab28/devguide/scientific_resources/tools/diffpepbuilder.md)
   distinguishes the code and parameter deposit. This review still needs
   an independently documented association. Two structures of one proposal
   must count as [one proposed identity](architecture_cases.md#a-proposed-identity-with-two-structures).
3. **[PepPrCLIP](peptidemt_inventory.md#pepprclip)**. Can a reader
   identify the collection revision, candidate and scoring component behind
   a reported rank? The [PeptideMT card](https://git.uibcdf.org/MolI/peptidemt/src/commit/f2a0d160b8c7d7b42e03df7ce2535a23f46eab28/devguide/scientific_resources/tools/pepprclip.md)
   leaves the exact artifacts unresolved. Preserve the rank with its
   original collection and reject attempts to assign it to a different
   collection. Keep the workflow name as provenance.

These priorities leave the 35 records and the existing profile decisions
unchanged. None of these three has a qualified runtime in ModelMT.

On 29 December 2026 [ModelMT #16](https://git.uibcdf.org/MolI/modelmt/issues/16)
added [four report guides](reports.md) for these three names and
[BindCraft](peptidemt_inventory.md#bindcraft). They explain invented
records and reopen ModelMT reviews. The questions about original files
and independent attribution remain open.

## What ModelMT can verify today

At [`36eb539`](https://git.uibcdf.org/MolI/modelmt/commit/36eb5390171fb28bb640cc11a5b163ea33ea3bb7)
only **Boltz-2** among these entries had [catalogue profiles](model_catalogue.md#browse-and-select-a-profile).
The catalogue also contains an AlphaFold DB deposit profile and an
ADMET-AI profile. The deposit does not establish AlphaFold 3 or
AlphaFold-Multimer support. None of the five profiles can run a model.

| Profile | Observation | Limit |
| --- | --- | --- |
| `modelmt/boltz-2-archive@1` | [Read a synthetic single-chain archive](offline.md#inspect-a-saved-single-chain-archive) | No peptide–protein complex, interaction or affinity evidence |
| `modelmt/boltz-2-original@1` | [Inspected distribution metadata](evidence/boltz_python.md) | No inference or weight verification |
| `modelmt/boltz-2-community@1` | [Checked CPU imports](evidence/boltz_python.md#isolated-cpu-checks) | No inference or weight verification |

For a saved review, consider two identical peptide sequences from different
source records. Each entry needs its own PeptideMT reference. If one references
a structural candidate, retain the independently supplied manifest digest
and the pair `(result_id, candidate_id)`. A candidate ID can recur in
[another import](evidence/README.md#saved-sample-references). A correct
digest can also preserve an [earlier association error](evidence/README.md#associations-before-archiving).
Keep failure reasons and unknown provenance visible. The receiving
component still needs to [verify its own review](implementation_plan.md#verify-use-by-another-component).

## Boundaries and updates

[PeptideMT](boundaries.md#decisions-and-exchanged-evidence) owns the peptide
design brief, functional interpretation and selection. BindingMT
owns interpretation of partner interactions. MolSysMT owns molecular
representation and correspondence. ModelMT describes the producer, the
result and the limits of each supported operation. Evidence of binding
and evidence of cell penetration need separate records. A claim about
one property leaves the other unverified.

When adding an entry, cite a specific study or release, identify the
subject and output, and give one question that could reveal a misleading
record. Link any PeptideMT card by revision. Keep a new name or a later
interpretation distinct from the historical decision. Reconcile the
section and review counts with the tables.

For a [catalogue review](model_catalogue.md#adding-or-revising-an-integration),
identify a consumer, an independently useful operation and an authorized
example with its original provenance. Check the exact format or software
revision, applicable code, data and weight terms, and a failure case.
Record unverified facts as unknown. Reading a file, executing a model
and validating a scientific claim each need separate evidence.
