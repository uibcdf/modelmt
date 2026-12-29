# What can I do with this technology?

[Guide](README.md) · [ModelMT #18](https://git.uibcdf.org/MolI/modelmt/issues/18) · Experimental, 29 December 2026

Start with the name you know. From the repository root in the
[development environment](development.md) or with this version installed,
run these commands separately.

```bash
python -m modelmt.experimental
python -m modelmt.experimental --technology BindCraft
python -m modelmt.experimental --example BindCraft --output s2
```

The first command lists the names ModelMT can help with today. The second
explains which files you can open. The third shows an invented observation
whose value and source are unknown. **The workflow name cannot identify
the component that supplied a particular value.**

If you know which technology to expect, use its [Python module](technologies.md).
For example, `modelmt.bindcraft.info()` returns the same description as
`modelmt.assist("BindCraft")`.

The [report guides](reports.md) and [catalogue](model_catalogue.md)
answer different questions. A name in this list does not imply that its
software is installed. ModelMT has no model execution adapter.

| Technology | Available today | Limit |
| --- | --- | --- |
| PepMLM | Explain a score and its proposal ID. | A score alone gives no calibration or uncertainty. |
| DiffPepBuilder | Associate a reported structure reference with its proposal and map. | The review contains no coordinates. |
| PepPrCLIP | Read a position within a specified collection revision. | The review can cover only part of the collection. |
| BindCraft | Identify the reported source of each output. | A shared proposal cannot establish which structure a score describes. |
| Boltz-2 | Inspect an exact software profile or check the MolSysMT reader for a single-chain archive. | Package discovery cannot qualify a run or verify an archive. |
| AlphaFold Monomer v2.0 pipeline | [Reopen a deposit](alphafold.md#alphafold-db-receiving-case), explain both confidence claims and verify directed PAE. | Only AF-P52270-F1 v6 through Sabueso. |
| ADMET-AI | Inspect the evidence for stored ViableMT profiles. | ViableMT owns the reader and domain interpretation. |

The first four rows use only `modelmt.review@1` files. Each guide includes
a fictitious example. Native exports, software compatibility and hardware
requirements remain unverified. The last three rows refer to five separate
profiles. The wider [inventory](engine_inventory.md) includes additional
technologies without public operations.

## Understand one output

```python
import modelmt.experimental as mmt

print(mmt.list_technologies())
info = mmt.assist("PepMLM")
print(info.explain())

report = info.example()
print(report.explain_output(result_id=report.result_id, output_id="s1"))
```

In this example, attempt `a1` recorded proposal `p1`. Its score `s1` was
zero. Another proposal has the same identity. Looking up the identity alone
could return a different value. In contrast, `s3` is a known output with
no reported value. An unknown output ID raises an error.

For a saved review, keep the expected SHA-256 and the two-part reference
independently of the incoming file. A receiving component can use the
same checks without parsing the explanation.

```python
import modelmt.experimental as mmt


def receive(path, expected_sha256, result_id, output_id):
    info = mmt.assist("PepMLM")
    report = info.open_report(path, manifest_sha256=expected_sha256)
    output = report.get_output(result_id=result_id, output_id=output_id)
    return output, report.explain_output(result_id=result_id, output_id=output_id)
```

The digest check runs before decoding. The selected guide then checks
the technology. A wrong result ID or output ID fails before a value is
displayed. The terminal equivalent for the same pinned file uses
`--technology PepMLM --report review.json --sha256 "$EXPECTED_SHA256" --output s1`.
The terminal scopes the output ID to the file you just verified and prints
the resulting ID. Use the Python call above to compare a separately
retained result ID as well. Omit `--output` to see the complete history,
including failed attempts.

## Check one software profile

```python
import modelmt.experimental as mmt

info = mmt.assist("Boltz")
assert info.inspection is None
for profile in info.profiles:
    print(profile.ref, profile.route)

checked = mmt.assist("Boltz-2", inspect_profile="modelmt/boltz-2-archive@1")
print(checked.explain())
```

The first call reads descriptions only. The second checks the selected
route in this interpreter using [the existing capability operation](model_catalogue.md#check-the-selected-route).
It reads no archive and imports no predictor. The equivalent terminal
command is

```bash
python -m modelmt.experimental --technology Boltz-2 --inspect modelmt/boltz-2-archive@1
```

Exact technology names ignore case. A family name such as `Boltz` or
`AlphaFold` is accepted when it identifies one model. It never selects
a profile implicitly. A profile requires the complete reference including
its revision. A different technology or an unknown revision fails before
any probe.

| Observation | How to read it |
| --- | --- |
| No profiles | Only a review guide exists. The software remains unchecked. |
| Profiles exist and `inspection is None` | No local check was requested. |
| `reader_discoverable=True` and `readable=None` | Python found the reader package. The API and files still need verification. |
| `external_reader` | The profile points to another component. No local installation was inspected. |
| `provider_status="absent"` | The selected software check found no matching installation. |
| `provider_status="incompatible_python"` | The identified distribution excludes the current interpreter. |
| `provider_status="identified"` | Selected files matched local records. See [the limits of the check](providers.md#reading-the-report). |

## Use the answer in another component

```python
import json
import modelmt.experimental as mmt

answer = mmt.assist("PepPrCLIP").to_dict()
assert answer["review"]["outputs"] == ["rank"]
assert answer["inspection"] is None
assert answer["execution_reason"] == "no_execution_adapter"
print(json.dumps(answer))
```

Use `--json` with discovery or a technology query for machine-readable
output. Discovery returns a list under `technologies`. A selected name
returns `modelmt.assistance@1`. Branch on `operations`, `review`, `profiles`,
`inspection` and `execution_reason`. The operation list describes the
available API. Local availability and hardware suitability require separate
evidence. The detached summary omits interpreter paths, import locations
and competing distributions. The original Python inspection retains local
details. Review those before sharing them.

The [implementation](../modelmt/experimental/assistance.py) delegates to
the existing owners for selection, local inspection and report reading.
ArgDigest checks public arguments and SMonitor reports diagnostics.
Invalid selections raise `EvidenceError` or `ProfileLookupError` with a
`rule` in Python. The terminal exits with status 2 and leaves standard
output empty. [Selection tests](../tests/test_assistance.py),
[terminal tests](../tests/test_reports.py) and [inert package tests](../tests/test_providers.py)
exercise the distinct paths.

**Recording scope.** These calls present existing records or a point-in-time
software observation. They neither choose a scientific result nor persist
an interpretation. No additional Recorda operation is introduced. Review
that decision if assistance starts making scientific decisions, saving
derived interpretations or invoking a provider. The [delegated archive
capture](optional_engine_review.md#editable-reader-check) remains separate.
