# Scientific objects and identities

[Guide](README.md) · Proposed concepts, independent of serialization

For the proposed Python representation and a worked projection, see
[native objects](native_objects.md). The [taxonomy](model_taxonomy.md)
distinguishes structural candidates from methods, distributions and weights.

## What changes when an experiment is repeated?

A **subject** describes the supplied molecular identities. A **request**
declares the scientific task, occurrences of those subjects, evidence and
requested outputs. A **run** is one invocation under a resolved configuration.
An **attempt** records a concrete effort within that run. A **slot** identifies
an expected sample in the request, even before dispatch. An **outcome**
links a slot to the observed attempt, diagnostic or supplied artifact.
A **structural candidate** identifies an actual proposed model. It can be
unusable or ineligible for a particular calculation. A **projection** binds
a candidate to one view of its molecular data. An **assessment** makes a
specific claim about one or more models on a declared scope. A project's
decision to consider a model is a separate role owned by Nextia.

```text
subject → occurrence → request → slot
                          ↓        ↓
                         run     outcome ← imported evidence (optional)
                          ↓        ↑
                        attempt ───┘
                                   ↓
                    candidate when a model exists
                         ↙                 ↘
              molecular view          assessment ← reference(s)
```

One attempt may produce outcomes for several slots. A slot can receive
several attempts. Preserve each relationship and which output, if any,
fulfilled the request. Two locators for the same verified sample can be
aliases. Two independent runs yielding identical bytes still have distinct
origins. Without evidence of a shared origin retain the uncertainty.

A supplied model can have an import identity and no known run, slot or
attempt. Preserve native locators without inventing the missing history.
If even the existence of coordinates is unverified, retain the artifact
and diagnostic without claiming a model.

| Change | Preserve | Create or record |
| --- | --- | --- |
| Move a verified archive | Candidate, artifact digest and known origin | New location and read observation |
| Retry a failed worker | Request and requested slot | Attempt and reason, retaining the failure |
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
