# Optional dependencies and Python provider inspection

[Development](development.md#package-adoption) · Source review, 27 December 2026

The [suite decision](https://git.uibcdf.org/MolI/MolSysSuite/src/commit/934d3b2ef2c6f9b91b2a41e992d417c671a1f390/devguide/rollouts/component_admissions_20261227.md#modelmt)
accepts two offline operations for development. [ModelMT #1](https://git.uibcdf.org/MolI/modelmt/issues/1)
tracks local review and [MolSysSuite #146](https://git.uibcdf.org/MolI/MolSysSuite/issues/146)
records the [first manifest review](development.md#package-adoption). See the [optional engine contract](https://git.uibcdf.org/MolI/MolSysSuite/src/commit/e0685579f48ba90cfea17d23f1df297fd62957cc/devguide/optional_engine_integration.md).

| Experimental operation | Provider and access | Evidence |
| --- | --- | --- |
| `open_prediction` and `Prediction.to_molsys` | [MolSysMT Python reader](https://git.uibcdf.org/MolI/molsysmt/src/commit/942c8483cfcd63ad5dc864c6caf76323359f27c1/molsysmt/build/load_structure_prediction.py) for a local manifest, then `molsysmt.copy` for a selected view | [Direct read](evidence/test_model_cases.py) and [ModelMT read](evidence/test_profiles.py) of artificial input, with missing slots, changed bytes and index checks |
| `assess` | ModelMT assessment using `molsysmt.get` and `molsysmt.structure.get_distances` for two single-frame native systems | [Reference control](evidence/test_reference.py) and [mapped comparison](offline.md#compare-explicitly-mapped-sites) with explicit quantities and support |
| `inspect_provider` | DepDigest discovery of the `boltz` import and ModelMT checks of the selected Python distribution | [Identity controls](../tests/test_providers.py) and [static wheel comparison](evidence/boltz_python.md#distribution-inspection) |
| `list_profiles` and `get_profile` | Built-in records only | [Offline browsing and exact selection](../tests/test_catalogue.py) |
| `open_asset_registry` and `verify_assets` | Standard library checks of caller-supplied files. No new engine, storage backend or result adapter. | [File roles, identity and relocation](assets.md) and [negative controls](../tests/test_assets.py) |
| `get_capabilities` | Checks only the requested route via `inspect_provider` or DepDigest discovery of `molsysmt`. An explicit asset selection adds a local file check. Sabueso and ViableMT remain references to previous studies. | [Limits of the observation](model_catalogue.md#check-the-selected-route) and [isolation tests](../tests/test_catalogue.py) |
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
  also raised `MissingReaderError` with MolSysMT absent. A broken
  installation test remains open.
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
Sabueso stays a study dependency. An original Boltz-2 export, a clean
installation with the reader and receiving evidence from another component
remain open. The [Boltz comparison](evidence/boltz_python.md)
covers dependency resolution, CPU imports, CLI help and upstream tests.
