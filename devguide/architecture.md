# Proposed architecture

[Guide](README.md) · Engineering decisions for review

## Dependency direction

```text
Direct callers     Praxis     Domain consumers such as BindingMT
        \             |            /
               ModelMT operations
                  |            \
         Shared records     Technology modules
          and assessment     |             |
                  |     Saved files    Optional runtime
             MolSysMT
```

ModelMT would consume public MolSysMT tools. Provider adapters also use
those tools for molecular projections. A consumer may pass a result object
or durable reference. Keep ModelMT independent of the consumer's analysis
modules. External evidence may arrive through Sabueso or an authorized
file import. A reader must not start a discovery request.

## Internal responsibilities

| Area | Owns | Test independently |
| --- | --- | --- |
| Common operations | Request normalization, explicit task and provider selection, shared semantics | Unsupported option rejected without dispatch. Equivalent inputs resolve consistently. |
| Technology module | Native configuration, versioned format interpretation, invocation, specialist outputs | Original files, conflicting metadata, unsupported versions, missing runtime and unexpected artifacts. |
| Scientific records | Identity, maps, statuses, confidence, immutable evidence and projections | Reorder, duplication, failed slots, mismatch and reload without the engine. |
| Assessment | Method-specific comparisons, eligibility, coverage, uncertainty and limitations | Synthetic oracles, reference changes, independent comparison, dependence and missing data. |
| Molecular boundary | Calls into MolSysMT and verifies returned indices and units | Repeated chains, reordered structures, chemistry mismatch, extraction and round trip. |
| Persistence | Integrity, relocation, selective loading, version migration and loss accounting | Swapped files, unknown extensions, corrupt manifest and partial write. |

The diagram describes responsibility rather than a required Python package
tree. Keep public modules such as `modelmt.boltz` and `modelmt.alphafold`
independently usable. Place reusable scientific operations with their
owners. Introduce internal abstractions only after the first two technology
profiles reveal the actual common work.

## One execution path

Resolve the requested profile and required input facts. Validate representability,
resources, dependencies and permission. Freeze requested and effective
inputs, then invoke the selected implementation once. Associate outputs
with source identities, check files and maps, retain all outcomes and
seal the record. Project, display or analyse only on request.

Readback starts at verification. It must skip request execution and engine
initialization. A file importer records supplied declarations separately
from events observed by this process. Changes to a parsing rule create a
new interpretation with lineage to the same raw files.

## Scalability and cancellation

Separate metadata listing from molecular loading and dense evidence access.
Budget decompression, matrix bytes, coordinate copies and process memory
before materializing results. An array of pair measurements grows with
both token axes. Read slices where the format permits. Otherwise estimate
and expose the full decode cost or decline the operation. Never describe a
truncated analysis as a complete result.

Isolate work in a run-owned directory. Persist checkpoints only when the
engine defines safe resumption. After interruption preserve the last verified
outputs, unresolved slots and an outcome for the attempt. A retry must
remain distinguishable from a fresh scientific sample. Scheduling and
shared-resource admission belong to site infrastructure.

See [engine integration](engine_integration.md), [archives](archives.md)
and [development](development.md).
