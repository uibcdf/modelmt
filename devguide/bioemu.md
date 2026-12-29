# BioEmu and BioEmu2

[Guide](README.md) · [ModelMT #20](https://git.uibcdf.org/MolI/modelmt/issues/20) · Source review, 29 December 2026

**Priority for a second kind of saved result.** Can a caller reopen a
particular structure and establish what its position in the file means?
Two consecutive frames might be independent samples, endpoints from
different starts or successive observations of one path. The file
extension cannot distinguish them.

ModelMT has no BioEmu module, catalogue profile, tested reader or
execution adapter. This review identifies the evidence needed to justify
a first operation. The [AlphaFold DB case](alphafold.md) has original
files and a working reader. This case has provider documentation only.

## Provider evidence and conditions

| Source | Result described by its authors | Limits of the evidence |
| --- | --- | --- |
| [Lewis et al., Science, 2025](https://doi.org/10.1126/science.adv9817) and [BioEmu](https://github.com/microsoft/bioemu) | BioEmu-1 describes independent samples of protein equilibrium ensembles. | Microsoft archived this repository on 21 October 2026 and points to BioEmu2. Retain the original generation when citing historical observations. |
| [BioEmu2 model card at d8b61b8](https://github.com/microsoft/bioemu2/blob/d8b61b889c25a163eae84846fb9a57144002de13/MODEL_CARD.md) | The provider describes ensembles of plausible all-atom structures and broader molecular coverage. | Frequencies in these samples are uncalibrated. They cannot by themselves support numerical equilibrium populations, affinities or free energies. Claims from the earlier paper do not transfer automatically. |
| [Provider interfaces](https://github.com/microsoft/bioemu2/tree/d8b61b889c25a163eae84846fb9a57144002de13) and [saved endpoints](https://github.com/microsoft/bioemu2/blob/d8b61b889c25a163eae84846fb9a57144002de13/docs/propagation.md) | The Python and command-line examples describe paired topology and coordinate files. The endpoint example also records checks per output. | File availability depends on the interface and operation. Keep the original operation and export evidence. No installation, checkpoint, performance or memory measurement was checked on Ixtlilton. |
| [License](https://github.com/microsoft/bioemu2/blob/main/LICENSE) and [third-party notices](https://github.com/microsoft/bioemu2/blob/main/NOTICES.md) | Microsoft identifies MIT terms for its own code and the model card lists MIT. The notices separately cover adapted software and reference data. | Retain the terms and notices for each acquired revision and the provenance of supplied data. A repository license alone cannot establish rights to redistribute a particular bundle. No files are redistributed here. |

## What would be reopened?

The provider's examples pair `topology.cif` with `samples.xtc`.
The documented endpoint export links each row in `physicality.json` to a
specific endpoint. The starting structures can be external to those
files. A topology can also carry coordinates already present in the
sample file. Counting every coordinate-bearing file as a new observation
would overstate the collection.

| Recorded product | Minimum information to retain | Claim to leave open |
| --- | --- | --- |
| Independent samples | Collection revision, original occurrence ID, source frame, atom order, units and each reported check | No physical time interval follows from the order of frames. |
| Endpoints | Original occurrence ID, parent reference and reported lag with units for each endpoint | Two endpoints sharing a parent need not be adjacent times on a path. The start may be absent from the export. |
| Time-ordered segments | Explicit ordering evidence, starting reference, time basis and segment boundaries | The provider's chronology does not establish physical rates or equilibrium. |
| Unknown product | Preserve the files, stated information and missing evidence | Leave parentage, order, weights and lag unknown. |

For example, suppose two recorded endpoints share the same starting
record. Both retain that parent even if one has a failed check. Renaming
the surviving endpoint as the first frame of a continuous trajectory
would lose the failure and invent a time relationship.

## A proposed receiving contract

The [MolI discussion](https://git.uibcdf.org/MolI/MolI/issues/16) asks for
contrasting saved examples. The following split is a proposal for review
with the receiving teams.

- **ModelMT** would retain the producer, version, recorded operation,
  output identities, associations, checks and failed or missing attempts.
  It could explain which saved occurrence a caller is viewing.
- **MolSysMT** would own topology and coordinate reading, units, molecular
  representation and atom correspondence. Use its public operations
  before considering a new parser.
- **LandscapeMT** would decide which distributional or time-dependent
  conclusions have adequate scientific support. Its
  [scientific plan](https://git.uibcdf.org/MolI/landscapemt/src/commit/3807806f00b53fb2769acdbf1f404b8888c08d15/devguide/SCIENTIFIC_PLAN.md)
  discusses receiving ensembles. This review establishes no integration
  or cross-component approval.

A future specialist could describe a verified collection, look up a
single occurrence by collection ID and sample ID, and explain its recorded
status. The [existing collection example](collective_analysis.md)
uses invented data. It supplies neither a BioEmu2 format test nor a reason
to put a placeholder in the public registry.

## Evidence needed for the first reader

1. Obtain an authorized, previously saved export and a separate record of
   its producer, file digests, occurrence order, parent links and omissions.
   Preserve the exact export interface. Record unknown settings explicitly.
2. Compare the source and reopened identities using an independent witness.
   Check frame count, atom correspondence, units and the association of
   each status with its frame. Preserve duplicates and failed checks.
3. Exercise changed files, swapped labels, an absent parent, a duplicated
   topology frame and a collection without time metadata. Require an
   explicit unknown or rejection for each unsupported inference.
4. Reopen the same evidence from an installed package without the producer
   runtime. Verify the identity after moving the files. Publish the tested
   scope separately from any later scientific interpretation.
