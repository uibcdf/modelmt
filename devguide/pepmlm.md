# PepMLM and the identity of a reported score

[Guide](README.md) · [PeptideMT reviews](peptide_binder_inventory.md#first-three-software-reviews) · [ModelMT #15](https://git.uibcdf.org/MolI/modelmt/issues/15) · 28 December 2026

**Can a reader tell which proposal a score belongs to when the same
identity appears twice?** The answer depends on what the producer and
the reviewer retained. The [offline example](#reproduce-the-example)
demonstrates this with invented records. Support for a native PepMLM
result remains [deferred](peptidemt_inventory.md#pepmlm).

## Source review

We followed the [PeptideMT card at `f2a0d16`](https://git.uibcdf.org/MolI/peptidemt/src/commit/f2a0d160b8c7d7b42e03df7ce2535a23f46eab28/devguide/scientific_resources/tools/pepmlm.md).
The [published study](https://doi.org/10.1038/s41587-025-02761-2)
discusses proposed sequences and language model scores. A sequence
proposal, a score assigned to it and an experimental observation have
different origins. A score alone cannot establish a measured interaction.

| Source examined | Observation | What remains unknown |
| --- | --- | --- |
| [Source tree at `3169c49`](https://github.com/programmablebio/pepmlm/tree/3169c4920f8c383948e0a5d3a7c8f87e5e7d2436) and [scripts directory](https://github.com/programmablebio/pepmlm/tree/3169c4920f8c383948e0a5d3a7c8f87e5e7d2436/scripts) | The snapshot lists research scripts. The root listing shows no Python packaging manifest or standalone license file. | A supported Python range, maintenance policy and the revision used for any particular output. |
| [Earlier manuscript](https://pmc.ncbi.nlm.nih.gov/articles/PMC10593082/) | Its data availability statement describes the hosted 650M model as restricted to academic use. | Which artifacts and revisions that statement covers today. |
| [Journal article, code availability](https://www.nature.com/articles/s41587-025-02761-2.pdf#page=13) | The published statement points to the source repository and hosted materials. | The applicable terms for each individual file. |
| [650M card metadata](https://huggingface.co/ChatterjeeLab/PepMLM-650M/blob/main/README.md) and [README revision `898fca9`](https://huggingface.co/ChatterjeeLab/PepMLM-650M/commit/898fca941a9057aebdd1a6164b5ee09a1a71780e) | The card displays the label `mit`. The cited commit identifies a README change. | The identity of any weights used in a past run and the rights attached to its code, weights, data and outputs. |

Record these statements separately. The model card is a moving source.
The linked README change dates to 25 August 2025. The license label
was observed on the card during this review. Neither fact establishes
permission to use or distribute a specific artifact. The directory inspection
was limited to the cited listings. It establishes neither compatibility
nor incompatibility with Python 3.14. ModelMT has no evidence here for a
supported environment, measured peak memory or runtime. The size of a
parameter file cannot establish those quantities.

## What the reviewer retained

The [fixture](evidence/proposals.json) uses an invented generator, a
different scorer and opaque object IDs. The generator revision is unknown
with reason `not_recorded`. There are no sequences, structures, model
files or experimental measurements. The example numbers have no units
or scientific interpretation.

For this exercise the reviewer kept the file digest and separate notes
about the result, run, attempts, proposals and scores. The notes in
[the example program](evidence/review_proposals.py) stand in for that
independent record. The token identifies an occurrence in the review.
The result ID scopes each proposal and score ID. The two ordered lists
in the file deliberately use different row orders.

| Review token | Attempt | Proposal | Identity | Score record | Observation |
| --- | --- | --- | --- | --- | --- |
| `entry-1` | `a1` | `p1` | `object-A` | `s1` | Available, 0 |
| `entry-2` | `a2` | `p2` | `object-A` | `s2` | Available, 7 |
| `entry-3` | `a3` | `p3` | `object-B` | `s3` | Unavailable, `not_reported` |
| `entry-4` | `a4` | — | — | — | Failed, `interrupted` |

There are four attempts, three proposals, two distinct identities and
two available scores. Looking up a score by `object-A` alone is ambiguous.
The proposed [result reference](records.md#referring-to-an-exact-result)
`(demo-result, s1)` identifies a score whose subject is `p1`. The
reviewer checks that subject against `entry-1` before using the value.

## Reproduce the example

From the repository root run the example and its tests separately.
The first command only needs Python's standard library. The second
uses the [development environment](development.md#working-on-this-repository).

```bash
python -B -m devguide.evidence.review_proposals
python -B -m pytest --receptor=llm devguide/evidence/test_proposals.py
```

The example prints a JSON report in reviewer order. The expected
SHA-256 of `proposals.json` is
`7064338a844df4bc3fa11710a7c4d71d4669a4c5e5fbc332fe8cbf0d55534640`.

The [checks](evidence/test_proposals.py) move the three example files
into a temporary directory and reopen the report in a fresh process with
site packages disabled. A digest mismatch stops the read before decoding.
For a second test the reviewer accepts a new digest for each altered copy
while keeping the original notes. Reordering both lists preserves the
rows. Exchanging score IDs, subjects or values for the two occurrences
of `object-A` fails. So do a changed scorer, an invented revision, a
missing attempt, or replacing a reported zero with a JSON boolean.

The notes include the expected values. Without them an internally
consistent substitution could survive a fresh digest check. These
controls establish agreement with the notes for this one fixture.
They cannot authenticate a producer or establish native file support.

## Integration decision

Keep the example in the study. The current single-chain
[archive reader](offline.md#inspect-a-saved-single-chain-archive)
expects structural evidence. A proposal can exist without coordinates.
There is no PepMLM profile, native reader or execution adapter in ModelMT.

Revisit that decision with an authorized original result, a source
revision, terms for the specific artifacts and independent evidence of
how each supplied value was attributed. Preserve a missing score or
unknown producer as such. PeptideMT owns review tokens and interpretation.
An [independent receiving check](implementation_plan.md#verify-use-by-another-component)
in PeptideMT remains open.
