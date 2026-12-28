# How ModelMT would work with molecular AI models

[Guide](README.md) · Conceptual design for review · Updated 28 December 2026

**A model describes a learned method. A run records what happened.
A result describes what the method produced for particular inputs.**
A scientist should be able to inspect each independently. For example,
the [deposited prediction](evidence/README.md) has identifiable outputs
even though the original weights and execution history are unknown.

ModelMT would let a researcher examine a model, check a proposed use,
request an execution where supported, or open an existing result. A
specialist component could use the same operations. Every task would
declare what its outputs mean and how to check them. The first proposed
task is structural prediction, with independent assessment available
even for structures produced elsewhere.

## What the concepts represent

The names in this table are working vocabulary. The design leaves the
Python types, serialization and package layout open.

| Concept | What it represents | What can change independently |
| --- | --- | --- |
| `Model` | A named family and variant of a learned method, with an explicit revision when selected. It can be described without loading weights. | Several implementations can realize a revision. A provider can publish additional parameter sets. |
| `ProfileCapabilities` | Evidence about a particular task, version, representation and access route. | A saved format may be readable while local inference is unavailable. Suitability for a study requires its own evidence. |
| `ModelAssets` | The identified weights and supporting resources required for one use, with roles and verification evidence. | The files can move. Access to one copy can expire. |
| `ModelRequest` | The caller's task, representation, route, ordered input occurrences, supplied evidence, requested outputs and options. | The same declaration can be checked against different compatible profiles. |
| `RequestResolution` | The selection so far, including the chosen profile, implementation, asset identities and limits. Execution would also require effective inputs and settings. | A change of defaults or assets may require a new resolution of the same request. |
| `CheckedRequest` | The request, its resolution, observations and reasons at check time. | A file can become unavailable while the selection remains the same. |
| `ModelRun` | One logical invocation with a fixed resolution, its planned subsets, attempts, outcomes and the implementation actually observed. | One load can serve several dispatches. Retrying an interrupted subset preserves the run. |
| Import | A reader's examination of supplied artifacts, with their original declarations and the checks performed now. | A new reader can interpret the same bytes differently. |
| `ModelResult` | One immutable task-specific result linked to its origin, subjects, outcomes, native artifacts and limitations. | A run may yield a partial result and a later revision. Each has its own ID. |

The [technology inventory](engine_inventory.md) records leads and their
sources. The [experimental catalogue](model_catalogue.md) exposes reviewed
[profiles](model_taxonomy.md#independent-dimensions) with their task,
representation, implementation or readable format, route and limits.
The [experimental request check](requests.md) records declared input
references, a selected profile and evidence about local resources.
Actual molecular inputs and execution remain unverified.
The [model life cycle](model_lifecycle.md) explains
how a version, a checkpoint and a loaded instance relate.

## Two ways to obtain a result

```text
Caller or specialist                       Existing evidence
        |                                          |
  request + chosen profile                 supplied files + source claims
        |                                          |
  resolve inputs, code and assets          verify with a versioned reader
        |                                          |
  authorized run and attempts              import and verification report
        |                                          |
        +------------ outcomes and artifacts ------+
                              |
                  task-specific result
                     /               \
           direct inspection     specialist analysis
```

Execution records which inputs the implementation actually received.
Import preserves what the source said about its inputs and what the reader
could verify. An imported result can cite a historical run. The reader
must leave missing history unknown. Reopening a previously verified result
adds a read observation and preserves the result's identity. A separate
assessment can also begin with an ordinary molecular system. It needs
neither a prediction record nor a known AI model.

### What consumers receive

Each result identifies its task and result definition, the input or
output occurrences it describes, its origin and the support for each
association. A consumer first checks that the task, representation and
scope fit its question. It can then request the relevant evidence by
identity. A successful read alone cannot establish scientific suitability.

| Result | Information specific to this task | Example of a consumer check |
| --- | --- | --- |
| Structural prediction | Requested samples, candidates, maps, coordinates and scoped confidence. | BindingMT checks the declared partner occurrences before interpreting an interface. |
| Learned representation | Model layer, token or molecular axes, masks and any pooling operation. | ProteinMT could check that a vector refers to the requested sequence positions. |
| Identity proposal | Parent if present, proposed identity, declared constraints and links to any structural samples. | PeptideMT can distinguish two structures of one proposal from two proposals. |
| Property prediction | Evaluated chemical state, endpoint definition, scale or unit, value and missingness per occurrence. | ViableMT can decide whether the endpoint applies to its assay context. |

These are proposed exchanges under the [ownership map](boundaries.md).
The structural [`Prediction` and `Candidate`](native_objects.md) illustrate
one result type. An assessment identifies its own inputs and method.
Neither a property value nor a learned representation needs a dummy
candidate or coordinates. See the [worked cases](architecture_cases.md).

## Dependency direction

```text
Direct callers       Praxis       Domain specialists
        \               |                /
                 ModelMT operations
                 /        |        \
     Public molecular   Result     Technology modules
     tools in MolSysMT  records      /           \
                             File readers     Optional runtimes
```

ModelMT would use public MolSysMT tools for molecular correspondence,
projection and measurement. A consumer may pass a result object or
durable reference. Keep ModelMT independent of the consumer's analysis
modules. External evidence may arrive through Sabueso or an authorized
file import. A reader must not start a discovery request.

Praxis can select an implementation for a protocol. A direct caller can
make the same choice explicitly. ModelMT checks what the selected route
can deliver. Recorda can observe the actual operation. Nextia retains
the project's interpretation. None of those services is required to
inspect a self-contained local result.

## Internal responsibilities

| Area | Owns | Test independently |
| --- | --- | --- |
| Common operations | Request normalization, explicit task and provider selection, shared semantics | Unsupported option rejected without dispatch. Equivalent inputs resolve consistently. |
| Technology module | Native configuration, versioned format interpretation, invocation, specialist outputs | Original files, conflicting metadata, unsupported versions, missing runtime and unexpected artifacts. |
| Scientific records | Identity, input and output associations, statuses, typed values and evidence | Reorder, duplication, failed slots, mismatch and reload without the engine. |
| Assessment | Method-specific comparisons, eligibility, coverage, uncertainty and limitations | Synthetic oracles, reference changes, independent comparison, dependence and missing data. |
| Molecular boundary | Calls into MolSysMT and verifies returned indices and units | Repeated chains, reordered structures, chemistry mismatch, extraction and round trip. |
| Persistence | Integrity, relocation, selective loading, version migration and loss accounting | Swapped files, unknown extensions, corrupt manifest and partial write. |

The diagram describes responsibility rather than a required Python package
tree. Keep public modules such as `modelmt.boltz` and `modelmt.alphafold`
independently usable. Place reusable scientific operations with their
owners. Introduce internal abstractions only after the first two technology
profiles reveal the actual common work.

## Common and specialist calls

The [Python proposal](public_api_design.md#which-api-should-a-caller-use)
shows how a direct user or another component could inspect a saved result,
check a request or own the lifetime of a loaded instance.

The [Rosetta Commons comparison](engine_inventory.md#adjacent-technologies)
suggests three design checks. Following the AtomWorks example, account
for transformations and losses between a MolSysMT representation and
the provider's input. Foundry illustrates how one distribution can
contain several tools with different outputs and assets. For a job
delegated to a workflow such as Chaperone, retain external step and
attempt references. Praxis owns protocol decisions. All three projects
serve as design references and introduce no required dependencies.

Equivalent common and technology-specific calls should resolve to the
same implementation and effective settings. Delegation within a call
must not duplicate work. Compare the actual dispatches to the
[planned batch and retries](architecture_cases.md#one-load-and-two-batches).
Inspection, preflight, rejected requests and reading saved results
invoke no predictor.

Use the [existing single-chain reader](molecular_interchange.md#current-entry-point)
within its supported scope. Preserve an owner's native result when
integrating an existing operation. Require a demonstrated common use
and review the [cost of sharing](scope_review.md#the-next-review-exercise)
before moving any implementation or defining a common base class.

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
