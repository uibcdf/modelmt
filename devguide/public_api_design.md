# Using ModelMT from Python

[Guide](README.md) · Proposed interface for review · Updated 29 December 2026

**Start with the evidence you have.** Someone with a saved result can
inspect it directly. Someone planning a calculation can first find a
suitable model and check the cost and prerequisites. A domain component
can take either path and pass on an exact reference to its evidence.

The [saved prediction](#open-a-saved-prediction), [catalogue](#find-and-select-a-model),
[request check](#check-a-request-and-run-it-once) and [archive inspection](#technology-modules-and-diagnostics)
examples use `modelmt.experimental`. Examples using `mmt` below illustrate
the **proposed** public interface. See also
[offline operations](offline.md), [asset verification](assets.md),
[request checks](requests.md) and [provider inspection](providers.md)
for the current `modelmt.experimental` namespace and its narrower
signatures. The [four offline cases](evidence/model_cases.md) used existing
tools and invented records. The [implementation plan](implementation_plan.md)
starts with a structural reader and independent assessment. The broader
operations below are questions for that design review.

## Which API should a caller use?

For a working entry point, start with [`modelmt.experimental.assist`](assistance.md).
It combines the current catalogue and review guides, explains the scope
of each route and can report the result of an explicit software check.
The [seven experimental modules](technologies.md) also expose these
operations for a known technology. The table below includes future work.

**The task defines the operation. The profile identifies the route and
its limits. The family module explains native details.** A scientist and a
MolSysSuite component should be able to make the same calls directly.

| Decision | Common API | Family module |
| --- | --- | --- |
| Find and inspect a model | List matching [profiles](model_catalogue.md), resolve one revision and report evidence for its route. | Explain native options, version limits and unsupported combinations where these need interpretation. |
| Read a saved result | Verify the source, retain every outcome and expose the task's values, axes, units and mappings. | Associate native files with samples and preserve source labels, ranking rules and omissions. |
| Check or execute a request | Preserve intent, resolve the selection and report refusals. A future run would record attempts and return the task result. | Validate native settings and translate inputs for the selected implementation. Invoke it only on a qualified execution route. |

One [profile](model_taxonomy.md#independent-dimensions) covers a task,
representation, access route and implementation or readable format.
Group related profiles by family. Keep the selection explicit even
inside a family module when several routes fit. A new checkpoint or
distribution can reuse that module. Add a specialist operation when a
caller needs a [native distinction](operations.md#which-surface-should-own-a-new-operation)
that the shared task cannot express. Both entry points should use one
implementation for the work they share.

Keep [domain decisions](#what-a-specialist-would-check) with the caller.
For example, a future joint prediction would need explicit partner
occurrences and mapped evidence from ModelMT. BindingMT would use those
records to evaluate an interface. Two batch entries alone cannot express
that joint request.

## Open a saved prediction

The current [single-chain reader](offline.md#inspect-a-saved-single-chain-archive)
accepts a local `molsysmt.structure_prediction@1` archive for Boltz-2.
Keep the manifest SHA-256 independently of the archive. The sender
also records `(prediction.result_id, candidate_id)` for the selected
candidate. A receiver can check that reference before using a value.

```python
import modelmt.experimental as api


def receive_prediction(manifest, expected_sha256, reference):
    result_id, candidate_id = reference
    prediction = api.open_prediction(manifest, manifest_sha256=expected_sha256)
    if prediction.result_id != result_id:
        raise ValueError("Unexpected result")
    for row in prediction.outcomes:
        print(row.slot, row.source_id, row.status, row.candidate_id, row.reasons)
    field = prediction.get_confidence(candidate_id=candidate_id, metric="plddt")
    projection = prediction.to_molsys(candidate_id=candidate_id, return_report=True)
    return prediction, field, projection
```

Only valid slots have a usable `row.candidate_id`. To inspect an import with no
usable coordinates, read `prediction.outcomes` directly after opening
it. Missing, failed and invalid slots retain their source IDs and reasons.
[MolSysMT's reader](molecular_interchange.md#current-entry-point) loads
all valid coordinates and confidence fields on import.
Each projection copies one candidate into `projection["molecular_system"]`.
Its `projection["report"]` links that geometry to the source output.
The [multi-candidate projection](native_objects.md#worked-trace) remains
a design example.

The result ID identifies this import. Keep the reader revision and
`prediction.report["provenance"]`, which can be `None`. Passing
`return_recorda=True` to `open_prediction` returns the prediction and
a [record of the read](optional_engine_review.md#editable-reader-check).
The original model run can remain unknown. See the
[relocation and substitution checks](evidence/README.md#saved-sample-references).

### Ask how the reference changes the answer

Today's [assessment](offline.md#compare-explicitly-mapped-sites) takes
two single-frame systems, their identifiers and explicit site matches.
The projection-based calls and shared coverage comparison below are
**proposed**.

```python
import modelmt as mmt

first = mmt.assess(projection, reference=copy_a, method=method, scope=scope)
second = mmt.assess(projection, reference=copy_b, method=method, scope=scope)
comparison = mmt.compare([first, second], coverage="common")
```

Verify the actual geometry against the projection report before using a
source association. An edited MolSys can still be assessed on its own.
Keep the two references and original denominators visible even if there
is no common support. The [two-copy study](evidence/README.md) illustrates
why. Neither operation needs a predictor.

## Find and select a model

Suppose a scientist wants to compare the software evidence for two
implementations of the same model. This example uses the
[experimental catalogue](model_catalogue.md).

```python
import modelmt.experimental as catalogue

choices = catalogue.list_profiles(
    task="structure_prediction",
    representation="protein_sequence",
    route="local_python",
)
for choice in choices:
    print(choice.ref, choice.model, choice.distribution, choice.evidence)
```

This returns the `boltz` and `boltz-community` profiles without probing
either installation. Each `ref` includes the profile owner, ID and revision.
Searching by `family="Boltz"` alone also returns the saved archive.
The name `Boltz-2` therefore leaves three choices. The suffix `@1`
identifies a profile revision. The producing checkpoint can remain unknown.
Another caller can retrieve the same profile without depending on listing
order and can require the same task and route.

```python
chosen_ref = "modelmt/boltz-2-community@1"
profile = catalogue.get_profile(
    chosen_ref, task="structure_prediction", route="local_python"
)
support = catalogue.get_capabilities(profile)
print(profile.model, profile.task, profile.route)
print(support.readable, support.executable, support.reasons)
```

`get_profile` requires one exact reference. A `ProfileLookupError` gives
the alternatives when available. `get_capabilities` checks only the
requested route. Here `support.provider` reports the local observation
and `support.executable` stays false. Permission and validation remain
[separate questions](model_lifecycle.md#inspect-support-before-loading-anything).
Neither call initializes a model, fetches assets or submits data.
To inspect a local copy of a file set, see the [runnable registry example](assets.md#try-the-example).

### What can an audit establish?

Start with the claim and identify the evidence a caller can check today.

| Claim | Experimental evidence | Limit |
| --- | --- | --- |
| This installation exposes a particular implementation. | `get_capabilities(profile)` reports the [provider observation](providers.md) for a local Python profile. | Installed software cannot identify the producer of an old result. |
| These local assets match the selection. | `verify_assets` checks a pinned [registry entry](assets.md) by file role, size and digest. | Matching bytes leave compatibility and permission open. |
| This request fits the profile. | `check_request` records the declaration, selection, limits and reasons. | Input references are opaque. Execution remains unavailable. |
| This value belongs to this imported candidate. | [Open the pinned archive](offline.md#inspect-a-saved-single-chain-archive) and check the outcome, mapping and confidence field. | The association holds within that import. Scientific agreement needs an [independent assessment](assessment.md). |

Keep the subject, evidence, scope and reasons for each finding. Local
observations also need the environment and time. Preserve unknowns
separately from failed checks. A future audit report could collect
these [independent findings](model_lifecycle.md#inspect-support-before-loading-anything).
The [runnable audit](requests.md#audit-one-request-across-four-checks)
assembles four observations from the public request checks. The
experimental API has no `inspect_model` or `audit_model` call.

## Check a request and run it once

Check one declaration against the two local Boltz profiles. This example
uses an invented input reference and needs no model files.

```python
import modelmt.experimental as api

request = api.ModelRequest(
    task="structure_prediction",
    representation="protein_sequence",
    inputs=("example/A",),
    outputs=("coordinates", "pae"),
)
original = api.check_request(request, profile="modelmt/boltz-2-original@1")
community = api.check_request(request, profile="modelmt/boltz-2-community@1")
assert original.request.request_id == community.request.request_id
assert original.resolution.resolution_id != community.resolution.resolution_id
for checked in (original, community):
    assert not checked.ready and "no_execution_adapter" in checked.reasons
    print(checked.resolution.requested_profile, checked.reasons)
```

The [request](requests.md#which-identity-changes) keeps the caller's
intent, including any declared evidence. Selecting a different profile
changes the resolution. Each check is a new observation. All current
profiles return `ready=False`.

### Proposed execution

A future executor would also need verified effective inputs, asset roles,
defaults, omissions and resource estimates. The [initial Boltz proposal](boltz.md#proposed-first-live-boundary)
includes a local alignment checked against the supplied sequence.

For a single chain, a sequence or one FASTA record needs no accession.
When a structure carries a sequence, require the role of its coordinates.
A second participant requires a joint profile. A batch preserves repeated
input occurrences. Reject an empty execution request, an ambiguous choice
of weights or an unsupported representation. A missing prerequisite gives
`ready=False` and identifies what needs attention. Checking performs no
acquisition or inference.

`mmt.run(checked)` would execute the task defined by the selected profile.
`predict_structure` adds a structural task check and returns a `Prediction`
through that same operation. Recheck mutable inputs, permissions, device
limits and [verified asset bindings](model_lifecycle.md#resolve-and-verify-the-assets)
before use. A stale check cannot authorize execution or change the model
by following an updated alias. A new invocation requests a new run.
A caller seeking an earlier result opens it explicitly.

### Who releases the model?

By default the call owns the load and release, including a whole batch.
A result must remain usable after release. Count each provider dispatch
and retry within the run. Record failures and any verified partial results.
A provider that raises for the entire batch cannot promise partial outputs.

For a profile that has demonstrated safe reuse, a component could request
an explicit lifetime. The following is a separate alternative for **two**
compatible, independently checked requests.

```python
def run_pair(first, second):
    with mmt.load_model(first) as instance:
        a = mmt.run(first, instance=instance)
        b = mmt.run(second, instance=instance)
    return a, b
```

Entering the context acquires one verified instance. Loading alone starts
no run. Each call borrows the instance, verifies compatibility and resets
request-specific state. Refuse a mismatched, closed or invalidated instance
before dispatch. Never load a replacement implicitly. The owner releases
on success, failure or cancellation. Initialization must clean up partial
allocations. Preserve the original failure and report any cleanup failure.
Keep this option unavailable until [isolation and release](model_lifecycle.md#lifetime-of-a-loaded-instance)
are demonstrated. No global model cache is required.

## Save a result and recover one output

**Proposal.** Neither `save_result` nor `open_result` is available.
Use the [experimental reader](#open-a-saved-prediction) for the supported
structural archive. The [review reader](reports.md) reopens a separate
`modelmt.review@1` document and checks an output reference. There is no
generic reader for another component's report.

The caller chooses an ID from `result.outputs`. For a structural candidate
this could be `prediction.candidates[chosen_id].output_id`. Keep the
result and output IDs together even when two outputs have identical
names, subjects or values.

```python
output = result.outputs[chosen_output_id]
reference = (result.result_id, output.output_id)
receipt = mmt.save_result(result, destination)
```

Keep the [receipt](archives.md#integrity-and-replay) in a trusted location.
It records `manifest`, `manifest_sha256`, `result_id` and any external dependencies.
Saving preserves the supplied result, original artifacts where permitted
and verification limits. A failed write leaves no completed receipt.
The receiver gets the current path, the retained digest, the reference
and its own requirements for this use.

```python
def receive(manifest, expected, reference, *, task, definition, subject, scope):
    result_id, output_id = reference
    saved = mmt.open_result(manifest, manifest_sha256=expected)
    if saved.result_id != result_id or saved.task != task:
        raise ValueError("Unexpected result or task")
    output = saved.outputs[output_id]
    observed = (output.definition, output.subject, output.scope)
    if observed != (definition, subject, scope):
        raise ValueError("Unexpected output definition, subject or scope")
    return output
```

This consumer checks the saved [reference](records.md#referring-to-an-exact-result)
before interpreting a value. `outputs` is a read-only mapping of local
IDs to descriptors. A missing key is an error. A known but unavailable
field has a status and reason. A zero is a value. Here `definition` is
versioned and `scope` includes the expected occurrence when applicable.
Check units, masks, association evidence and limitations before use.
A descriptor can refer to a bounded read of a verified artifact.

`open_result` reopens a sealed result without the original runtime,
weights, catalogue or network. A new read preserves its ID. A completed
retry or corrected interpretation has its own ID linked to the prior
result. `open_prediction` requires a structural result. For an external
archive it performs an import and records the reader's checks. Opening
a saved ModelMT prediction preserves that earlier import. The archive
test exercises MolSysMT's existing format. The proposed save and reopen
operations define no new file format.

### What a specialist would check

| Caller | Evidence to request | Decision left to the caller |
| --- | --- | --- |
| PeptideMT | Parent and proposed identity, constraints and associated structures | Decide whether a proposal fits the design brief. Two structures of one child count as one proposal. |
| BindingMT | Joint task, partner occurrences, candidate ID, atom maps and directed pair fields | Reject switched partners or retain an unresolved assignment. Interpret binding separately. |
| ProteinMT | Model revision, layer, token map and positional coverage | Decide whether two of three positions suffice. Equal pooled vectors can hide different local values. |
| ViableMT | Execution, input occurrence, evaluated state and native endpoint definition | Decide which fields apply. Preserve eight saved results even when their native IDs repeat. |

These are [proposed exchanges](boundaries.md). The [ViableMT evidence](evidence/model_cases.md#reading-outputs-without-coordinates)
uses its existing public reader. A caller can also pass a verified object
in memory and check the same references without a save cycle. ModelMT
needs no import of a caller's analysis modules.

## Technology modules and diagnostics

Consider [Boltz sample associations](boltz.md#artifact-associations).
Which coordinate file, confidence summary and optional arrays belong
to this sample, and what evidence establishes the link?

For the existing `molsysmt.structure_prediction@1` route, [open the
pinned archive](offline.md#inspect-a-saved-single-chain-archive) once.
The [example receiver](evidence/receive_sample.py) uses the resulting
`Prediction` and the sender's `(result_id, candidate_id)` reference.
MolSysMT supplies the artifact roles and digests in its report. From
the source checkout, pass the reference retained by the sender.

```python
from devguide.evidence.receive_sample import inspect_archived_sample

sample = inspect_archived_sample(prediction, reference)
print(sample["rank"], sample["artifacts"]["confidence"]["sha256"])
print(sample["ptm"].value, sample["pae"].status)
```

In the [synthetic archive test](evidence/README.md#saved-sample-references),
two valid candidates share a coordinate digest and have different
confidence files. Selecting by digest alone would lose that distinction.
Reordering the manifest and pinning the changed bytes produces a different
import even if the candidate ID and value survive. Check the result ID
before using the local key. The receiver performs this check before
requesting any confidence field. Lookups use the already loaded result.

To detect a mistake that predates the manifest, the [source comparison](evidence/README.md#associations-before-archiving)
uses a separate record of the expected files, maps and values. The
comparison is specific to the example. An archive digest alone cannot
establish the original sample associations.

### When would Boltz need its own operation?

The example needs knowledge of the MolSysMT report format. A reusable
lookup of those fields would belong with the archive reader. Test an
[original Boltz export](boltz.md) separately. A proposed
`modelmt.experimental.boltz.inspect_sample` would be justified if callers
also need to interpret native sample labels, ranking rules or conflicting
associations across original files. Preserve unknowns such as generation
order when only rank is available. Keep the existing import usable
without either Boltz distribution.

For [AlphaFold DB](alphafold.md#alphafold-db-receiving-case), Sabueso
already reads the deposit. A native AlphaFold operation would need its own
use case, such as distinguishing a top-ranked copy from a new sample in
an [AlphaFold 3 export](alphafold.md#alphafold-3-receiving-design).
The current [Boltz and AlphaFold modules](technologies.md#choose-the-entry-point)
expose the reviewed profiles. Boltz also delegates to the existing archive
reader. Neither module handles original exports.

### How to check both entry points

Where both APIs expose an operation, compare equivalent inputs with a
[recording substitute](provider_comparison.md#worked-substitution-on-paper).
Require equal effective settings, scientific values and diagnostics for
the same fixture. Preserve separate invocation IDs. Check each call
against its planned batches and retries. Require zero predictor calls
for inspection, refusal or readback. Calling both live would create two
runs.

The scientific result includes outcomes and limitations without a flag.
`return_report=True` on projection adds the mapping report.
`return_recorda=True` on an instrumented operation would return
`(ordinary_result, journal)`. Retain [typed diagnostics](provenance.md)
for unsupported options, incompatible versions, verification failures and
runtime errors. An invalid source row may be evidence in an import.
Corruption of an already sealed artifact must fail verification.

## Checks before publishing names

- Use the [four-slot archive](evidence/model_cases.md#reading-the-structural-records)
  to recover slots `2, 1, 2`, the real zero and the absent field. Repeat
  with zero usable candidates and a corrupted manifest.
- Use [two issuers and a moving alias](architecture_cases.md#changing-the-weights)
  to test ambiguous selection, a changed asset after checking and reopening
  without any current catalogue. Require zero dispatches on refusal.
- In the two-request example count one load, two successful runs and one
  release. Repeat with cancellation, failed initialization, a changed
  binding and a second call after release.
- Ask an independent consumer to reject the wrong saved result even when
  the output ID and value match. Repeat with a different task and the
  [earlier partial result](architecture_cases.md#reopening-a-partial-result).
  Record which operations the consumer actually needs before fixing names.
