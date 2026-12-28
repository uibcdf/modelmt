# From a model name to a reproducible record

[Architecture](architecture.md) · Proposed behavior · 27 December 2026

A colleague asks which model produced a score after the software and
weights have both been updated. The result should identify what was used
then, what can be verified today and what would be needed to repeat the
calculation. These questions have different answers.

## Identify the model

Keep the caller's label verbatim. Resolve it within the naming authority
that issued it. Two providers may use the same short name. An alias such
as `recommended` can change. A specific revision should remain addressable
after that change.

| Question | Identity to retain |
| --- | --- |
| Which model did the caller mean? | Issuer or namespace, family, variant, requested label and any explicit revision. |
| Which definition was selected? | Resolved model revision, task, profile revision, selection rule and the evidence supporting that resolution. |
| Which code realized it? | Implementation, distribution or build, adapter revision and access route. For a service, retain the build information it actually discloses. |
| Which parameters and supporting data were selected? | An identified set of assets with the role and expected identity of each member. |
| Which input did the model see? | Supplied and effective representations, transformations, ordered occurrences and any omitted or unresolved evidence. |
| How was the output interpreted? | Native output definition, artifact identity, reader revision, mappings and any derived quantities. |

The family groups related models. A **model revision** is a particular
definition published by its owner. Record how that owner associates
the definition with parameter sets. Some releases identify exactly one
set. Others allow a choice. Where the release fixes its weights,
different bytes contradict that release unless a separately verified
distribution explains the change.

Use the [taxonomy](model_taxonomy.md) to record the source of each fact.
For example, `AF-P52270-F1` version 6 in the [offline study](evidence/README.md)
identifies a deposited entry. Leave the producing checkpoint and runtime
unknown. The installed software cannot supply missing historical facts.

## Inspect support before loading anything

The [catalogue](model_catalogue.md) describes reviewed profiles and
points to their evidence. Browsing can show prior observations. It
leaves unchecked local conditions unknown. A check of the selected
route reports the following separately, with reasons and scope.

- **Described.** The task and its accepted molecular representations,
  output definitions and documented limitations are known.
- **Readable.** A particular reader can interpret a named output format.
  Verification of the supplied files is a further check.
- **Executable here.** The selected implementation, compatible assets,
  runtime and resources have been checked for this request and environment.
- **Authorized.** The requested action, location and data use are permitted.
  Access to a stored result confers no permission to submit its inputs.
- **Scientifically evaluated.** There is evidence for a defined endpoint,
  population and use, with exclusions and a validation owner.

These facts can vary independently. Missing information stays unknown.
Use the [engine checks](engine_integration.md) for the selected route
and the [validation matrix](validation.md) for scientific claims.

## Resolve and verify the assets

The [experimental asset registry](assets.md) verifies the files in one
caller-selected set for a local Python profile. The storage owner manages
custody, distribution and retention. There is no global weight store.
The wider design below also covers compatibility, authorization and
binding files to a future execution.

1. **Identify each role.** Retain the source, revision, expected size,
   digest and permitted use of each checkpoint file, configuration,
   vocabulary or reference resource where applicable. Record the member
   order and combination rule when they affect an ensemble. Distinguish
   several files making up one checkpoint from several checkpoints.
2. **Locate the requested revision.** Resolve each logical reference
   within the allowed storage roots. Keep the location separate from
   identity. Missing, unreadable, unverified and conflicting resources
   need distinct reasons. Report any missing prerequisite to the caller.
   Inspection and preflight must never acquire a substitute.
3. **Check the association.** Compare the exact bytes with independently
   trusted expectations, then verify the role, version and compatibility
   with the chosen implementation. Two files with valid digests can
   still occupy the wrong roles. A digest alone grants no permission to
   load executable content.
4. **Bind the actual use.** Preserve the checked selection with the
   resolved request. Recheck the resources used at execution. If a
   required file changed after preflight, stop before using it. Require
   a fresh resolution for a changed selection. Report which assets were
   observed in use and which were only declared.

An explicitly supported service may withhold checkpoint identities.
Preserve that limitation and the service's own revision claims. Exact
local reproduction remains unverified. A classical assessment can mark
learned weights inapplicable.

### When resources change

If a prerequisite is missing, identify its role, accepted revision,
custodian and the evidence needed to verify it. Acquisition and access
requests go through that owner's approved channel. After the owner
provides a copy, verify it before recording availability. A partial
transfer, two conflicting manifests or a valid copy in an unauthorized
location cannot satisfy the check.

An update adds a separately identifiable set. Preserve references to
the earlier set even when its files must be removed. To return to an
older selection, resolve it explicitly and recheck compatibility, rights
and availability. Retaining its digest allows identification after
removal. It supplies neither the missing bytes nor permission to run.

## Lifetime of a loaded instance

Model and profile descriptions outlive any process. A loaded instance
belongs to an explicit owner for a bounded period. A first implementation
can limit that period to one call, including a batch. Cross-call sharing
requires evidence that the provider can isolate requests and release
resources reliably.

| Event | Required behavior |
| --- | --- |
| Inspect or reject a request | Do not load an instance. A refused request has a diagnostic and no provider invocation. |
| Initialize after authorization | Bind the instance to the verified implementation, adapter, model revision, asset roles and identities, device, precision and load settings. Record any failure and release partially acquired resources. |
| Use again within its lifetime | Verify the binding and current permission. Reset request-specific inputs, outputs and random state as the provider requires. Decline sharing if isolation cannot be established. |
| Change a binding or withdraw access | Stop admitting work on the old instance under the changed conditions. Recheck before any new load. Never relabel resident parameters using a new alias. |
| Complete, cancel or fail | The owner closes its instance and releases resources when work stops. Prevent reuse after an uncertain failure. Report unresolved cleanup explicitly. A borrower releases its claim without closing someone else's instance. |

Count loads separately from calls and results. Reopening a saved result
after the process exits must require no handle to that process.

## Execute or reuse

**Check.** Resolve the explicit choice against the requested task, map
the supplied input occurrences to their effective representations and
report any loss. Reject unsupported inputs, conflicting options or
ambiguous revisions before dispatch. Keep the original request available.

**Invoke.** Recheck permission, availability and resource limits.
Only then initialize or borrow an eligible instance. Record the
resolved settings and actual execution environment.

**Account for attempts.** One logical run keeps one resolution. The
adapter may divide a batch into planned subsets. Identify each subset
by its ordered input occurrences or sample slots. Record each dispatch
as an attempt on that subset, including any retry and its predecessor.
The first dispatch of a second subset is ordinary work. Internal
provider scheduling can remain unknown. Preserve outcomes from earlier
attempts. A changed scientific request gets its own identity. A changed
model, effective input or execution setting requires a new resolution
and run. A new independent invocation always gets a new run.

**Release a result.** Give each immutable result its own ID. A retry
can extend a run whose partial result was already shared. Publish a new
result linked to the earlier one and keep the old references valid.
See the [two views of one run](architecture_cases.md#reopening-a-partial-result).

### What can be reused?

Check current access, the caller's intent, requested scope and completeness
at each level. Record the source and the fact of reuse. Reuse adds no
model run. A request for an independent sample requires a fresh run.

| Reuse requested | Evidence needed | When something changes |
| --- | --- | --- |
| Original output in place of another calculation | Caller allows substitution and required effective inputs, task, model, implementation, assets and settings agree. | A different selection needs a new calculation. Unknown historical facts may permit inspection only. |
| Stored interpretation of an output | Identified raw artifacts, output definition, reader revision, unit conversions, axes, masks and mappings support the requested interpretation. | A correction to a consumed field needs a new interpretation from the retained artifacts, linked to the original. Report missing artifacts if that is impossible. |
| Derived measurement or assessment | The exact consumed outputs, other evidence, reference, method, settings and scope agree under the method's declared invariances. | Reassess affected dependencies. Preserve unaffected siblings and flag incomplete dependency histories for review. |

For example, the [directional PAE control](evidence/README.md#method-and-observations)
gives 11 Å in one direction and 6 Å in the other. A hypothetical reader
fix for reversed axes would affect an assessment using that direction.
An assessment using only unchanged coordinates can stand. Neither case
requires another model invocation.

## Update and retire

| Event | Effect on earlier work | Next use |
| --- | --- | --- |
| An alias moves to a new revision | Keep the original resolution with its run. | A fresh resolution records the new choice. A pinned request still names the original. |
| A provider updates code with identical weights | Preserve both code and parameter identities from the old run. | Recheck implementation compatibility and any affected numerical claims. |
| Files move with unchanged verified contents and roles | Keep the same asset identities. | Check access and the bytes at the new location. |
| A checkpoint is withdrawn or access expires | Preserve permitted metadata, reasons and past verification evidence. | Reassess read and execution rights separately. Never silently replace a retired checkpoint. |
| A reader corrects an axis or unit | Preserve the raw files and prior interpretation. | Create a revised interpretation and flag dependent results for review. |

See the [worked revision example](architecture_cases.md#changing-the-weights)
and [provenance rules](provenance.md) for what a consumer could recover.
