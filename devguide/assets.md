# Verify a local copy of model assets

[Guide](README.md) · [Catalogue](model_catalogue.md) · [ModelMT #7](https://git.uibcdf.org/MolI/modelmt/issues/7)

An asset registry is a small JSON document supplied by the caller. It
records what each file should contain, independently of where the files
are stored. ModelMT checks a selected local copy against the document.
The storage owner retains custody, distribution and access control.

## Try the example

Run this from the repository root. The [example registry](evidence/assets/registry.json)
uses two plain text files, [first.txt](evidence/assets/first.txt) and
[second.txt](evidence/assets/second.txt), to exercise the `model_weights` role.
They contain no model parameters.
The example uses an independently recorded SHA-256 of the exact registry
bytes. For other registries, obtain that expectation from a trusted record.

```python
from pathlib import Path

import modelmt.experimental as mmt

root = Path("devguide/evidence/assets")
pin = "40e477a416eb00e60a26d78b118c0a6dd3be0a82fd87e2265de382e8d0edb59a"
registry = mmt.open_asset_registry(root / "registry.json", manifest_sha256=pin)
profile = mmt.get_profile("modelmt/boltz-2-community@1")
for item in registry.list_assets(profile_ref=profile.ref):
    print(item.ref, item.source, item.permitted_use)

chosen = registry.get_assets("example/inert@1")
check = mmt.verify_assets(registry, chosen.ref, root=root)
for result in check.files:
    print(result.file.role, result.file.filename, result.status)
assert check.available is True
```

The result contains two `verified` observations in the declared order.
`verify_assets` reads only the selected files and local metadata. It
does not inspect an installed provider, deserialize the contents, contact
a service or retrieve missing files. Browsing the registry only uses its
immutable descriptions.

To check the provider as well, continue with

```python
support = mmt.get_capabilities(
    profile, registry=registry, asset_ref=chosen.ref, root=root
)
print(support.assets_available, support.executable, support.reasons)
assert support.asset_check.assets == chosen
assert support.executable is False and support.authorized is None
```

This repeats the file check. Omitting all three keywords leaves
`asset_check` and `assets_available` at `None`. A partial selection is an
error. Both local Python profiles accept their own explicitly assigned
sets. The saved-result profiles retain their [reader checks](model_catalogue.md#check-the-selected-route).
Even a complete byte match cannot establish training provenance, software
compatibility, permission, model performance or the producer of a saved
result. There is no inference adapter.

## Registry format

`modelmt.asset_registry@1` is experimental and specific to ModelMT. Use a
regular UTF-8 JSON file of at most 1 MiB with exactly `schema` and `entries`
at the top level. The schema string must match exactly. Each entry in
the array has the fields below. Duplicate keys, unknown fields and
duplicate references are errors. ModelMT checks the manifest digest before
decoding. Reformatting JSON also changes the required pin.

| Field | Meaning |
| --- | --- |
| `asset_id` and `revision` | An owner-scoped `owner/name` and a positive integer. Together they form the exact reference `owner/name@revision`. |
| `profile_ref` | One exact catalogue reference. Its revision is independent of the asset revision. |
| `source` | A nonempty provenance reference supplied by the owner. Keep credentials and private paths out of this field. |
| `permitted_use` | The owner's usage description or `null` if unknown. The caller must obtain permission independently. |
| `files` | A nonempty ordered array. Each member has exactly `role`, `filename`, `size_bytes` and `sha256`. |

Use ASCII letters or digits at the start of each name, then letters,
digits, dots, underscores or hyphens. Each filename is a single basename
without a trailing dot. Filenames must be unique within the set, including
when compared without regard to case. Use a nonnegative integer byte count
and 64 lowercase hexadecimal digits for the file SHA-256. The set of
roles must match the selected profile. Multiple files can jointly fill a
role. This format makes no claim about ensemble membership or how to
combine files.

Keep `registry.manifest_sha256`, `chosen.ref` and `chosen.profile_ref`
together. Different registries are independent. There is no global index,
alias resolution, merge or automatic update. A change of files or roles
requires a new revision. An older description remains inspectable even
when its catalogue profile is absent. Verification requires that exact
profile and never falls back to another version or implementation.

## Read the observation

Supply one authorized directory per check. The directory and its parent
locations are the caller's responsibility. Verification opens files
relative to the directory descriptor and rejects a symlink at the root
or member name. The implementation checks sizes before streaming digests
and rechecks matched files after reading the set. The result carries a UTC
time and the absolute root. Keep local paths private when sharing reports.

| File status | Interpretation |
| --- | --- |
| `verified` | The file matched the declared size and digest. |
| `missing` | The directory or a required file was absent. |
| `unsafe_root`, `unsafe_file` | The location or file type was unsuitable, including links or special files. |
| `size_mismatch`, `sha256_mismatch` | A local file differed. A size mismatch skips hashing. Inspect the observed and expected fields. |
| `changed` | The object changed during this verification. |
| `unreadable`, `unsupported_platform` | The observation was inconclusive. Directory-relative verification requires local operating system support. |

`available` is true when every member matched. A known failure gives
false even if another check was inconclusive. Otherwise an inconclusive
check gives `None`. Malformed declarations and incompatible selections
raise `EvidenceError`. An unresolved profile raises `ProfileLookupError`.

This observation is a snapshot. It does not lock files or guarantee their
future contents. Repeat verification after a move or replacement. See
[changes of weights](architecture_cases.md#changing-the-weights), the
[wider life cycle](model_lifecycle.md#resolve-and-verify-the-assets) and
[regression tests](../tests/test_assets.py).
