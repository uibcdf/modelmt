# Provenance, diagnostics and attribution

[Guide](README.md) · Proposed boundaries for Recorda and related tools

The [experimental reader](offline.md#inspect-a-saved-single-chain-archive)
and the Boltz module can return the MolSysMT record of an offline read.
The [delegation review](optional_engine_review.md#recorda-delegation-for-archive-reads)
describes both paths. The [AlphaFold DB receipt](alphafold.md#keep-a-reference-in-another-component)
identifies saved content. Other capture points below remain proposals.

## Three records with different lifetimes

The prediction preserves scientific evidence. An assessment records a
particular interpretation of that evidence. A Recorda operation records
what the calling process actually did. Keep the scientific result usable
when optional capture is off. A journal can reference an archive without
embedding its large arrays, input sequences or private data.

| Observed action | Facts useful to capture | Claim to avoid |
| --- | --- | --- |
| Preflight | Task, selected profile, feasibility, omissions, relevant limits and reasons | That the engine ran |
| Execution | Request and run IDs, actual implementation, verified assets, effective settings, attempt counts, resource outcomes and manifest digest | That a seed guarantees identical outputs |
| Import | Reader revision, source kind, verified scope and unknowns | That we observed the original calculation |
| Molecular projection | Ordered candidate and occurrence references, inventory checks, map digest, output axes, losses and unit conversions | That edited geometry inherited the original assessment |
| Assessment | Candidate and reference identities, endpoint, maps, scope, coverage, exclusions and result digest | That a favorable value authorized scientific use |
| Comparison | Assessment set, dependence, common denominator, eligibility, ties and sensitivity | That repeated presentation increased support |

## Receiving checks

Exercise capture enabled and disabled on the same inputs. Compare the
scientific outputs independently of generated journal IDs. When a common
entry point delegates to a technology module, verify a single logical
run and account for every [batch dispatch and retry](architecture_cases.md#one-load-and-two-batches).
Distinguish preparatory checks and loading a retained result. A
cached result must cite its origin and its reuse, with no duplicate claim
of execution. Preserve failure diagnostics within the requested capture
policy. Reopen the journal in another process and resolve a linked result
from its digest.

The existing [MolSysMT reader tests](https://git.uibcdf.org/MolI/molsysmt/src/commit/121648d181db81272a26846f0fabf99bb18ee77d/tests/build/test_load_structure_prediction.py)
include a bounded Recorda read receipt. ModelMT forwards that receipt.
ModelMT-owned capture and downstream adoption remain open.

## Scientific credit and privacy

Use Ackredit for optional attribution where applicable. Track method,
software, weight release, databases, input structures and original data
credits separately. Keep citations tied to the actual implementation and
data used. A citation is distinct from permission to redistribute.

Use SMonitor for typed diagnostics. Avoid raw sequences, identifying
paths, service tokens, large arrays and confidential payloads in default
messages. A sequence digest can itself reveal identity by comparison.
Apply the same disclosure review to metadata, logs and receipts. A future
service route would need explicit destination, data, purpose, cost and
retention authorization. No server is required for offline use.
