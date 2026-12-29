# Finding a model for a task

[Guide](README.md) · [Technology inventory](engine_inventory.md) · Experimental catalogue, 27 December 2026

A researcher with a saved Boltz-2 result and a researcher who wants to
run Boltz-2 can start with the same name. They need different answers.
The first needs a reader for a particular format. The second needs an
implementation that accepts the intended inputs, compatible resources
and permission to use them.

## Browse and select a profile

The [inventory](engine_inventory.md) records technologies to investigate.
Use [report guides](reports.md) to inspect a ModelMT review of PepMLM,
DiffPepBuilder, PepPrCLIP or BindCraft. A guide can explain a reported
observation without a profile for the technology.
Of the [15 methods requested by PeptideMT](peptidemt_inventory.md),
only [Boltz-2](peptidemt_inventory.md#boltz-2) has profiles here.
An empty search for another method means the catalogue has no matching
profile. It says nothing about the availability of software elsewhere.
The [catalogue](../modelmt/experimental/profiles.py) collects profiles with
a recorded observation from the [technology modules](technologies.md).
Each profile describes one task, representation
and route. For example, to find saved results that may contain predicted
aligned error (PAE) and select the MolSysMT archive reader, use

```python
import modelmt.experimental as mmt

choices = mmt.list_profiles(
    task="structure_prediction", route="saved_result", output="pae"
)
for choice in choices:
    print(choice.ref, choice.format, choice.reader, choice.evidence)

profile = mmt.get_profile(
    "modelmt/boltz-2-archive@1", route="saved_result", output="pae"
)
support = mmt.get_capabilities(profile)
print(support.reader_discoverable, support.readable, support.reasons)
```

The search returns the Boltz-2 archive and AlphaFold DB profiles. Only
the last call to ModelMT checks the local environment. Neither a search
match nor a discoverable reader guarantees that a file contains PAE.

| Exact reference | What was checked | What the caller can learn |
| --- | --- | --- |
| `modelmt/boltz-2-archive@1` | [Synthetic readback](offline.md#reproduce-the-controls) | `open_prediction` reads the single-chain MolSysMT archive format. The producing software remains unknown. |
| `modelmt/alphafold-db@1` | [Specialist readback through Sabueso](alphafold.md#alphafold-db-receiving-case) | Entry `AF-P52270-F1` revision 6 reports a pipeline label. The entry revision identifies the deposit. |
| `modelmt/admet-ai-profile@1` | [ViableMT readback](evidence/model_cases.md#reading-outputs-without-coordinates) | Eight retained profiles report ADMET-AI 2.0.1. ViableMT owns their interpretation. |
| `modelmt/boltz-2-original@1` | [Wheel metadata](evidence/boltz_python.md#distribution-inspection) | The original `boltz` distribution was reviewed at 2.2.1. |
| `modelmt/boltz-2-community@1` | [Isolated CPU imports](evidence/boltz_python.md#isolated-cpu-checks) | The `boltz-community` distribution was checked at 2.16.2. |

`list_profiles()` returns an immutable tuple and applies all supplied
filters together. Task, representation, route and output use exact keys.
Model, family and variant ignore case. Distribution names follow Python
package normalization. No matches give an empty tuple. Each profile links
to its evidence in `source` and states its `limitations`. The `outputs`
and `asset_roles` describe scope, including optional fields and expected
materials. They carry no guarantees of file contents or asset availability.

Save `profile.ref` with the caller's selection. The suffix `@1` identifies
the profile revision. None of these records establishes a specific
`model_revision` or checkpoint. `get_profile` requires the full reference
and can recheck `task`, `representation`, `route` and `output` together.
For example, `get_profile("Boltz-2")` raises
`modelmt.exceptions.ProfileLookupError` with three `alternatives`.
Inspect `rule` to distinguish an ambiguous name from an unknown revision
or an incompatible request. For a mismatch, `mismatches` names every
failed constraint. Lookup never substitutes another revision.

## Check the selected route

`get_capabilities` accepts a profile or its exact reference. The observation
records the interpreter, prefix, UTC time and reasons. `None` means the
check has no conclusion. All five return `executable=False` because
ModelMT has no prediction adapter. Permission and scientific evaluation
remain unknown. Asset availability stays unknown unless the caller
explicitly requests a [local file check](assets.md#try-the-example).

- For the archive, DepDigest checks whether Python can find MolSysMT.
  An absent reader gives `readable=False`. A discoverable reader leaves
  `readable=None`. Use the [actual reader](offline.md) to check a file.
  An unsafe probe gives `reader_unverified`, a failed probe gives
  `reader_probe_failed` and disagreement with a fresh lookup gives
  `reader_discovery_changed`. In all three cases, discoverability and
  readability stay unknown. Use a fresh process after installation changes.
- The two other saved results give `external_reader`. Their `reader`
  fields identify the operations used in the studies. ModelMT neither
  imports those components nor opens their files during the check.
- For `local_python`, `provider` contains the selected
  [distribution inspection](providers.md). Compare its observed version
  with `profile.reviewed_version`. A different version adds
  `unreviewed_version`. Identification alone cannot establish usability.
  Supply `registry`, `asset_ref` and `root` together to check that exact
  profile's files. `asset_check` retains the observation and
  `assets_available` summarizes it. `assets_unverified` in the reasons
  means that at least one member failed or could not be checked.

Use [`check_request`](requests.md) to check the same selection against
the requested task, input representation, outputs and count limits.
See [ModelMT #6](https://git.uibcdf.org/MolI/modelmt/issues/6) and the
[catalogue tests](../tests/test_catalogue.py). The remaining sections
describe the wider design, including checks beyond this experimental API.

## What a lookup should return

The [Python example](public_api_design.md#find-and-select-a-model) separates
listing profiles from retrieving the revision a caller selected.
Search by task, molecular representation, required output and access
route, optionally restricting the issuer, family, variant or revision.
Return the matching profiles with their evidence and limits. Include the
reason for excluding an explicitly requested profile. A caller can
distinguish an unknown name, an ambiguous name, a known method without a
matching profile and a matching profile that cannot be used here.

| Example question | What the existing evidence supports | What remains to check |
| --- | --- | --- |
| Can I reopen a single-chain Boltz-2 archive? | [MolSysMT's experimental reader](molecular_interchange.md#current-entry-point) accepts `molsysmt.structure_prediction@1`. A [relocated synthetic archive](evidence/model_cases.md#reading-the-structural-records) retained the missing and invalid slots. | Check the supplied format, manifest, payloads and associations. An original provider export needs its own review. |
| Can I run the same model locally or use it for a complex? | There are [two separate proposals](engine_inventory.md#where-the-priorities-come-from). | Neither operation has a qualified ModelMT profile. Finding the reader or a PATCHR installation cannot qualify either one. |
| Which model produced `AF-P52270-F1` v6? | The [saved response](evidence/model_cases.md#reading-the-structural-records) reports `AlphaFold Monomer v2.0 pipeline` for entry revision 6. | Keep the producing checkpoint and exact runtime unknown. An AlphaFold 3 export requires a different reader profile. |
| Does an ESMFold2 label identify the Fast or Full variant? | The [inventory of source labels](tamarind_inventory.md) distinguishes those names. | Require evidence from the issuer for a particular variant and revision. Keep unresolved labels searchable. |
| Can I compare two position-wise representations? | The [invented layers](evidence/model_cases.md#reading-outputs-without-coordinates) give identical means and different position values. | Check the model, layer, positional coverage and pooling on a verified export. |
| Can I inspect saved small-molecule properties? | [ViableMT read back eight profiles](evidence/model_cases.md#reading-outputs-without-coordinates) with 41 native ADMET-AI fields each. | Preserve the execution and input occurrence. Applicability and interpretation stay with ViableMT. |

## What to keep for a profile

One [profile](model_taxonomy.md#independent-dimensions) covers one task,
route and defined representation with a particular implementation or
readable format. Give the profile a stable identifier within its owner's
namespace and an immutable revision. Several profiles can refer to the
same model revision. A reader may recognize several releases while the
producer of a specific file remains unknown.

| Information | Required distinction |
| --- | --- |
| Identity and owner | Profile authority, ID, revision, maintainer, source and review date. Keep the model issuer, family, variant, release and original labels separate. |
| Scientific contract | Task, accepted input representations, required evidence, unsupported cases, transformations and output definitions with axes, units, coverage and scope. |
| Route | Versioned reader and formats, implementation and adapter, or service identity. Separate the source of a saved file from the software reading it. |
| Compatibility | Explicit model revisions, implementation versions, asset roles and permitted combinations, including any supported alternatives. An unexamined combination stays unknown. |
| Resources and rights | References to the owner's asset manifests, distribution conditions, runtime requirements and measured limits where known. Locations and current grants belong to the installation. |
| Evidence | Validation owner, inspected revisions, positive and negative controls, exact supported claims, limitations and triggers for review. Link to the original records. |
| History | Predecessor, reason for a change, affected tasks and fields, withdrawal or replacement if any. Keep historical references resolvable within retention rights. |

### Discover, resolve, then check

1. **Browse descriptions offline.** Search reviewed metadata without
   importing optional engines, opening weights, contacting a service or
   writing to a cache. A result can point to another component's public
   operation. Keep unreviewed inventory leads outside the selectable set.
2. **Resolve an explicit choice.** A direct caller or Praxis selects
   the operation. Preserve the requested spelling. Resolve an alias only
   in its issuer's namespace and record the versioned source of that
   mapping. Require a unique compatible profile and an explicit choice
   for any selectable assets. If several remain, return the alternatives
   and the missing discriminator. Never choose by installation order.
3. **Check the selected route.** On request, evaluate the actual input,
   environment, [resources and permissions](model_lifecycle.md#resolve-and-verify-the-assets).
   Report each observation with its subject, environment, time, evidence
   and reason. Distinguish an unchecked prerequisite from an observed
   failure. The catalogue entry survives a change to the local installation.
4. **Use the recorded selection.** Recheck mutable prerequisites before
   dispatch. A changed alias cannot redirect a checked request. If the
   selected resources no longer match, stop and explain what changed.
   Reopening an old result uses its own references even if the current
   catalogue is unavailable.

For example, a catalogue may describe **two compatible parameter sets**
for one model revision. With neither a caller choice nor an explicitly
accepted selection rule, the request remains unresolved even if only
one set is installed. Once selected, that set is part of the
[resolution](records.md#common-information). Replacing it changes the
resolution even when the model release and software stay fixed.

## Adding or revising an integration

Start with a named consumer, an example result and the
[existing owner](boundaries.md). If an owner already answers the question,
link the operation and test the exchange. A new ModelMT profile needs
an independently useful operation and a maintainer for the compatibility
claims above. Use the [engine review](engine_integration.md#what-a-provider-must-supply)
and [validation matrix](validation.md) for that exact route.

Publish evidence for each claim separately. A verified reader can remain
usable after an execution route is withdrawn. When accepted inputs, asset
rules, output meaning or compatibility change, preserve the prior profile
and issue a new revision. Record which checks must be repeated. A change
of local file location alone requires a new observation. It leaves the
profile unchanged.

See the [worked history](architecture_cases.md#changing-the-weights) for
an alias change and the [life cycle](model_lifecycle.md) for actual use.
