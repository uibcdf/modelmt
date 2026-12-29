# Technologies named by Tamarind Bio

[Guide](README.md) · [Technology priorities](engine_inventory.md) · Reviewed 15 December 2026

ModelMT should consider every entry below. The useful question for each
one is **what structural evidence could a scientist obtain or assess?**
A reader for an existing structure, a predictor for supplied molecular
identities and an assessment of a result produced elsewhere are three
different commitments. All entries are at documentation review only.

The names come from the two articles. The proposed responsibilities are
our interpretation under the [MolI boundaries](boundaries.md). A mention
here implies no installation, dependency, support or endorsement. The
tables cover the scientific tools and distinguish them from metrics,
software implementations and orchestration. They exclude site navigation
and promotional footers.

## Protein Design Agent article

The [agent article](https://www.tamarind.bio/blog/introducing-the-tamarind-protein-design-agent)
names eight scientific tools or variants. The two ESMFold2 variants count
separately. The article gives examples and leaves the full service
catalogue unspecified.

| Names in the article | What ModelMT should consider | Related responsibility |
| --- | --- | --- |
| BindCraft, BoltzGen, RFdiffusion | Assess a supplied structural candidate with its parentage and fixed molecular identity. | ProteinMT or PeptideMT owns the proposed identity. BindingMT interprets association. |
| SolubleCaliby, SolubleMPNN | Retain the source of a proposed sequence when assessing a later structure. A sequence alone provides no coordinates. | ProteinMT or PeptideMT owns the sequence proposal. |
| ESMFold2-Fast, ESMFold2-Full | Review the two structural outputs as separate profiles. Preserve the exact variant in comparisons. | ModelMT for the structural model, BindingMT for partner-specific interpretation. |
| Protenix v2 | Review the structural result and the evidence identifying the release. | ModelMT and BindingMT have the same division of responsibilities as above. |

The article also names the **Tamarind Protein Design Agent**, the Anthropic
Binder Design workflow, Claude, the Tamarind API and the Tamarind MCP server.
These are references for Moli, MolSys-AI and Praxis. The labels `ipSAE_min`,
`sc_DockQ` and `ipTM` refer to measures. Preserve their original definitions
and scope separately from the identity of any predictor.

## Speed comparison article

The [speed article](https://www.tamarind.bio/blog/speed-optimized-structure-prediction-and-design-models-available-on-tamarind-bio)
reports 62 matched reruns across the following **11 production labels**.
The first column follows its production table. The second records names
elsewhere in the same article. A generic label alone cannot establish the
exact release, weights or settings of a particular run.

| Production label | Other names or distinctions | Proposed ModelMT review |
| --- | --- | --- |
| AlphaFold | AlphaFold2 in the comparison table | Distinguish a generated sample, an imported export and a database entry. See [AlphaFold](alphafold.md). |
| BioEmu2 | Ensemble output | Assess individual structures with their sampling provenance. LandscapeMT owns the interpretation of the distribution. |
| Boltz-2 | Separate from BoltzGen | Review the [Boltz structural archive](boltz.md). Keep any affinity result available to BindingMT with its original scope. |
| Chai-1 | Provider-specific aggregate score | Keep the score definition and underlying evidence with the candidate. |
| ESMFold2 | ESMFold2.1 in the upstream comparison | Resolve the actual variant independently of the Fast and Full names in the agent article. |
| Mol-1 | The production label omits the build revision | Review atom and token correspondence, confidence scales and missing fields. |
| OpenBind | OpenFold3 and OpenBind-0 | Identify the implementation and the parameter set separately. |
| OpenDDE | OpenDDE v1 and v2 | Identify the checkpoint and whether the molecular identities were supplied or proposed. |
| Protenix | Protenix-2 | Preserve the source label alongside any verified release. Compare with the agent article only when the version is known. |
| RFD4-Proteina | Separate from RFdiffusion | Assess supplied structural outputs. Refer identity proposals to ProteinMT or PeptideMT. |
| RoseTTAFold3 | Also known as RF3 in the [suite survey](https://git.uibcdf.org/MolI/molsysmt/src/commit/121648d181db81272a26846f0fabf99bb18ee77d/devguide/scientific_models/structure.md#other-structure-providers) | Review the structural method separately from its distribution and runtime. |

### Additional names outside the production table

The same article discusses upstream ports and benchmarks. These mentions
do not expand the eleven production rows.

| Technology | Relevance to ModelMT |
| --- | --- |
| AlphaFold3, IntelliFold-2 | Additional structural profiles to consider for supplied molecular identities. Preserve the original output schemas. |
| MarinFold, MSA Pairformer | Consider contact evidence and its axes. Distinguish predicted contacts from measurements on an existing molecular system. See the [contact survey](https://git.uibcdf.org/MolI/molsysmt/src/commit/121648d181db81272a26846f0fabf99bb18ee77d/devguide/scientific_models/structure.md#contacts-as-inputs-and-predictions). |
| ColabFold 1.6.3, [colabfold-cuda](https://github.com/sokrypton/colabfold-cuda), Tamarind optimized | Track the implementation and build used for a model. Two builds of one method need separate checks of inputs, outputs and numerical behaviour. |

The article also discusses Python, JAX, PyTorch, C++ and CUDA as execution
technologies. Its references to Claude, Gemini, Opus 5.5 and Fable 5.2
concern software development. They add no structural model to the table.

## How to use this list

The [PeptideMT inventory](peptidemt_inventory.md) revisits the catalogue
decisions for AlphaFold 3, BindCraft, Boltz-2, BoltzGen and RFdiffusion
with primary sources. The counts above still describe the original articles.

For any proposed integration, link the [method and implementation](model_taxonomy.md)
to a concrete scientific question and an example with independently
checkable evidence. Record the status in the [technology inventory](engine_inventory.md).
A family mentioned by both articles may have different variants or shared
evidence. Do not count two mentions as independent validation.

Tamarind's timings describe its own workloads. Its comparison with the
original builds lacks an independent reference structure for accuracy.
Keep performance, changes in confidence measures such as pTM and pLDDT,
and accuracy as separate claims.
See the earlier MolSysMT reviews of [structures](https://git.uibcdf.org/MolI/molsysmt/src/commit/121648d181db81272a26846f0fabf99bb18ee77d/devguide/scientific_models/structure.md),
[design](https://git.uibcdf.org/MolI/molsysmt/src/commit/121648d181db81272a26846f0fabf99bb18ee77d/devguide/scientific_models/design.md) and [execution](https://git.uibcdf.org/MolI/molsysmt/src/commit/121648d181db81272a26846f0fabf99bb18ee77d/devguide/scientific_models/execution.md)
for background. The current [ownership proposal](boundaries.md) reflects
the subsequent discussion of ModelMT and ProteinMT.
