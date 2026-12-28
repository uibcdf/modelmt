# Result contracts and failure semantics

[Guide](README.md) · Candidate contract for review

A consumer should be able to recover what was requested, what was received,
how to address it, and why a result might be unusable. The following names
are proposed. Existing provider files and the MolSysMT archive retain
their original field names.

The current [experimental request and resolution](requests.md#which-identity-changes)
cover declarations and selected local prerequisites. The table below
also includes information that would require an actual execution or import.

## Common information

The [conceptual model](conceptual_data_model.md) defines these identities.
Preserve references between records. An import can supply a usable
result with a partial history. Record the reason for each unknown fact.

| Record | Minimum information |
| --- | --- |
| Request | Identity, task, representation, route, ordered occurrences, supplied evidence and hashes, declared chemistry, requested outputs, sample slots where relevant and options. |
| Resolution | Resolution ID, request reference, requested profile, [resolved profile and model revisions](model_catalogue.md#what-to-keep-for-a-profile), selection rule and alias evidence, implementation, [asset identities](model_lifecycle.md#resolve-and-verify-the-assets), limits, effective inputs and settings, transformations and unresolved requirements. |
| Request check | Time, request, resolution, local observations, permission and resource checks, alternatives, reasons and readiness. A later observation can change readiness under the same selection. |
| Run | Run ID, resolution, observed implementation and assets, execution conditions, planned subsets, attempts, failures and any deviation from the resolved request. |
| Attempt | Run reference, attempt ID within the run, subset, ordered occurrences or slots, reason and predecessor for a retry, status and links to outcomes. |
| Import | Import ID, reader revision, source declarations, artifact references, checks performed and limits of historical knowledge. |
| Outcome row | ID within the run or import, input or output scope, slot and attempt where applicable, source identifiers and row positions, status, reasons and references to any outputs or artifacts. |
| Task result | Immutable result ID, predecessor and reason for revision where applicable, task and definition version, origin, ordered outcome references, named outputs and limitations. |
| Output | ID within the result, native name, versioned definition, subject and scope, values or artifact references, evidence for the association, consumed input and field references and any limits on their verification. |
| Measurement | Definition and version, subject, axes and direction where applicable, unit or scale, values or reference, coverage, missing reasons and source. Preserve raw alongside derived values. |

## Referring to an exact result

Scope every source identifier to its issuing owner, schema and source
record. Preserve it verbatim. When combining sources, assign a distinct
reference to each result in the collection and retain its origin and
interpretation. The [eight saved profiles](evidence/model_cases.md#reading-outputs-without-coordinates)
contain only four distinct native IDs across two sets. Both sets also
share the same ordered input manifest. Neither field alone can address
an imported result. Device names can repeat across runs as well.

Use `(result_id, output_id)` to cite one output. A repeated read of the
same interpretation preserves this reference. A [completed retry](architecture_cases.md#reopening-a-partial-result)
or corrected interpretation published after the first result gets a new
result ID. Keep references to the shared original outcomes and artifacts.
The version of a result definition describes how to interpret records.
It cannot distinguish two instances of that definition.

For each output identify the evidence actually consumed, its role and
revision, including any relevant map, mask, asset subset or input view.
Shared facts may be referenced once by several outputs. Record whether
the dependency list is complete, partial or unknown. An incomplete list
cannot establish independence from an omitted input.

For example, after a [contact correction](scope_review.md#proteins), flag
an output known to depend on those contacts. Keep a verified sequence-only
output unchanged. An output with unknown input history needs review.
Apply the same rule to derived results that cite the affected outputs.
The specialist decides what this means for its original claim.

## Additional structural information

| Record | Minimum information |
| --- | --- |
| Structural candidate | Candidate ID within its prediction, original rank and definition when known, links to outcomes, molecular content, maps, quality evidence, eligibility and usable output index where applicable. |
| Projection | Source candidate IDs, output order, structure and chemical-state indices, original and output maps, omitted fields, reductions, unit conversions and historical observations. |
| Assessment | Assessment ID, inputs, reference versions, selection, correspondence, algorithm, settings, endpoint, eligible and evaluated counts, observations, exclusions, uncertainty, dependence and limitations. |

## Representation of saved records

Materialize small records as strict JSON with an explicit schema version.
Use null plus a machine-readable reason for unavailable values. Keep true
zeros. Reject non-finite JSON numbers and duplicate identifiers. Bound all
dense data behind shape, dtype, order, units, axis references and integrity
metadata. Unknown extensions must remain recoverable or be reported as lost.

## What a status means

| Situation | Expected behavior |
| --- | --- |
| Unsupported input, method or option | Reject before launching. Identify the failed capability and input scope. |
| All expected files and maps validate | A candidate is technically usable. Method accuracy and admission remain separate. |
| Requested output never appeared | Keep a missing slot and whatever execution evidence exists. |
| Worker stopped | Preserve the failed attempt, reason and any completed independent samples. A partial file needs fresh verification. |
| A supplied output is inconsistent | Mark it invalid during ingestion with its own reason and retain the evidence. |
| A sealed archive changes | Fail integrity verification before returning the affected result. Do not relabel corruption as an omitted optional metric. |
| Optional metric was never supplied | Keep the usable model and mark that field unavailable. |
| No valid candidates | Retain the entire outcome ledger. A molecular projection must fail explicitly or return a documented empty result with diagnostic rows. |
| No reference or no overlap | Report what could be assessed and why the requested reference comparison was unevaluated. |
| Only part of the requested scope was evaluated | Give counts, masks and exclusions for the full requested scope. Report partial coverage. |
| Evidence output was capped | Track truncation separately from the fraction actually evaluated. |

## Counting and addressing

Expose requested slots, observed attempts, outcome rows, structural
candidates, usable projections and independent evidence groups separately.
Give a count only where the inventory is known. A directory with one
top-ranked file establishes neither how many samples were requested nor
whether they were independent. An empty ledger for an uninspectable
directory cannot support a zero-failure claim.

For structural results use `prediction.outcomes` for diagnosis and
`prediction.candidates` for identified structural models. Follow each
outcome to its candidate when present and use the candidate's maps to
resolve usable coordinates. Preserve rejected
artifacts and original status codes. See the [worked example](conceptual_data_model.md#worked-sample-ledger).
For a [property prediction](architecture_cases.md#a-property-with-no-coordinates),
count input occurrences, distinct evaluated states and available values
per endpoint. A missing structure is irrelevant to that count.

## Independent axes

Use zero-based positions for new array indices. Preserve external identifiers
and their numbering as separately labelled fields. Keep requested order,
source rank, seed, sample index, output index and native structure index
separate. Associate evidence by identity and verified maps. Never attach
scores by the current table order.

A validity check has to establish which subject or candidate a field describes.
Equal dimensions only establish shape compatibility. If the source lacks
enough information to prove an association, keep the assertion qualified
as supplied. An import cannot recover missing provider history.

See [confidence](confidence.md), [molecular mappings](molecular_interchange.md)
and [provenance](provenance.md).
