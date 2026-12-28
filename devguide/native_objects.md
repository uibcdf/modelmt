# Proposed native objects and their contracts

[Guide](README.md) · Design for review · [Implemented subset](offline.md)

The first delivery would let a user inspect a prediction without a runtime
and assess a structure without a prediction. A user who only needs
coordinates should obtain an ordinary MolSys. The following Python
names make a proposal testable. They do not commit the project to a class
for every concept or a particular serialization.

In the [conceptual architecture](architecture.md), `Prediction` is a
structural task result. A `Candidate` identifies one structural output
within it. Use the [experimental request records](requests.md) for the
shared part of a request. A structural profile can check its own inputs
without introducing a parallel request type. Other tasks can define
their own outputs independently of coordinates.

## What the Python examples share

The [proposed calls](public_api_design.md) use a profile description, a
checked request and a result. Each can be inspected without keeping a
loaded model alive.

| Expression | Contract |
| --- | --- |
| `profile.ref` | Owner, profile ID and revision. `profile.model` retains the separate model identity and any limits on what the reader can establish. |
| `checked.request` and `checked.resolution` | Caller intent and the effective selection so far. `checked.ready` and `checked.reasons` report whether the prerequisites were met at check time. |
| `result.result_id` | Immutable identity of this result. `task`, versioned `definition`, `origin`, `outcomes` and `limitations` describe what it contains. |
| `result.outputs[output_id]` | One named output with its local ID, definition, subject, scope, status, association evidence and value or artifact reference. Unknown IDs fail. |

The [current archive reader](offline.md#inspect-a-saved-single-chain-archive)
uses `(prediction.result_id, candidate_id)`. Here `prediction_id` and
`result_id` identify the same import. The proposed [output reference](records.md#referring-to-an-exact-result)
would add `output_id` for interchange across tasks, including fields
without a structural candidate.

## Public objects

| Proposed type | What one instance represents | Essential access and invariants |
| --- | --- | --- |
| `Prediction` | One imported or generated structural result, including an interrupted result | `prediction_id`, `origin`, optional `request`, `outcomes`, `candidates`, `artifacts` and provider evidence. State the cost of opening the source. |
| `Candidate` | One identified structural proposal | `candidate_id`, `source_ids`, `geometry_ref`, `scope`, `status`, `reasons` and links to native evidence. No valid geometry is implied by a source label. |
| `Assessment` | A method-specific interpretation of a particular geometry on a declared scope | `assessment_id`, subject and reference identities, `method`, `scope`, `coverage`, `observations`, `limitations` and consumed evidence. A different reference gives a different assessment. |
| `Comparison` | A contrast between identified assessments | Ordered inputs, endpoint, effective common scope, original denominators, deltas, ties, incompatible entries and reasons. A missing common scope can be a useful result. |

An initial reader needs only the first two types. The first scientific
delivery should also demonstrate the latter two. A future `ModelCollection`
would index candidate references across predictions and imported structures.
Use ordinary sequences of references until a persistent collection has
demonstrated an independent need. Avoid a second molecular object hierarchy.

## Supporting records

These can be immutable value records. Their initial public construction
may stay with the owning operation.

| Record | Required meaning |
| --- | --- |
| `ModelRequest` | Declared task, representation, route, ordered input references, outputs, evidence and options. |
| `RequestResolution` | Requested and resolved profile, observed provider version when known, asset selection and limits for this request. |
| `CheckedRequest` | Request, resolution, local observations when available, alternatives, readiness and reasons at check time. Preflight cannot grant permission to execute. |
| `Outcome` | Unique row ID, source row ID when supplied, optional slot and attempt, observed status, reasons and optional candidate link. One failed attempt remains visible after a retry. |
| `ArtifactRef` | Logical role, scoped identity, media or encoding, size, locator, expected digest and verification scope. A verified manifest and a verified payload are different assertions. |
| `MolecularMapping` | Source and destination identities, occurrences, named axes, mapping cardinality, unresolved assignments and independent witnesses where available. |
| `ConfidenceField` | Metric definition and scope, named axes, unit or scale, availability, mask, original data or bounded reference, source and declared conversion history. |
| `Observation` | Numeric or categorical result with units, method, direction, eligibility, exclusions and uncertainty where applicable. Source confidence and measured discrepancy have separate identities. |

A native provider extension can retain versioned details without importing
its runtime. Represent unsupported extensions by a reference and explicit
limitations. Loading an object must never execute serialized Python code.
See [records](records.md) and [archives](archives.md).

## Methods and access rules

| Proposed expression | Result | Failure or ambiguity |
| --- | --- | --- |
| `prediction.outcomes` | Immutable sequence of all outcome rows | Unknown historical slots remain unknown. A fully failed request can have rows and no candidates. |
| `prediction.candidates` | Read-only mapping from candidate ID to candidate | Reject duplicate model keys. Do not synthesize a key for a missing model. |
| `prediction.get_mapping(candidate_id=key)` | Native source mapping with named axes | Report ambiguous occurrences. Never use display order to break a scientific tie. |
| `prediction.get_confidence(candidate_id=key, metric=name)` | Scoped field descriptor with explicit availability | Require disambiguation when several scopes or definitions match. Absence of a recognized optional field differs from an unknown metric. |
| `field.read(...)` | Selected values, actual axes, mask, units and provenance | Reject unknown axes, implicit reduction and incompatible units. Bound dense reads. |
| `prediction.to_molsys(candidate_id=key)` | Independent molecular projection | Fail explicitly for an unusable model. A failed source row ID cannot select coordinates. |
| `prediction.to_molsys(candidate_ids=keys, return_report=True)` | Molecular system and projection report in caller order | Reject a simultaneous singular selector. Keep repeated occurrences and refuse incompatible stacking. |
| `mmt.assess(subject, ...)` | One assessment with a declared endpoint | Check the identity of the actual input geometry and prior mapping. Unknown provenance limits the claim. |
| `mmt.compare(assessments, coverage="common")` | Comparison over verified common support | Preserve incomparable entries and original scope. Never rank empty evidence. |

## Mutability, life cycle and cost

- Opening a record verifies its manifest and lists exactly which linked
  artifacts were checked. Before using a lazy payload verify its identity
  and axes. A changed file cannot become the old measurement by keeping
  its name. Record which checks the reader can perform independently.
- Offer metadata-only listing where the reader supports it.
  [Import through MolSysMT](public_api_design.md#open-a-saved-prediction)
  currently materializes each valid candidate and its confidence. Check
  the full cost or decline the import before decoding. Listing the
  resulting ledger should never decode the source again.
- Treat source records as immutable. A [later revision](architecture_cases.md#reopening-a-partial-result)
  gets a new `prediction_id` and links to the old result. Editing a returned MolSys must not
  edit the prediction, another projection or a repeated structure. A
  caller should be able to discard that molecular view and reopen the
  same candidate with the original coordinates.
- Bind an assessment to geometry, chemistry, correspondence, method and
  evidence dependencies. Preserve the historical result when a dependency
  changes. A newly evaluated geometry receives its own assessment.
- Keep file handles and caches out of persistent identity. Provide bounded
  readers for large artifacts and explicit lifetime rules for any resource
  that survives a call. A reopened record resolves references relative to
  its new authorized root. Fail with the unavailable artifact's identity
  when an external dependency cannot be resolved.
- Keep the optional Recorda result separate from these scientific objects.
  A second read may yield a new journal event while identifying the same
  structural candidate.

## Worked trace

Use the [three-slot ledger](conceptual_data_model.md#worked-sample-ledger).
The first source row is `r1-c0` and has no model. The following **proposed**
example takes an explicit manifest and pin from its caller. It depends on
the example's compatible inventories. No ModelMT software is required to
inspect the expected outcomes below.

```python
def inspect_example(manifest, expected_sha256):
    import modelmt as mmt

    result = mmt.open_prediction(manifest, manifest_sha256=expected_sha256)
    by_slot = {row.slot: row for row in result.outcomes}
    assert by_slot[0].candidate_id is None
    assert set(result.candidates) == {"r1-c1", "r1-c2"}
    order = ["r1-c2", "r1-c1", "r1-c2"]
    projected = result.to_molsys(candidate_ids=order, return_report=True)
    rows = projected["report"]["structures"]
    assert [row["structure_index"] for row in rows] == [0, 1, 2]
    assert [row["candidate_id"] for row in rows] == order
    return projected["molecular_system"], result.outcomes
```

This dictionary keyed by slot is valid only for the stated fixture, which
has one outcome per slot. With retries, group outcomes by slot and address
each by outcome ID. Candidate IDs have prediction-local scope. Outside
that result use the pair `(prediction_id, candidate_id)`. A projection
row also needs its output occurrence and structure index. The projected
order above has three rows and two source candidates.

The [projection contract](molecular_interchange.md) governs compatibility.
The proposed `structures` rows are specific to the projection report.
The MolSysMT reader's existing `output_index` still addresses its original
two lists. No change to that reader is implied.
