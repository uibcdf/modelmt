# Boltz specialist module

[Guide](README.md) · [Experimental archive reader](offline.md) · Proposed live profile

The [Python 3.14 compatibility study](evidence/boltz_python.md) covers
all official releases through 2.2.1 and the separate community distribution
2.16.2. The [isolated CPU checks](evidence/boltz_python.md#isolated-cpu-checks)
verified the community package alongside the ModelMT wheel with Torch
2.15.0 and 2.16.0. The community package runs a hook at interpreter
startup. Keep it in a separate environment. The archive reader requires
neither distribution.
Use [`inspect_provider`](providers.md) to check which implementation
the active interpreter can see without loading the engine.

Both use the [same default checkpoint locations](evidence/boltz_python.md#are-these-different-models).
Record the implementation separately from the model and its weights.
An archive marked `Boltz-2` alone does not identify its producer.

## Why start here?

The [MolSysMT monomer study](https://git.uibcdf.org/MolI/molsysmt/issues/755)
and [BindingMT joint prediction proposal](https://git.uibcdf.org/MolI/bindingmt/issues/55)
ask different scientific questions of the same technology. Existing
[MolSysMT archive controls](https://git.uibcdf.org/MolI/molsysmt/src/commit/121648d181db81272a26846f0fabf99bb18ee77d/tests/build/test_load_structure_prediction.py)
supply reproducible synthetic cases. A live provider and an original
validated Boltz archive remain separate milestones.

## Proposed `modelmt.boltz` responsibilities

- Recognize an explicitly supported output layout, inspect original files
  and associate structural samples, summary values and dense arrays.
- Check the resolved task, represented molecular identities, alignment
  inputs, requested outputs and effective provider settings. Retain native
  controls outside the common surface.
- Execute only a qualified local profile, with input and asset checks
  separate from invocation. Return the same result contract as the common
  operation and a versioned native extension.
- Expose verified mappings, optional fields and diagnostics to consumers
  without requiring the predictor runtime for saved results.

## Artifact associations

The [Boltz v2.2.1 output documentation](https://github.com/jwohlwend/boltz/blob/v2.2.1/docs/prediction.md)
describes ranked coordinate files, confidence JSON and per-token arrays.
Preserve each sample's native suffix and ranking definition. That suffix
alone cannot establish generation order or a missing slot in a previous
request. Verify associations against the declared input and molecular maps.

| Source | Interpretation to preserve | Negative check |
| --- | --- | --- |
| Coordinates | Original structure, site and chain labels and actual inventory | Match a different sample with the same sequence. Require geometry or artifact evidence. |
| Confidence summary | Named global, chain and pair values with source scale | Swap two sample files or relabel a chain. Reject a disproved association. |
| pLDDT array | Token order and unit interval | A value copied into a coordinate column on a different scale needs explicit conversion. |
| PAE, when present | Ordered token axes, original lengths in Å and valid support | Omit the full matrix, then substitute a transpose. Absence and conflicting data must differ. |
| Additional task output | Exact source, task, scope and links to eligible candidates | A request-level affinity output cannot be assigned to every structural sample. |

Trace direction and representation through the pinned
[confidence implementation](https://github.com/jwohlwend/boltz/blob/v2.2.1/src/boltz/model/loss/confidencev2.py)
and [mmCIF writer](https://github.com/jwohlwend/boltz/blob/v2.2.1/src/boltz/data/write/mmcif.py).
For any new revision check original files and an asymmetric example again.
The [offline control](evidence/README.md#associations-before-archiving)
uses invented files to test a confidence exchange and a PAE transpose
before archiving. It leaves the original export review open.

## Proposed first live boundary

Use one supplied standard protein sequence with an explicitly supplied
local alignment. Verify its query against the submitted letters. Preserve
the raw input, normalized sequence fingerprint and alignment revision
separately. Distinguish a missing alignment from an explicitly supported
single-sequence mode. No automatic alignment service.

Review the [pinned project metadata](https://github.com/jwohlwend/boltz/blob/v2.2.1/pyproject.toml)
and [entry point](https://github.com/jwohlwend/boltz/blob/v2.2.1/src/boltz/main.py)
against the actual active environment and local asset acquisition policy.
The previous [feasibility review](https://git.uibcdf.org/MolI/molsysmt/src/commit/121648d181db81272a26846f0fabf99bb18ee77d/devguide/development_plan_0_24_0.md#feasibility-and-acceptance)
flags interpreter and dependency limits, automatic acquisition and a possible
import-name collision with PATCHR. Keep availability pending until the
specific runtime and assets are verified. A working PATCHR installation
does not qualify whole-chain prediction.

The first live profile excludes joint predictions and affinity. Extend to
declared copies with BindingMT only after the [joint controls](reference_cases.md)
and separate review of chemistry, licensing and resource use.
