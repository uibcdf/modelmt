# Check a model request

[Guide](README.md) · [Catalogue](model_catalogue.md) · [ModelMT #8](https://git.uibcdf.org/MolI/modelmt/issues/8)

Use `modelmt.experimental.check_request` to ask whether a particular
profile describes the requested task and outputs, then inspect the local
prerequisites. It returns a `CheckedRequest` even when a well-formed
request cannot proceed. **Every current profile returns `ready=False`.**
ModelMT has no execution adapter.

## Audit one request across four checks

Run the [example](evidence/audit_request.py) from the repository root
with the package dependencies. The input is an invented reference.
The [two files](assets.md#try-the-example) contain plain text.

```bash
python -B -m devguide.evidence.audit_request
```

The JSON contains the declaration in `request` and four observations
in `checks`. Read the profile, selected distribution, observed version,
Python version, time and reasons alongside each decision.

| Observation | What changes | What to check |
| --- | --- | --- |
| `original` | Select `modelmt/boltz-2-original@1` without assets. | The requested distribution is `boltz`. File availability is unknown. |
| `community` | Switch to `modelmt/boltz-2-community@1` without assets. | Same request ID, different resolution ID. The provider observation concerns `boltz-community`. |
| `before` | Add the pinned `example/inert@1` selection. | A third resolution. Both file digests match. Permission and scientific evaluation remain unknown. |
| `after` | Change one byte of `first.txt` in a temporary copy. | Both IDs match `before`. The file still has 13 bytes. Its status is `sha256_mismatch` while `second.txt` remains `verified`. |

All four checks return `ready=false` and `executable=false`. The local
provider status and timestamps can vary. The example discards its private
copies and omits installation paths. It uses the existing public operations.
The JSON layout belongs to this example. See the [offline controls](evidence/README.md#request-audit)
and [ModelMT #11](https://git.uibcdf.org/MolI/modelmt/issues/11).

## Try a repeated input

Run this example from the repository root. The three input references
are invented. The [two local files](assets.md#try-the-example) contain
only text. They exercise file identity without requiring a model.

```python
from pathlib import Path

import modelmt.experimental as mmt

request = mmt.ModelRequest(
    task="structure_prediction",
    representation="protein_sequence",
    inputs=("example/A", "example/B", "example/A"),
    outputs=("coordinates", "pae"),
)
profile = mmt.get_profile("modelmt/boltz-2-community@1")
root = Path("devguide/evidence/assets")
registry = mmt.open_asset_registry(
    root / "registry.json",
    manifest_sha256="40e477a416eb00e60a26d78b118c0a6dd3be0a82fd87e2265de382e8d0edb59a",
)
selection = mmt.AssetSelection(
    registry=registry, asset_ref="example/inert@1", root=root
)
checked = mmt.check_request(
    request, profile=profile, assets=selection, limits={"max_inputs": 3}
)
print(checked.request.request_id, checked.resolution.resolution_id)
print(checked.capabilities.assets_available, checked.ready, checked.reasons)
assert checked.capabilities.assets_available is True
assert not checked.ready and "no_execution_adapter" in checked.reasons
```

The same input occupies positions 0 and 2. Each position counts separately.
Try a smaller limit with the same declaration.

```python
limited = mmt.check_request(
    request, profile=profile, assets=selection, limits={"max_inputs": 2}
)
assert limited.request.request_id == checked.request.request_id
assert limited.resolution.resolution_id != checked.resolution.resolution_id
assert limited.reasons == ("max_inputs_exceeded",)
assert limited.capabilities is None
```

The count alone rules out this request. The second call skips the local
provider and file checks. Neither call dereferences the input labels,
applies a default molecular transformation, downloads data or runs a model.

## What the caller declares

| Field | Interpretation in the experimental API |
| --- | --- |
| `task`, `representation`, `route` | Exact [catalogue keys](model_catalogue.md#browse-and-select-a-profile). The default route is `local_python`. The caller chooses the profile explicitly. |
| `inputs` | Ordered list or tuple of opaque references. Supply durable identifiers for the intended input revisions. Repeats are distinct batch occurrences. They do not encode partners in one complex. |
| `outputs` | Ordered list or tuple of distinct output names. Every requested name must be in the profile. The presence of a name does not guarantee a value. |
| `evidence` | Optional mapping of evidence names to SHA-256 digests. The request retains these claims without opening their sources or establishing their applicability. |
| `options` | Optional mapping of names to strings, booleans, integers or finite floats. No current profile accepts execution options. Supplied options remain visible with `unsupported_options`. |
| `assets` | Optional `AssetSelection` supplied to `check_request`. It identifies a pinned registry, exact asset reference and the authorized directory to inspect. |
| `limits` | Optional mapping supplied to `check_request`. `max_inputs` counts occurrences and `max_outputs` counts requested output names. Both accept nonnegative integers, including zero. Other limits remain unsupported. |

Malformed declarations raise `modelmt.exceptions.EvidenceError`. Examples
include unordered inputs, duplicate output names, nested option values
and invalid digest syntax. The current fields describe references and
counts. Input chemistry, file contents behind input references, usable
compute resources and permissions remain unverified.

## Interpret the decision

Inspect `checked.reasons` for stable codes. A check can report several
problems at once. A missing observation leaves `capabilities` at `None`.

| Situation | What to inspect |
| --- | --- |
| Unknown, ambiguous, stale or altered profile | `profile_choices` lists exact alternatives when known. The requested spelling remains in `resolution.requested_profile`. |
| Task, representation, route or output mismatch | The corresponding mismatch codes and `unsupported_outputs` identify every requested output outside the profile. |
| Saved-result profile | `saved_result_only`. Use the [reader for that format](model_catalogue.md#check-the-selected-route) when inspecting a saved result. |
| Empty inputs or outputs, unsupported settings or exceeded counts | `empty_inputs`, `empty_outputs`, `unsupported_options`, `unsupported_limits`, `max_inputs_exceeded` or `max_outputs_exceeded`. Unknown count names appear in `unsupported_limits`. |
| Missing asset reference or incompatible selection | `asset_choices` lists the registry entries for that exact profile. Even a single entry requires explicit selection. An absent directory argument gives `asset_root_required`. |
| Local prerequisites checked | `capabilities.provider` holds the [software observation](providers.md). `capabilities.asset_check` gives the [per-file evidence](assets.md#read-the-observation) for a complete selection. Without an asset selection, ModelMT can inspect the provider and reports `missing_assets`. |

The first five situations stop before any local availability probe.
For a compatible declaration with a complete selection, separate a file
match from the unresolved model revision, input checks, authorization,
resource estimates and execution support. A successful check of one
condition leaves all other conditions independent.

## Which identity changes

1. `request.request_id` identifies the declared task, representation,
   route, ordered inputs and outputs, evidence digests and options.
   Mapping order and digest letter case have no effect. Changing the
   input order or dropping a repeated occurrence changes the ID.
2. `resolution.resolution_id` also covers the requested and resolved
   profile references, observed provider version when attributable,
   registry pin, requested and resolved asset references, and limits.
   The exact profile identifies the reviewed implementation. An installed
   version never supplies an unknown model revision.
3. `checked.checked_at` and `checked.capabilities` describe one observation.
   Local paths, timestamps and file statuses stay outside both IDs.
   Moving files or finding changed bytes under the same selection can
   change availability without rewriting the expected identity.

The IDs use schema-specific SHA-256 digests of sorted, compact JSON with
ASCII escaping. They identify declared content, including partial
resolutions. Identical IDs do not prove execution, input equality behind
unversioned references or a continuing right to use a file. Keep private
references, digests and local paths under the appropriate access controls.

See the [tests](../tests/test_requests.py) for independent processes,
changed files, incompatible saved outputs and the distinction between
an immutable selection and a new observation. The wider [request and run
design](public_api_design.md#check-a-request-and-run-it-once) remains proposed.
