# Public API design

[Guide](README.md) · Illustrative Python only. No names are published APIs.

See [native objects](native_objects.md) for the expected shape, identity,
mutability and failure behavior of each return value. Here `mmt` is an
illustrative import alias.

## Open first, inspect, then project

A common operation returns a scientific result. The user can select a
candidate by identity and cross the molecular boundary explicitly.
The caller supplies a verified manifest location and its expected digest.
The example uses the [worked ledger](conceptual_data_model.md#worked-sample-ledger).

```python
import modelmt as mmt

prediction = mmt.open_prediction(manifest, manifest_sha256=expected)
ledger = prediction.outcomes
models = prediction.candidates
chosen_id = "r1-c2"
projection = prediction.to_molsys(candidate_id=chosen_id, return_report=True)
molecular_system = projection["molecular_system"]
projection_report = projection["report"]
```

The choice of `chosen_id` is made by the caller. If the request has a
single usable candidate, the default projection can return it directly.
For multiple compatible candidates a full projection can preserve all
of them in initial output order. A subset or a single candidate must be
addressable explicitly. A heterogeneous collection requires a selection
or a diagnostic. The initial view never silently picks a winner.

```python
field = prediction.get_confidence(candidate_id=chosen_id, metric="plddt")
first = mmt.assess(projection, reference=copy_a, method=method, scope=scope)
second = mmt.assess(projection, reference=copy_b, method=method, scope=scope)
comparison = mmt.compare([first, second], coverage="common")
```

Here `projection` includes the molecular system and its checked source
report. The operation must verify their continued agreement. If coordinates
change between calls, an unchanged report cannot certify the new model.
A bare molecular input does not prove its source. When provenance is
needed the assessment should accept the candidate reference and mapping
directly, or an explicit link to the verified projection. Check the actual
geometry before attaching any source confidence. An assessment without a
verified link can still report direct observations.

## Generate from supplied identities

```python
request = mmt.check_request(sequence, engine="Boltz-2", **local_options)
prediction, journal = mmt.predict_structure(request, return_recorda=True)
```

Checking a request should expose unresolved requirements and leave the
inputs untouched. Recheck assets and capability at execution. Accept a
sequence supplied directly, an unambiguous sequence form, or a single FASTA
record under the first proposed profile. A sequence needs no accession.
A structure must specify whether coordinates are input evidence or merely
the carrier of a sequence. Additional copies require a declared joint task.

## Specialist entry points

```python
boltz_result = mmt.boltz.open_prediction(boltz_source, profile=boltz_profile)
af_result = mmt.alphafold.open_prediction(af_source, profile=af_profile)
```

A specialist module can expose its own request type, capability checks,
native evidence and an explicit `predict` operation when supported.
A common request and its equivalent specialist request must resolve to
the same implementation and settings. They are alternative ways to invoke
a method. Calling both live would create two runs. Tests should observe
dispatch through a recording substitute.

## Return and failure conventions

- The prediction record is the primary product. Inspecting its ledger
  needs no report flag. The result may contain zero usable candidates.
- The molecular projection returns a MolSys by default. A proposed
  `return_report=True` adds the projection report. A projection with
  no usable output must provide explicit diagnostics.
- Optional `return_recorda=True` would return the ordinary result and
  the actual operation record. The diagnostic report and execution
  journal remain separate. See [provenance](provenance.md).
- Reject corrupt archives, ambiguous identifiers and unsupported inputs
  at the appropriate boundary. Use structured diagnostics with enough
  context to recover. Avoid empty arrays masquerading as successful evidence.

Names, convenience accessors and typing are open to review. The first
acceptance check is the path through a saved result, including the
no-valid-candidate case, before freezing an inference signature.
