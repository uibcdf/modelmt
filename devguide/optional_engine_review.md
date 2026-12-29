# Optional dependencies and Python provider inspection

[Development](development.md#package-adoption) · Source review updated 29 December 2026

The [suite decision](https://git.uibcdf.org/MolI/MolSysSuite/src/commit/934d3b2ef2c6f9b91b2a41e992d417c671a1f390/devguide/rollouts/component_admissions_20261227.md#modelmt)
accepts two offline operations for development. [ModelMT #1](https://git.uibcdf.org/MolI/modelmt/issues/1)
tracks local review and [MolSysSuite #146](https://git.uibcdf.org/MolI/MolSysSuite/issues/146)
records the [first manifest review](development.md#package-adoption). See the [optional engine contract](https://git.uibcdf.org/MolI/MolSysSuite/src/commit/e0685579f48ba90cfea17d23f1df297fd62957cc/devguide/optional_engine_integration.md).

| Experimental operation | Provider and access | Evidence |
| --- | --- | --- |
| `alphafold.open_deposit` and `open_alphafold_deposit` | [Optional Sabueso reader](#alphafold-db-deposit) for a single original capture. No AlphaFold runtime or remote request. | [Optional provider controls](../tests/test_alphafold_deposit.py) and [originals](evidence/test_profiles.py) |
| [Technology modules](technologies.md) | Static declarations and delegation to existing public operations. Only a selected local Python route can inspect a distribution. The archive reader preserves its optional MolSysMT record. | [Module checks](../tests/test_technologies.py), [discovery checks](../tests/test_assistance.py) and [record delegation](../tests/test_offline.py) |
| `list_technologies`, `assist` and `ReviewReport.explain_output` | Local descriptions and existing ModelMT review records. An explicit profile delegates to `get_capabilities`. No new provider, dependency or execution route. | [Assistance](assistance.md) and [selection controls](../tests/test_assistance.py) |
| `open_prediction` and `Prediction.to_molsys` | [MolSysMT Python reader](https://git.uibcdf.org/MolI/molsysmt/src/commit/942c8483cfcd63ad5dc864c6caf76323359f27c1/molsysmt/build/load_structure_prediction.py) for a local manifest, then `molsysmt.copy` for a selected view | [Direct read](evidence/test_model_cases.py) and [ModelMT read](evidence/test_profiles.py) of artificial input, with missing slots, changed bytes and index checks |
| `assess` | ModelMT assessment using `molsysmt.get` and `molsysmt.structure.get_distances` for two single-frame native systems | [Reference control](evidence/test_reference.py) and [mapped comparison](offline.md#compare-explicitly-mapped-sites) with explicit quantities and support |
| `inspect_provider` | DepDigest discovery of the `boltz` import and ModelMT checks of the selected Python distribution | [Identity controls](../tests/test_providers.py) and [static wheel comparison](evidence/boltz_python.md#distribution-inspection) |
| `list_profiles` and `get_profile` | Built-in records only | [Offline browsing and exact selection](../tests/test_catalogue.py) |
| `open_asset_registry` and `verify_assets` | Standard library checks of caller-supplied files. No new engine, storage backend or result adapter. | [File roles, identity and relocation](assets.md) and [negative controls](../tests/test_assets.py) |
| `get_capabilities` | Checks only the requested route via `inspect_provider` or DepDigest discovery of `molsysmt`. An explicit asset selection adds a local file check. Sabueso and ViableMT stay unprobed during inspection. | [Limits of the observation](model_catalogue.md#check-the-selected-route) and [isolation tests](../tests/test_catalogue.py) |
| `check_request` | Checks declared metadata first. A compatible local request delegates to `get_capabilities`. No new provider, service, input reader or execution route. | [Scope and identities](requests.md) and [negative controls](../tests/test_requests.py) |

The reader and assessment use the [reviewed source environment](evidence/model_cases.md#reproduction).
DepDigest guards the optional MolSysMT import. [Installation hints](../modelmt/_depdigest.py)
are disabled for both pip and Conda pending verification of a released
reader in a clean environment. The [manifest](../pyproject.toml) defines
only a test extra. There is no automatic provider switch, predictor
executable, acquisition step or service call.

The [provider check](providers.md) uses `depdigest.is_installed` on the
shared top-level import. It checks the import origin and local distribution
records separately. Both installer hints are disabled for `boltz` because
the import alone cannot select a distribution. ArgDigest normalizes the
request, SMonitor supplies selection diagnostics and the report carries
ordinary discovery outcomes. This route uses no molecular reader,
quantities or scientific attribution. Review execution guards and
attribution again before adding any provider invocation.

## AlphaFold DB deposit

[ModelMT #20](https://git.uibcdf.org/MolI/modelmt/issues/20) uses the
[Sabueso reader at c75be3c](https://git.uibcdf.org/MolI/sabueso/src/commit/c75be3c192bcb3e2682813fc16fe95f311549909/sabueso/core/prediction_confidence.py).
The editable installation reported `0.14.0+310.gda861abc`. Retain both
observations. The source revision identifies the implementation reviewed
here. A public minimum version and clean acquisition route remain
unverified. This optional integration adds no installer hints, package
extra, executable or service. Sabueso is outside the registered
[member dependency graph](https://github.com/uibcdf/molsyssuite/blob/main/devguide/dependency_graph_policy.md).
The [BioEmu2 review](bioemu.md) adds no dependency or adapter.

ArgDigest handles the path argument. ModelMT checks the three bounded
regular files against its own receipt before DepDigest checks `sabueso`.
Sabueso reads the checked bytes of the ModelCIF and PAE from a private
temporary directory, including its second pass over the PAE. The
directory is removed on return or failure. The route requires writable
temporary space. No source path appears in the summary.

The absent package and a missing `get_prediction_confidence` entry
point raise `MissingReaderError`. Import and parser exceptions propagate.
An inconsistent response raises `EvidenceError` through SMonitor.
The [integration control](evidence/test_profiles.py) checks both public
paths, the independent digests, the mismatch between global values,
axis labels and all PAE cells through PyUnitWizard. The dedicated replay
requires this check for `--with-modelmt`. The [original study](evidence/README.md#source-and-provenance)
retains credit for the source data. No predictor, service, operation
journal or new assessment is implied by this read.

## Checks and limits

* [Small tests](../tests/test_offline.py) verify package import without
  loading a molecular reader, exercise a missing dependency in a subprocess
  and check argument errors, output indices and numerical boundaries.
  A substitute provider checks that a missing reader, an internal import
  failure and a returned Recorda record remain distinguishable.
  ArgDigest handles operation arguments. SMonitor supplies typed diagnostics.
  PyUnitWizard carries PAE and converts the distances to Å.
* In a separate local check, removing the reader attribute temporarily
  raised `MissingReaderError`. The [integration checks](evidence/test_profiles.py)
  preserve MolSysMT's own format errors on a digest mismatch or payload
  change. The [clean wheel check](evidence/boltz_python.md#isolated-cpu-checks)
  also raised `MissingReaderError` with MolSysMT absent. The
  [import failure control](#editable-reader-check) exercises a discoverable
  Python package with a missing internal module.
* With `return_recorda=True` on the four-slot fixture, MolSysMT recorded
  `offline_read`, the supplied digest, external verification, two valid
  entries, one missing and one invalid. ModelMT returns this operation
  directly. It has no separate Recorda or Ackredit integration. Keep
  [dataset credit](evidence/README.md#source-and-provenance) with the evidence.
* Python 3.14.10 source tests used development versions of ArgDigest,
  DepDigest, PyUnitWizard and SMonitor. The separate wheel checks used all
  four declared minima together without MolSysMT. The MolSysMT source
  revision identifies the reader more precisely than its editable package
  version.
* In the existing `MolI_dev@3.14` environment, `python -m pip check`
  returned 1 for three OpenFF Toolkit requirements, matching the second
  installation report in [MolI #103](https://git.uibcdf.org/MolI/MolI/issues/103).
  Conda lists `openff-forcefields` as a data package. Python reports
  that distribution, `openff-nagl` and `openff-nagl-models` missing.
  Neither offline operation requests an OpenFF conversion.

The starter [CI workflow](../.github/workflows/ci.yml) targets the base
installation. It has no provider qualification job. Follow the [required
replay](offline.md#reproduce-the-controls) for the source integrations.
The [standalone consumer](evidence/README.md#standalone-consumer) reads one
original AlphaFold DB deposit via Sabueso and checks ModelMT's assessment.
The [AlphaFold specialist](#alphafold-db-deposit) also uses Sabueso as
an optional runtime reader. An original Boltz-2 export, a clean
installation with the reader and receiving evidence from another component
remain open. The [Boltz comparison](evidence/boltz_python.md)
covers dependency resolution, CPU imports, CLI help and upstream tests.

## Editable reader check

On 28 December 2026 the MolSysMT checkout advanced from
[`942c8483`](https://git.uibcdf.org/MolI/molsysmt/commit/942c8483cfcd63ad5dc864c6caf76323359f27c1)
to [`673ea0466`](https://git.uibcdf.org/MolI/molsysmt/commit/673ea04666748dedeb780a40927e18adf67f7839).
The editable installation in `MolI_dev@3.14` reported
`0.23.0+1045.gbe9aadc06` both times. A fresh interpreter loaded the
updated checkout. `Prediction.reader_version` copies MolSysMT's version
string. Record the import location, Git revision and local changes
separately when reproducing a development result.

From the ModelMT repository root with sibling editable checkouts, use

```bash
python -I -B -c 'import molsysmt as m; print(m.__file__, m.__version__)'
git -C ../molsysmt rev-parse HEAD
git -C ../molsysmt status --short
```

Verify that the imported package belongs to the checkout being inspected.
The [reader](https://git.uibcdf.org/MolI/molsysmt/src/commit/673ea04666748dedeb780a40927e18adf67f7839/molsysmt/build/load_structure_prediction.py)
and [archive script](https://git.uibcdf.org/MolI/molsysmt/src/commit/673ea04666748dedeb780a40927e18adf67f7839/devtools/scripts/archive_structure_prediction.py)
retained identical bytes across the update. Both were also present at
the [0.25.0 source tag](https://git.uibcdf.org/MolI/molsysmt/src/commit/a1643f633df698094d1283d4069e87c6deb0a9e7/devguide/development_plan_0_24_0.md#source-tag-validation-decision-for-0250).
These observations describe source files. Testing a separately installed
reader in a clean environment remains open.

Two controls exercise the public operations without a predictor.

- [Discovery and import](../tests/test_offline.py) run in a fresh process
  with a temporary `molsysmt` package whose internal import fails.
  Discovery succeeds and readability stays unknown. Both `open_prediction`
  and `assess` preserve the missing submodule's name in `ModuleNotFoundError`.
- [Optional capture](evidence/test_reader_capture.py) compares the same
  synthetic archive with and without `return_recorda=True`. With
  [Recorda 0.3.3](https://git.uibcdf.org/MolI/recorda/commit/90017534c0d4019111f143f5b25c0301a901bb5a),
  the operation reopened from a temporary journal. Its external pin
  and counts matched. Both reads retained the same result ID, report,
  mappings, coordinates, confidence fields and missing values.

Run both checks with the reviewed MolSysMT checkout and Recorda available.
Confirm that both pass. A skipped capture provides no evidence for Recorda.

```bash
export MODELMT_MOLSYSMT=../molsysmt
python -B -m pytest --receptor=llm \
  tests/test_offline.py::test_discoverable_reader_preserves_missing_internal_import \
  devguide/evidence/test_reader_capture.py::test_recorda_capture_preserves_import
```

## Recorda delegation for archive reads

**Reviewed 29 December 2026** for [ModelMT #1](https://git.uibcdf.org/MolI/modelmt/issues/1#issuecomment-22574).
Both `modelmt.experimental.open_prediction` and
`modelmt.boltz.open_prediction` return the actual operation from
`molsysmt.build.load_structure_prediction` when requested. MolSysMT owns
that journal entry. The same pinned result can be read twice with distinct
operation IDs. An ordinary read requires no journal. A successful read can
return zero usable candidates.

Repeat the comparison when either entry point, the provider reader or
its capture policy changes. With the [development inputs](development.md)
and the [suite probe](https://git.uibcdf.org/MolI/MolSysSuite/src/commit/a358ab04ea8a9d37a8ba3da87a463a090b5315fa/devtools/probes/recorda_delegation.py)
available, run from the ModelMT root.

```bash
export MODELMT_MOLSYSMT=../molsysmt
export PYTHONPATH="$PWD/devguide/evidence"
python -B -m pytest --receptor=llm -p no:cacheprovider -c pyproject.toml \
  tests/test_offline.py::test_recorda_delegation_preserves_the_failed_slot \
  devguide/evidence/test_reader_capture.py::test_recorda_capture_preserves_import \
  devguide/evidence/test_profiles.py::test_modelmt_receives_empty_archive \
  ../MolSysSuite/devtools/probes/recorda_delegation.py
```

Check for one provider call per read, the reader's own operation ID and
parent, the same outcomes with capture on and off, and reopening by ID.
The synthetic partial archive has two valid, one invalid and one missing
slot. A second archive retains four missing slots. Hiding payloads keeps
the operation ID while omitting the path and digest. Excluding the profile
leaves no operation ID.

The four local and three suite cases passed with ModelMT
[`129f2ab`](https://git.uibcdf.org/MolI/modelmt/commit/129f2ab8fee19086974d37d2df6c38b149e5950d),
MolSysMT [`950998d1e`](https://git.uibcdf.org/MolI/molsysmt/commit/950998d1e4703c7ba29ae48ba357726a6b30ad0e)
and Recorda [`90017534`](https://git.uibcdf.org/MolI/recorda/commit/90017534c0d4019111f143f5b25c0301a901bb5a).
The [independent suite check](https://git.uibcdf.org/MolI/MolSysSuite/src/commit/a358ab04ea8a9d37a8ba3da87a463a090b5315fa/devguide/rollouts/recorda_integration_139_20261229.md#reproducing-the-source-checks)
used a different source set. Keep its revisions with its observations.

This delegation covers the recorded Boltz archive read only. The
AlphaFold deposit has a content ID and no operation journal. A future
capture of that read or of `assess` needs its own review of decisions,
inputs, omissions and failure evidence.
