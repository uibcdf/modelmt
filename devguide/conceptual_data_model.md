# Scientific objects and identities

[Guide](README.md) · Proposed concepts, independent of serialization

## What changes when an experiment is repeated?

A **subject** describes the supplied molecular identities. A **request**
declares the scientific task, occurrences of those subjects, evidence and
requested outputs. A **run** is one invocation under a resolved configuration.
An **attempt** records a concrete effort within that run. A **slot** describes
an expected sample outcome. A **candidate** identifies a structural
hypothesis or the reserved place of a failed sample. A **projection** binds
a candidate to one view of its molecular data. An **assessment** makes a
specific claim about one or more models on a declared scope.

```text
subject ── occurrence ── request ── run ── attempt
                                     │        │
                                     slot ── outcomes ── native artifacts
                                               │
                                        usable candidate
                                          /          \
                               molecular view     assessment ── reference(s)
```

A slot can have several attempts. Keep an outcome per attempt and record
which output, if any, fulfilled the slot. Give outputs from separate runs
distinct identities even if their bytes agree. For an import with unknown
run history use an import identity and source locators. Never synthesize
a historical attempt. A newly staged copy retains links to earlier identities
when they can be verified.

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

| Requested slot | Candidate ID | Source locator | Output index | Initial structure index |
| ---: | --- | --- | ---: | ---: |
| 0 | r1-c0 | absent | null | null |
| 1 | r1-c1 | source sample 4 | 0 | 0 |
| 2 | r1-c2 | source sample 1 | 1 | 1 |

A native read in order `[1, 0, 1]` should recover `r1-c2, r1-c1, r1-c2`.
The projection has three structures, two source candidates and one missing
slot in the original request. It supplies no evidence about the independence
of the two samples. Sorting a report changes none of these facts.

See [records](records.md) for failure semantics and [archives](archives.md)
for the proposed storage boundary.
