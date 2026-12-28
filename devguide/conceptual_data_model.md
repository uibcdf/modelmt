# Requests, outcomes and scientific identities

[Guide](README.md) · Proposed concepts, independent of serialization

The [architecture](architecture.md) describes the model and its uses.
This page follows the identities needed to explain a particular result.
The [native objects](native_objects.md) illustrate the structural case.

## From an input occurrence to an output

A **subject** describes the supplied molecular identity or identities.
An **occurrence** identifies one use of a subject, including its role
and context. An input can appear twice in a batch or several times in
one complex. Equal molecular content cannot distinguish those occurrences.

A **request** declares the task, ordered occurrences, evidence, requested
outputs and constraints. A **resolution** records the selected model,
implementation, assets and effective inputs for that request. A **run**
is one logical invocation under a fixed resolution. An **attempt** records
one dispatch for all or part of that run. An **import** records the examination
of existing outputs, even if the request and run are unknown.

An **outcome** records what happened, including an explicit failure or
an unmet request. Link each outcome to the relevant occurrences, attempt,
expected sample and supplied artifacts wherever known. A **result**
preserves an immutable view of those outcomes and their task-specific
meaning. Use [output references](records.md#referring-to-an-exact-result)
to follow each dependency across result revisions. For instance,
a scalar may concern the whole request, a particular occurrence or one
output sample. Preserve the scope given by the source.

| To find | Follow | Why the distinction matters |
| --- | --- | --- |
| The weights behind a value | Output → origin → run and resolution, or the import's source evidence | A current default cannot establish a past selection. |
| Which input received a value | Output → occurrence → original and evaluated subject | A batch can repeat the same molecule in separate contexts. |
| Which structures belong to a proposal | Proposal → child identity → structural candidates | Several conformations can describe one child. |
| Why no value is available | Requested output → outcomes and diagnostics | A failed attempt, unsupported field and unavailable artifact call for different responses. |

See the [worked cases](architecture_cases.md) for concrete counts and
counterexamples. Keep a project's decision to consider a result separate
from the scientific record. Nextia owns that project role.

## Structural predictions

A **slot** identifies an expected structural sample before dispatch.
A **structural candidate** identifies an actual proposed model. It can be
unusable or ineligible for a particular calculation. A **projection** binds
a candidate to one view of its molecular data. An **assessment** makes a
specific claim about one or more models on a declared scope.

```text
subject → occurrence → request → resolution → run → attempt
                          ↓                            ↓
                         slot ────────────────────→ outcome ← import
                                                       ↓
                                    candidate when a structure exists
                                         ↙                      ↘
                                 molecular view            assessment ← reference(s)
```

One attempt may produce outcomes for several slots. A slot can receive
several attempts. Preserve which output, if any, fulfilled each slot
within each run. Two locators for the same verified sample can be
aliases. Two independent runs yielding identical bytes still have distinct
origins. Without evidence of a shared origin retain the uncertainty.

A supplied model can have an import identity and no known run, slot or
attempt. Preserve native locators without inventing the missing history.
If even the existence of coordinates is unverified, retain the artifact
and diagnostic without claiming a model.

| Change | Preserve | Create or record |
| --- | --- | --- |
| Move a verified archive | Candidate, artifact digest and known origin | New location and read observation |
| Retry a failed worker under the same resolution | Request, run, slot and any published partial result | Attempt and reason, retaining the failure. Give an updated result its own ID. |
| Repeat a calculation independently | Subject and equivalent request if applicable | Run, attempts and candidate identities |
| Display the same candidate twice | Original candidate | Two occurrences in a projection |
| Permute atoms | Candidate origin | A checked new atom mapping |
| Refine coordinates | Parent evidence | Derived model with edited scope and new geometry identity |
| Change reference, eligibility rule or correspondence | Original candidate and assessments | New assessment or separate decision, as appropriate |

## Identity checks

Keep distinct fingerprints for the supplied source bytes, normalized
molecular identities, occurrence assignments, effective inputs, coordinate
content, settings and artifacts. A coordinate match cannot prove sequence
identity or authorship. File hashes do not identify independent evidence.
Use exact bytes for file digests. Define normalization and schema version
before comparing semantic digests.

A FASTA header may be meaningful provenance while two headers have the
same target sequence. Conversely, an accession can refer to a different
sequence revision. Preserve the exact submitted letters, construct range,
modifications and molecular state where known. Use an explicit unknown for
an unstated state. Do not infer it from a matching name.

## Worked sample ledger

A request has three slots. The first failed. The second and third yielded
compatible molecular inventories. The provider sorted the two available
outputs independently of our request.

| Requested slot | Source row ID | Structural candidate | Source locator | Output index | Initial structure index |
| ---: | --- | --- | --- | ---: | ---: |
| 0 | r1-c0 | null | absent | null | null |
| 1 | r1-c1 | r1-c1 | source sample 4 | 0 | 0 |
| 2 | r1-c2 | r1-c2 | source sample 1 | 1 | 1 |

The source row ID can be the original `candidate_id` from
`molsysmt.structure_prediction@1`. Preserve it verbatim, even on failure.
An absent model gets no structural identity by virtue of having a reserved
ID. In this example the two available models use the same values as
their source row IDs. That convenience is not an identity rule.

A native read in order `[1, 0, 1]` should recover `r1-c2, r1-c1, r1-c2`.
The projection has three structures, two source candidates and one failed
slot in the original request. It supplies no evidence about the independence
of the two samples. Sorting a report changes none of these facts.

See [records](records.md) for failure semantics and [archives](archives.md)
for the proposed storage boundary.
