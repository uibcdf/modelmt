# Reference use cases

[Guide](README.md) · Acceptance scenarios

## Reassess an existing prediction

A scientist has a deposited model and two experimental copies. Pin the
source, identify the shared observation scope, compare against each copy
and repeat on shared pairs. Reordering the reference list should reorder
only the results. Keep estimates and reference observations separate.
The [TcTIM study](evidence/README.md) exercises this question with existing
tools. Restoring a ModelMT assessment from an archive remains future work.

## Recover an interrupted request

A three-slot archive contains two valid candidates and one failure.
Read it on a machine without the engine. List all three outcomes and
recover the two molecular structures. Sort the displayed candidates, then
request the second, first and second usable structures in that order.
Verify their IDs, maps and confidence axes. Repeat with no usable outputs.
The ledger must remain available independently of projection.

## Follow two copies of the same protein

BindingMT supplies two distinct occurrences of the same sequence. A
provider gives them different output labels. Store the identity mapping
and atom-level witnesses, then change the display order. BindingMT must
recover the same partners and ModelMT must retrieve both oriented error
blocks. Switch just the occurrence map while preserving original atom
evidence. Reject contradictory assignments. When neither source nor
geometry distinguishes the assignment, report ambiguity. A permissible
symmetry in an assessment must not erase a supplied occurrence label.

## Reuse a model after molecular editing

A caller extracts a domain, reconstructs one missing segment in MolSysMT
and compares the result with an independent observation. Track the
retained and added atoms, input confidence and geometry lineage. An added
atom has no direct source confidence. The original whole-model score still
answers a historical question. The updated assessment belongs to the new
geometry, with an explicit overlap denominator.

## Compare methods fairly

One implementation used templates and a supplied alignment. Another
used the sequence alone. Compare the same eligible targets and observable
regions under a documented information budget. Report missing predictions,
correlated evidence and paired differences. Repeating the same candidate
in a second archive must not increase independent support. The experiment
tests a protocol under stated conditions. A general superiority claim would
require a [separate benchmark](scientific_benchmarks.md).

## Receive a model without confidence files

Start with a comparative structure and an explicit map to an observation.
Compute a reference comparison and eligible geometric checks. Remove the
reference and repeat. Internal checks can still be reported. Reference
agreement becomes unavailable. The lack of provider confidence cannot be
interpreted as a zero score or a technical failure of the molecular input.
