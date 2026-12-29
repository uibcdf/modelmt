# Inspect and compare saved structures

[Guide](README.md) · Experimental source operations · Updated 29 December 2026

Run these examples from the repository root in the [reviewed development
environment](evidence/model_cases.md#reproduction) with the
[package dependencies](../pyproject.toml). The archive and assessment use
MolSysMT on demand. The archive needs `molsysmt.build.load_structure_prediction`.
To read the [AlphaFold DB deposit](alphafold.md#alphafold-db-receiving-case)
alone, use `modelmt.alphafold.open_deposit(root)` with the three originals
and Sabueso. No crystal reference is required for this operation.
See the [dependency review](optional_engine_review.md) for the exact scope.
The [proposed public API](public_api_design.md) covers additional goals.

## Compare explicitly mapped sites

This example uses a [two-residue fixture](evidence/synthetic.cif) and a
copy of itself. The two Cα atoms occupy zero-based positions 1 and 5.
Declaring one region per site leaves one pair between regions and none
within either region.

```python
import molsysmt as msm
import modelmt.experimental as mmt

model = msm.convert(
    "devguide/evidence/synthetic.cif",
    to_form="molsysmt.MolSys",
    get_missing_bonds=False,
)
comparison = mmt.assess(
    model,
    model_id="fixture",
    reference=msm.copy(model),
    reference_id="fixture-copy",
    mapping=[
        mmt.SiteMatch("site-21", 1, 1, "left"),
        mmt.SiteMatch("site-23", 5, 5, "right"),
    ],
)
assert comparison.between.n_pairs == 1 and comparison.between.score == 100
assert comparison.within.n_pairs == 0 and comparison.within.score is None
```

Pass one single-frame `MolSys` per side. Supply distinct site IDs and
one unique atom index per site in each system. The caller establishes
the correspondence, region labels and identity of each geometry.
The result preserves the mapping order. Unmapped sites are outside the
comparison. The default `max_pairs=100_000` bounds all possible unordered
pairs before either dense distance matrix is requested.

The [method](../modelmt/experimental/assessment.py) uses nonperiodic
distances. For each distinct reference pair closer than 15 Å, it counts
absolute distance errors strictly below 0.5, 1, 2 and 4 Å. A score is
the percentage of these tests passed. Each pair contributes once to each
endpoint's local score and once to either the within-region or between-region
summary. Inspect `pairs` for both distances, mapping indices and hit counts.
Changing the reference can change the eligible pairs. This measure cannot
distinguish a [reflection](evidence/README.md#two-blind-spots-in-the-distance-comparison).

## Inspect a saved single-chain archive

Supply a local `molsysmt.structure_prediction@1` manifest for Boltz-2
and a SHA-256 digest from a trusted, independent receipt. The
[reader](../modelmt/experimental/prediction.py) delegates verification
and eager loading to MolSysMT. This example returns the requested slots
and one independent molecular view per valid candidate.

```python
import modelmt.experimental as mmt


def inspect_archive(manifest, expected_sha256):
    result = mmt.open_prediction(manifest, manifest_sha256=expected_sha256)
    views = {}
    for row in result.outcomes:
        if row.candidate_id is None:
            print(row.slot, row.source_id, row.status, row.reasons)
            continue
        key = row.candidate_id
        field = result.get_confidence(candidate_id=key, metric="ptm")
        print(key, field.status, field.value, result.get_mapping(candidate_id=key))
        views[key] = result.to_molsys(candidate_id=key, return_report=True)
    return result, views
```

Use `(result.result_id, key)` to refer to a candidate in this import.
The import identifier describes the pinned manifest under a versioned
interpretation. The original run, package and weights may be unknown.
Keep the source report and the reader revision with the result.
`return_recorda=True` on `open_prediction` returns a pair containing the
prediction and MolSysMT's record of the read.

Each view includes `molecular_system` and a `report` linking structure
index zero to its source output index. Confidence fields are detached
copies. pTM is a scalar, pLDDT is indexed by token and both use the unit
interval on this route. PAE is a length quantity in Å with ordered axes
`alignment_token` and `evaluated_token`. An unavailable field has
`value=None`. A reported zero remains available.

## Verify a deposit from a separate program

The [standalone consumer](evidence/receive_deposit.py) answers a question
about one original AlphaFold DB deposit. If a caller receives the comparisons
in different site orders, can it still identify the positions where the
choice of reference matters?

Set `MODELMT_SAMPLE` and the [thread limits](evidence/README.md#reproduce-from-the-repository-root)
in the [reviewed environment](evidence/model_cases.md#reproduction). From
the repository root run

```bash
python -B -m devguide.evidence.receive_deposit
```

To use an installed ModelMT from another directory, copy
[receive_deposit.py](evidence/receive_deposit.py) and
[offline_support.py](evidence/offline_support.py) together and run
`python -B receive_deposit.py` there. The example needs the original
three files, Sabueso and MolSysMT with its 1TCD reference. It writes a
JSON summary to standard output. It stops on changed inputs, conflicting
evidence or a blocked import or socket attempt.

The program selects `modelmt/alphafold-db@1`. Sabueso reads the deposited
confidence, MolSysMT supplies molecular views and ModelMT assesses each
copy. The summary preserves the original hashes, profile, entry revision,
pipeline label, two global claims and both directions of a PAE example.
The shared Cα positions run from 4 to 251. The caller submits them in
ascending order for A and descending order for B, then matches scores
by position. The [independent checks](evidence/README.md#standalone-consumer)
recover the same 30 positions with differences above five points.

This example reads the deposit again and recomputes the assessments.
It provides no general assessment file format. The Boltz-2 archive reader
above accepts a different input.

## Reproduce the controls

Set `MODELMT_SAMPLE` and the [thread limits](evidence/README.md#reproduce-from-the-repository-root)
and point `MODELMT_MOLSYSMT` at the [reviewed checkout](evidence/model_cases.md#reproduction).
The launcher needs the source root on the Python path. From this directory
use the module form.

```bash
export MODELMT_MOLSYSMT=../molsysmt
python -B -m devguide.evidence.replay_offline --with-modelmt
```

This checks six reference observations, [six source integrations](evidence/test_profiles.py)
and [five consumer controls](evidence/test_consumer.py), including the
[offline request audit](requests.md#audit-one-request-across-four-checks).
Adding `--with-model-cases` and `MODELMT_VIABLEMT` requires all twenty.
See [ModelMT #9](https://git.uibcdf.org/MolI/modelmt/issues/9) for the
deposit checks and [ModelMT #10](https://git.uibcdf.org/MolI/modelmt/issues/10)
for the [saved reference check](evidence/README.md#saved-sample-references).

* A reordered synthetic archive preserved two valid candidates, one
  missing and one invalid outcome. A second archive retained all four
  missing slots. Changing the pinned manifest or a payload failed the read.
* [Comparison with pre-archive evidence](evidence/README.md#associations-before-archiving)
  detected swapped confidence files and a transposed PAE array even when
  each archive passed its own integrity checks.
* For the [same deposited model](evidence/README.md) the two 1TCD references
  supplied 6,612 and 6,548 pairs. The local score changed by over five
  points at 30 of 248 sites.
* After a controlled displacement, agreement remained 100% on 5,144
  within-region pairs and fell to 24.208861% on 1,580 between-region pairs.

The Boltz-2 archive fixtures are invented. No predictor ran. An original
Boltz-2 export, review by a separately maintained component and an
installation with independently resolved dependencies remain open.
