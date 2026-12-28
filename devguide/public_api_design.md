# Using ModelMT from Python

[Guide](README.md) · Proposed interface for review · 27 December 2026

**Start with the evidence you have.** Someone with a saved result can
inspect it directly. Someone planning a calculation can first find a
suitable model and check the cost and prerequisites. A domain component
can take either path and pass on an exact reference to its evidence.

The Python below illustrates the **proposed** public interface except for
the [runnable catalogue example](#find-and-select-a-model). See also
[offline operations](offline.md), [asset verification](assets.md),
[request checks](requests.md) and [provider inspection](providers.md)
for the current `modelmt.experimental` namespace and its narrower
signatures. The [four offline cases](evidence/model_cases.md) used existing
tools and invented records. The [implementation plan](implementation_plan.md)
starts with a structural reader and independent assessment. The broader
operations below are questions for that design review.

## Open a saved prediction

In the [three-slot example](conceptual_data_model.md#worked-sample-ledger),
one slot failed and two candidates survived. The caller supplies the
path and an independently retained digest, then chooses a candidate by ID.

```python
import modelmt as mmt

prediction = mmt.open_prediction(manifest, manifest_sha256=expected)
for row in prediction.outcomes:
    print(row.slot, row.status, row.candidate_id, row.reasons)

chosen_id = "r1-c2"
field = prediction.get_confidence(candidate_id=chosen_id, metric="plddt")
projection = prediction.to_molsys(candidate_id=chosen_id, return_report=True)
molecular_system = projection["molecular_system"]
projection_report = projection["report"]
```

The ID above belongs only to that example. The ledger includes missing
and invalid slots even if `prediction.candidates` is empty. A projection
with no usable coordinates fails with reasons. Multiple compatible
candidates can be projected in caller order, including repeats. See the
[worked trace](native_objects.md#worked-trace). Never select a winner by
file order or assign confidence by position in the ledger.

For a `molsysmt.structure_prediction@1` archive, delegate to
[MolSysMT's reader](molecular_interchange.md#current-entry-point) with
`return_report=True`. Use each valid row's `output_index` for both lists.
This route loads coordinates and confidence during import. Expose that
cost and decline work outside the budget. Metadata-only browsing of large
archives needs a reader that supports it.

### Ask how the reference changes the answer

```python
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
The remaining examples return to the proposed interface.

## Check a request and run it once

For a working example, [check a request with repeated input references](requests.md).
The current `modelmt.experimental.check_request` accepts a `ModelRequest`,
stores declared evidence on that request and returns `ready=False` with
reasons. The following proposed extension would accept molecular inputs
and execute a checked request. Neither feature is available today.

```python
def predict(sequence, profile, *, evidence, assets, limits):
    checked = mmt.check_request(
        sequence, profile=profile, evidence=evidence, assets=assets, limits=limits
    )
    if not checked.ready:
        raise ValueError(checked.reasons)
    return mmt.predict_structure(checked)
```

Here the caller chooses how to handle a refusal. `check_request` keeps the
original request, the resolution so far and structured reasons. Inspect
`checked.resolution` for the effective inputs, versioned implementation,
asset roles, defaults, omissions and resource estimates. The profile
defines accepted evidence and settings. For the [initial Boltz proposal](boltz.md#proposed-first-live-boundary)
these include a local alignment checked against the supplied sequence.
The example supplies no model assets and asserts no live support.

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

```python
boltz_result = mmt.boltz.open_prediction(boltz_source, profile=boltz_profile)
af_result = mmt.alphafold.open_prediction(af_source, profile=af_profile)
```

These imports concern original files supplied with their source evidence.
Preserve unknown history. A technology module can expose native controls
outside the shared task. Compare common and specialist calls on equivalent
inputs with a [recording substitute](provider_comparison.md#worked-substitution-on-paper).
Require equal effective settings and the same planned dispatches per call.
Calling both live would create two runs.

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
