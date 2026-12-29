# Read a ModelMT review

[Guide](README.md) · [ModelMT #16](https://git.uibcdf.org/MolI/modelmt/issues/16) · Experimental, 29 December 2026

**Was the score zero, was it missing, or did the attempt fail?**
From the repository root in the [development environment](development.md)
or with this version installed, try

```bash
python -m modelmt.experimental --example PepMLM
```

The example contains four invented attempts. The first two have the same
identity, `object-A`. They have different proposal IDs, `p1` and `p2`.
The report links score `s1` with value **0** to `p1`, and `s2` with value
**7** to `p2`. The third proposal exists but its score was never reported.
The last attempt was interrupted and has no proposal. A review that kept
only one number per identity would lose information.

Run `python -m modelmt.experimental` to list the report guides and
catalogue names. For [one output](assistance.md#understand-one-output),
add `--output s1` to the example command above. Replace
`PepMLM` with another name to see its explanation. The same four
[guides](../modelmt/experimental/report_guides.py) are available from Python
through the common API and [technology modules](technologies.md).

| Example file | What can I tell from it? | What remains unknown? |
| --- | --- | --- |
| [PepMLM](../modelmt/experimental/_examples/pepmlm.json) | Three proposals describe two identities. A separate source supplied the scores. | The original revision and any experimental meaning of a score. |
| [DiffPepBuilder](../modelmt/experimental/_examples/diffpepbuilder.json) | Two structure references and their maps belong to the same proposal, even though the other proposal appears first in the output list. | Whether the underlying coordinates and maps are correct. |
| [PepPrCLIP](../modelmt/experimental/_examples/pepprclip.json) | The source places one item fourth in a named collection of twelve. Only two proposals appear in the review. | Positions for the other items and any probability of success. |
| [BindCraft](../modelmt/experimental/_examples/bindcraft.json) | Different sources supplied the structure reference and the available score. One source is unknown. | Which structure the score describes. The workflow name cannot fill this gap. |

The examples are included in the package. All identifiers and values are
fictitious. ModelMT reads its own review format. It does not call the
technology, interpret native exports, verify molecular content or make
an experimental claim. A [guide and a catalogue profile](model_catalogue.md)
answer different questions. Each guide has `native_reader=False` and
`executable=False`.

## Try the same review in Python

```python
import modelmt.experimental as mmt

for guide in mmt.list_report_guides():
    print(guide.technology, guide.kind, guide.outputs)

review = mmt.example_report("PepMLM")
print(review.explain())
print(review.summary)
assert review.summary.identities == 2
assert review.summary.failed == 1
assert review.outputs["s1"].value == 0
assert review.outputs["s3"].status == "unavailable"
assert review.outputs["s3"].reason == "not_reported"
```

The terminal displays the same explanation followed by the result ID.
Use `mmt.assist("PepMLM").open_report(path, manifest_sha256=expected)`
when the caller also needs to reject a report about a different technology.
Use `attempts`, `outputs` and `summary` for programmatic checks. The wording
of the English explanation can change. An output's `subject` is a proposal
ID. Match it to `attempt.proposal_id`, even when rows occur out of order.

## Reopen a copy and verify a reference

For this demonstration the package supplies a known digest. A receiver
of a separate review needs the expected digest and reference from a
trusted record retained independently of the incoming file.

```python
from pathlib import Path
from tempfile import TemporaryDirectory

import modelmt.experimental as mmt

sender = mmt.example_report("PepMLM")
expected = sender.guide.example_sha256
reference = (sender.result_id, "s1")

with TemporaryDirectory() as directory:
    path = Path(directory) / "review.json"
    path.write_bytes(sender.raw)
    saved = mmt.open_report(path, manifest_sha256=expected)

output = saved.get_output(result_id=reference[0], output_id=reference[1])
assert (output.subject, output.status, output.value) == ("p1", "available", 0)
```

In the terminal the equivalent command for an existing file is
`python -m modelmt.experimental --report review.json --sha256 "$EXPECTED_SHA256"`.
Keep the digest in `EXPECTED_SHA256` separately. The terminal exits with
status 2 on invalid input. Python raises `modelmt.exceptions.EvidenceError`
with a machine-readable `rule`. A missing ID is a reference error.
A known but unavailable output retains its reason and a value of `None`.

Moving an unchanged file preserves the result ID. Even a whitespace
change gives a new result ID. A matching digest establishes byte identity.
It cannot detect a wrong association made before the digest was recorded.
For a separate check against independent notes, see the [attribution
study](pepmlm.md#what-the-reviewer-retained). PeptideMT can keep its own
occurrence token alongside the [two-part reference](records.md#referring-to-an-exact-result).
The review never chooses an output for the receiving component.

## What can I open?

The [reader](../modelmt/experimental/reports.py) accepts one regular
UTF-8 JSON file of at most 1 MiB. It checks the supplied SHA-256 before
decoding, rejects duplicate or extra keys and never follows artifact
references. A symbolic link in place of the file is rejected. The
examples above show the complete `modelmt.review@1` layout.

- The document declares `schema`, `technology` (exact spelling from the table),
  `example` (a boolean), `run_id`, `revision`, `attempts` and `outputs`.
  A null run or revision means the reviewer lacks that information.
  The technology label and example flag are declarations from the file.
- Each attempt has a unique `attempt_id`. An `available` attempt supplies
  a unique `proposal_id` and a possibly repeated `identity`. A `failed`
  attempt supplies a `reason` instead. Include at least one attempt.
  A report with only failed attempts has an empty output list.
- Each output has a unique `output_id`, a `subject`, a `kind`, a versioned
  `definition`, a versioned `producer` or null, a `status` and a `value`.
  Include at least one output record per proposal. An `unavailable`
  output carries null and a `reason`. An `available` output has a value
  and omits the reason.
- A `score` is a finite dimensionless number on the declared definition's
  scale. Booleans are invalid. This format excludes physical measurements.
  An available `structure` has an opaque reference as its value and a
  `mapping` reference or null. No coordinates or paths are read.
- A review of positions also requires `collection` with a versioned
  `ref` and positive integer `size`. Each `rank` names the same collection
  revision in its `collection` field, including unavailable positions.
  Reported positions start at one and cannot exceed the declared size.
  The reader neither computes positions nor assumes complete coverage.
- IDs, revisions and reason codes start with an ASCII letter or digit.
  They can contain up to 128 letters, digits, dots, slashes, underscores
  or hyphens in total. A versioned reference joins two such tokens with
  `@`. Use the output kinds listed by the selected guide.

The [reader tests](../tests/test_reports.py) cover substitution, relocation,
unknown provenance and an offline process with engine and network checks.
ArgDigest validates public inputs and SMonitor reports errors. This reader
has no optional runtime, physical conversions or scientific computation.
The original [offline study](evidence/README.md) remains a separate check.
