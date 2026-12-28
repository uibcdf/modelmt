# Interchanging methods and comparing collections

[Guide](README.md) · Proposed offline receiving experiment for
[MolI #16](https://git.uibcdf.org/MolI/MolI/issues/16)

## The contract a consuming method needs

A common invocation can identify the request, operation, implementation,
effective inputs, outcome and linked artifacts. The scientific result
needs its own type and version. A structural model, an assessment of that
model and a functional prediction cannot substitute for one another even
if the provider and filenames look alike. Praxis owns protocol binding and
applicability. ModelMT can expose evidence about the capability a caller
selected. It must not silently select a replacement engine.

| Compare before pooling | If different or unknown |
| --- | --- |
| Subject, occurrence, construct and state | Retain separate targets or define an explicitly restricted common scope. |
| Templates, alignments, conditioning, date and information available to the method | Label the different conditions. A protocol comparison can be meaningful while a matched-input claim is unavailable. |
| Observable, geometry, masks, units, score definition, axes and aggregation | Require a demonstrated transformation or compute the same independent endpoint. Otherwise report separate results. |
| Implementation, weights, configuration and resources | Record the contrast and which factors changed. Do not attribute a difference to one factor when several changed. |
| Shared evidence, selection and evaluation procedure | Account for dependence before counting support or estimating uncertainty. |
| Verification, technical support and data permissions | Report these facts independently. They can differ between viewing, reanalysis and fresh execution. |

## Worked substitution on paper

Use two synthetic saved outputs before attempting branded provider parity.
A fixture represents an intentionally chosen property, without claiming
the file is a genuine provider product.

1. Supply one subject and two positions. Profile A returns two token
   scores, `[0.9, 0.5]` on a unit scale. Profile B returns atom scores
   `[80, 100, 50]` on a hundred-point scale with position map `[0, 0, 1]`.
   Give the profiles different native fields and attempt identifiers.
2. A presentation conversion gives A the values `[90, 50]`. An explicit
   within-position mean gives B the same values, but the mean over B's
   three atoms is about 76.67 and the equal-position mean is 70. Equality
   after reduction cannot certify identical estimands. Preserve the original
   definition, weighting and all source values.
3. Omit the second position from B. Retain one common position and the
   missing reason. A whole-target comparison is now incomplete. Swap the
   two occurrences of a repeated subject while preserving the file labels
   and reject the contradictory atom witness. With no independent witness,
   preserve the ambiguity instead.
4. Have a recording substitute for each provider return the corresponding
   artifact through the common call and through its specialist call.
   In this single-attempt example, assert one dispatch per supported
   call, zero for unsupported options and no runtime required during
   readback. Count any [retries](architecture_cases.md#changing-the-weights)
   separately. Change one effective input between calls. The resulting
   difference must be discoverable.
5. Supply a different result type, such as an existing functional
   assessment. A method expecting a structure must reject it before
   molecular projection. Shared receipt fields remain inspectable.

Then repeat on authorized original [Boltz](boltz.md) and
[AlphaFold](alphafold.md) outputs. A shared target, explicit coordinate
maps and a pinned reference are needed to compare independent geometry.
A fresh interpreter should recover both original results without knowing
which one a method preferred. Keep format receiving, execution and
scientific equivalence separate. This trial would contribute the structural
side of the broader MolI comparison. A second scientific owner still
needs to exercise a genuinely different task.

## Collections and recovery

ModelMT should eventually support listing and comparing many saved results,
selectively retrieving observations and resolving dependencies after a
method update. Praxis retains campaign scheduling and scientific choice.
Use small immutable item records and explicit input order. A streaming
consumer needs the eligible inventory, progress, unresolved items and
reasons, not just a stream of successes.

Start with three requests, each asking for two samples. Request A has
two valid candidates and a top-level alias of one. B returns a usable
candidate and a failed attempt for its second slot. C is rejected before
execution. The ledger should show six requested slots, three usable
candidates, one failed slot and two unattempted slots. Count the alias
once as an additional locator. A retry that fills B's second slot adds
one usable candidate and one attempt, preserving the earlier failure.

A restart must distinguish incomplete writes from verified artifacts.
Changing the reference invalidates only dependent assessments. Changing
the input sequence or effective model profile requires a new request or
run as appropriate. Preserve previous results, report cache reuse and
refuse a claimed hit on a mismatched subject, chemistry, conditioning,
implementation or asset digest. A new independent sample needs a distinct
execution identity even if all scientific settings match.

Measure peak memory, temporary disk, input bytes read, time to first result
and total time for listing, one projected candidate, a small pair block and
an entire collection. Double the candidate count at fixed model size and
the token count at fixed candidate count. Check the cost of metadata-only
access separately. A small returned slice from a dense array can still
require a full decode. Keep all performance claims pending measurements.
