# Which Boltz distribution does this interpreter see?

[Guide](README.md) · [ModelMT #5](https://git.uibcdf.org/MolI/modelmt/issues/5) · Experimental Python operation

The original `boltz` and the separate `boltz-community` distributions
both provide the Python package `boltz`. Select the **distribution**
explicitly in the same interpreter as ModelMT.

```python
from modelmt.experimental import inspect_provider

report = inspect_provider("boltz-community")
print(report.distribution, report.status, report.version)
print(report.python_version, report.requires_python)
print(report.candidates)
```

Use `inspect_provider("boltz")` for the original implementation. Neither
choice falls back to the other. Names follow Python distribution naming
rules, so `Boltz_Community` selects `boltz-community`. An unsupported name,
model label or version expression raises `modelmt.exceptions.EvidenceError`.
To inspect another environment, run the same check within it.

## Reading the report

`ProviderInspection` is an immutable observation of the `local_python`
route at `checked_at` (UTC). It records the requested `distribution`,
`import_name`, interpreter `executable`, environment `prefix` and
`python_version`. Check local paths before sharing reports.

`discoverable` describes the DepDigest import-name check. It can be true
for a different implementation or unknown when the check is unsafe.
`origin` is the resolved module path when available. The `candidates`
pairs are names and declared versions found in local metadata. Only the
first two statuses below attribute a `version` and `requires_python` to
the selected implementation. A missing Python requirement stays `None`.

| Status | Interpretation |
| --- | --- |
| `identified` | One matching distribution owns the checked files. Its Python requirement, if declared, admits this interpreter. |
| `incompatible_python` | File identity matched, but the declared Python range excludes this interpreter. |
| `absent` | Neither an import target nor a known distribution was found. |
| `different_distribution` | The only candidate differs from the explicit selection. |
| `ambiguous` | Multiple distributions or multiple copies claim the import. |
| `shadowed` | The origin conflicts with the installation, a loaded module or a fresh path lookup. |
| `incomplete` | The selected installation lacks an import target or a required file. |
| `unverified` | Evidence is insufficient, for example an unowned module, lazy loader or missing record. |
| `modified` | A checked file differs from its local SHA-256 record. |
| `invalid_metadata` | Distribution metadata or a requirement could not be interpreted consistently. |
| `unreadable` | A local read or discovery operation failed. |
| `discovery_changed` | Cached discovery disagrees with a fresh lookup. Repeat in a fresh interpreter. |

The [inspection](../modelmt/experimental/providers.py) checks the origin
and the local wheel `RECORD` entries for `METADATA`, `boltz/__init__.py`
and `boltz/main.py`. This detects common mixed installations. It cannot
authenticate a modified inventory, check every installed file or prove
what code was previously executed. It leaves editable or unusual layouts
unverified when the required evidence is missing.

The operation imports no engine, launches no command and acquires no
assets. An interpreter can still run the community package's
[startup hook](evidence/boltz_python.md#what-the-import-check-proves)
before ModelMT runs. Dependency compatibility, CLI identity, model
execution and scientific validity require separate checks. A local
inspection cannot identify the producer of a [saved archive](offline.md).

## Verification

Run `python -m pytest --receptor=llm tests/test_providers.py`. The
[controls](../tests/test_providers.py) use inert wheel layouts whose
module bodies fail immediately if executed. A subprocess monitors Python
import, socket and process events. The [distribution comparison](evidence/boltz_python.md#distribution-inspection)
uses selected files from the two reviewed wheels.
