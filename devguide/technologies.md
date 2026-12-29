# Using a technology module

[Guide](README.md) · [ModelMT #19](https://git.uibcdf.org/MolI/modelmt/issues/19) · Experimental, 29 December 2026

Use [`assist(name)`](assistance.md) when the name comes from a user or a
saved record. Import a module when your code already knows which technology
to expect. Both paths use the same checks and return the same evidence.

```python
import modelmt as mmt
from modelmt.technologies import bindcraft

assert "BindCraft" in mmt.list_technologies()
assert bindcraft.info() == mmt.assist("BindCraft")
assert bindcraft.capabilities() == mmt.assist("BindCraft").to_dict()

report = bindcraft.example()
print(bindcraft.explain(report, result_id=report.result_id, output_id="s2"))
```

The example is invented. It records a proposal but supplies no value or
source for `s2`. Omit both identifiers to see all attempts, including
failures. Keep the original IDs for later use. An output ID such as `s1`
can occur in multiple reviews.

## Choose the entry point

The modules live in [`modelmt.technologies`](../modelmt/technologies/__init__.py).
`from modelmt import bindcraft` and `from modelmt.experimental import bindcraft`
select the same module. The package also exposes shortcuts for
`list_technologies`, `assist` and `get_capabilities`. All remain experimental.
Existing `modelmt.experimental` imports and the [terminal interface](assistance.md)
continue to work.

Every module offers `info()` for a `TechnologyHelp` object and
`capabilities()` for a detached, JSON-ready `modelmt.assistance@1` summary.
The summary lists operations in the common API. The table shows the
additional calls each module exposes.

| Module | Additional calls | Scope |
| --- | --- | --- |
| [`pepmlm`](../modelmt/technologies/pepmlm.py) | `example`, `open_report`, `explain` | Recorded scores and their sources |
| [`diffpepbuilder`](../modelmt/technologies/diffpepbuilder.py) | `example`, `open_report`, `explain` | Structure references and mappings |
| [`pepprclip`](../modelmt/technologies/pepprclip.py) | `example`, `open_report`, `explain` | Positions in a named collection revision |
| [`bindcraft`](../modelmt/technologies/bindcraft.py) | `example`, `open_report`, `explain` | Separate sources for structures and scores |
| [`boltz`](../modelmt/technologies/boltz.py) | `open_prediction` | [MolSysMT archive](offline.md#inspect-a-saved-single-chain-archive) and two distinct software profiles |
| [`alphafold`](../modelmt/technologies/alphafold.py) | `open_deposit` | [AF-P52270-F1 v6](alphafold.md#alphafold-db-receiving-case) read by Sabueso |
| [`admet_ai`](../modelmt/technologies/admet_ai.py) | None | Saved profiles read by ViableMT |

The first four modules accept only [ModelMT reviews](reports.md).
No module runs a model. The modules leave
scientific decisions to the caller.

## Reopen a review in another component

Keep the expected digest and both IDs independently of the incoming file.
Use the returned object for program logic and its explanation for display.

```python
from modelmt import pepmlm


def receive(path, expected_sha256, result_id, output_id):
    report = pepmlm.open_report(path, manifest_sha256=expected_sha256)
    output = report.get_output(result_id=result_id, output_id=output_id)
    text = pepmlm.explain(report, result_id=result_id, output_id=output_id)
    return output, text
```

A changed file fails the digest check. A correctly pinned review for a
different technology raises `EvidenceError` with rule `report_mismatch`.
An incomplete or incorrect pair of IDs raises `report_reference`. A known
but unavailable output retains its reason. No additional operation record
is created when presenting evidence.

## Inspect one profile

```python
from modelmt import boltz

info = boltz.info()
assert info.inspection is None
for profile in info.profiles:
    print(profile.ref, profile.route)

checked = boltz.info(inspect_profile="modelmt/boltz-2-archive@1")
print(checked.explain())
```

Both `info` and `capabilities` accept `inspect_profile`. Only an exact
[profile reference](model_catalogue.md) requests a check. An unknown
revision or a profile belonging to another technology fails before a local
probe. The archive check looks for the reader without loading a file.
The original and Community distributions have separate references. Neither
is selected by default. For the complete profile observation use
`checked.inspection` or the common `get_capabilities(ref)` operation.

`boltz.open_prediction` delegates to the same pinned archive reader as
`modelmt.experimental.open_prediction`. It preserves the optional MolSysMT
record when `return_recorda=True`. AlphaFold and ADMET-AI return
`external_reader` for their exact profiles. Inspection leaves both
installations unchecked. `alphafold.open_deposit(root)` delegates to
`modelmt.experimental.open_alphafold_deposit(root)` for a verified
read through Sabueso. ViableMT remains responsible for ADMET-AI files.

## Add a technology

1. Define an immutable [declaration](../modelmt/technologies/_base.py) in
   a module under `modelmt/technologies`. Use a review guide, evidenced
   profiles or both for one canonical name. Keep versions and distributions
   of the same technology together. A software profile needs the reviewed
   top-level import name and identifying files. A distribution mentioned
   only in a saved result cannot trigger a software probe.
2. Bind `info` and `capabilities` to that declaration. Expose only supported
   operations. Reuse the existing readers and diagnostics. A review guide
   also needs a pinned invented example in `modelmt/experimental/_examples`.
3. Import the module and add it once to `_MODULES` in the
   [package initializer](../modelmt/technologies/__init__.py). The
   [registry](../modelmt/technologies/_registry.py) derives the common
   views in that order. Duplicate names, conflicting profiles and
   incompatible provider definitions fail during registration. Only a
   unique family alias resolves. Discovery never scans installed engines.
4. Extend the [module tests](../tests/test_technologies.py), the relevant
   reader checks and this table. Compare the common and module results,
   reject a wrong selection and check the installed package. Review any
   new dependency or execution route [separately](optional_engine_review.md).
