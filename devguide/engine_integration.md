# Engine integration and execution policy

[Guide](README.md) · Proposed application of the
[optional engine contract](https://git.uibcdf.org/MolI/MolSysSuite/src/commit/e0685579f48ba90cfea17d23f1df297fd62957cc/devguide/optional_engine_integration.md)

See the [source integration review](optional_engine_review.md) for the
current offline operations and their tested dependencies. The experimental
[provider inspection](providers.md) covers local Python package identity.

## Capability is a set of facts

The [catalogue](model_catalogue.md) describes a profile and its evidence.
The [model life cycle](model_lifecycle.md) separates that description,
the selected implementation and assets, a loaded runtime and the evidence
of use. A profile reports the support an implementation can demonstrate.
Praxis owns protocol selection and method applicability for a study.

Distinguish the scientific method, model family and revision, implementation
and distribution, weights or service release, access route, molecular task,
accepted inputs, supported outputs and evidence level. A successful import
or one readable file cannot qualify another route.

| Route | Required evidence before claiming support |
| --- | --- |
| Saved results | Version identification, parser dependencies, file integrity, independent output associations and documented import losses. |
| Local Python provider | Distribution and imported module origin, compatible active environment, dependencies, asset inventory, supported task and observed execution. |
| Executable | Verified executable identity and version, argument semantics, local files, bounded invocation and collected output. |
| Remote service | Separate approval for destination, allowed data, authentication, retention, cost and network use. Preserve service identity, submission and result evidence. |
| Independent implementation | Scientific definition and comparison with the claimed reference method, within stated tolerances and limitations. |

## Preflight before any live work

1. Validate the full molecular input and requested evidence. List unsupported
   chemistry, missing maps and omitted information explicitly. Changing
   subjects, alignments or conditioning requires a new request.
2. Resolve explicit options and provider defaults, distinguishing observed
   values from unknown internal choices. Check profiles for compatibility
   and reject conflicting aliases.
3. Verify the actual runtime, model assets and their permitted uses.
   Separate code, weights, databases, input data and output terms. Record
   reviewed versions and applicable restrictions. Keep unreviewed rights
   and deployment questions open.
4. Estimate peak CPU, process and thread count, RAM, accelerator memory,
   scratch, I/O and wall time. Consult current site policy and admissions.
   Decline or reduce work if it cannot be bounded safely.
5. Confirm whether any path could contact a service, fetch weights, fill a
   shared cache or disclose inputs through diagnostics. A local-only profile
   must fail before such a transfer. Test with missing assets and network
   access blocked. Keep each writable directory owned by one run.

Optional Python engines belong in the active environment of the calling
library. A worker for isolation or deadlines uses the current interpreter.
Avoid an `engine_python` parameter. Resolve incompatibilities explicitly
and qualify each supported environment. Use DepDigest at the selected
boundary and lazy imports. Keep offline reading and assessment available
without GPU libraries.

## What a provider must supply

A technology owner maintains a versioned capability table, native input
and output examples, an offline fixture with a verifiable source, negative
controls and a change log for scientific differences. Record effective
configuration, seeds when defined, numerical precision, implementation
revision and assets. Preserve original provider warnings. A fixed seed
alone cannot establish deterministic behavior.

Distinguish unsupported task, provider absent, incompatible version,
missing assets, budget exceeded, cancellation, runtime failure, incomplete
output and parser rejection. Never substitute a different engine after a
failure. New profiles require their own scientific qualification even if
the API and file names stay unchanged.

Follow [provenance](provenance.md) and the [provider inventory](engine_inventory.md).
No live ModelMT execution is authorized by this document.
