# Result contracts and failure semantics

[Guide](README.md) · Candidate contract for review

A consumer should be able to recover what was requested, what was received,
how to address it, and why a result might be unusable. The following names
are proposed. Existing provider files and the MolSysMT archive retain
their original field names.

## Required information for each kind of result

| Record | Minimum information |
| --- | --- |
| Request | Identity, task, ordered occurrences, supplied evidence and hashes, expected slots, declared chemistry, requested outputs, settings and execution permissions. |
| Run or import | Stable ID, origin kind, source references, implementation and model revisions where known, requested and effective settings, assets, limits and attempts. Keep unknown facts explicit. |
| Candidate row | ID, request slot if known, source identifiers, rank and ranking definition, technical status and reasons, usable output index, coordinates, maps and evidence references when available. |
| Measurement | Definition and version, subject, candidate, axes and direction, unit or scale, values or reference, coverage, missing reasons and source. Preserve raw alongside derived values. |
| Projection | Source candidate IDs, output order, structure and chemical-state indices, original and output maps, omitted fields, reductions, unit conversions and historical observations. |
| Assessment | Assessment ID, inputs, reference versions, selection, correspondence, algorithm, settings, endpoint, eligible and evaluated counts, observations, exclusions, uncertainty, dependence and limitations. |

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

## Independent axes

Use zero-based positions for new array indices. Preserve external identifiers
and their numbering as separately labelled fields. Keep requested order,
source rank, seed, sample index, output index and native structure index
separate. Associate evidence by identity and verified maps. Never attach
scores by the current table order.

A validity check has to establish which candidate a field belongs to.
Equal dimensions only establish shape compatibility. If the source lacks
enough information to prove an association, keep the assertion qualified
as supplied. An import cannot recover missing provider history.

See [confidence](confidence.md), [molecular mappings](molecular_interchange.md)
and [provenance](provenance.md).
