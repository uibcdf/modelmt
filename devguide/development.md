# Development, data and governance

[Guide](README.md) · Current review stage

## Working on this repository

Start with [AGENTS.md](../AGENTS.md), [the shared guide](../MOLSYSSUITE_GUIDE.md)
and [the reporting protocol](reporting_protocol.md). The initial guide
snapshot is byte-identical to the [central revision](https://git.uibcdf.org/MolI/MolSysSuite/src/commit/e0685579f48ba90cfea17d23f1df297fd62957cc/MOLSYSSUITE_GUIDE.md)
with SHA-256 `999e527f1e2014ec74491e3ca4d4ff994ddc0465f93390bfd9e4b3c80efd9abb`.

MolSysSuite [registered ModelMT](https://git.uibcdf.org/MolI/MolSysSuite/src/commit/20166aa343637df56fb214ebada4d941edb8f626/suite.toml)
as an active, incubating primary scientific component on 27 December 2026.
The common guide matches the registered source. The [reporting tools](reporting_protocol.md#local-reports)
are the first part of the official starter adopted here. The [scope decision](https://git.uibcdf.org/MolI/MolSysSuite/src/commit/934d3b2ef2c6f9b91b2a41e992d417c671a1f390/devguide/rollouts/component_admissions_20261227.md#modelmt)
keeps the existing MolSysMT reader available. MolSysSuite has
[registered the first root manifest](#package-adoption).

Keep the charter and proposed interfaces consistent with owner decisions.
Distinguish an executable test from an illustrative Python sketch. Before
publishing changes, inspect the diff, verify local links and run the
applicable checks from the repository root.

```bash
git diff --check
python devtools/devguide_index.py --check
ruff check .
ruff format --check .
python -m pytest --receptor=llm tests
python -m pytest --receptor=llm devguide/evidence
```

For changes to dependencies, environments or workflows, review the
[route inventory](../devtools/dependency_routes.toml) and run
`python -B ../MolSysSuite/devtools/scripts/dependency_routes.py --root .`
in a sibling workspace. The [suite check](https://git.uibcdf.org/MolI/MolSysSuite/src/commit/df34b21f796c1abdc5a69736b7c9393fd2ffd08b/devguide/dependency_route_preflight.md)
compares declarations and reviewed workflow hashes. It does not solve
the environments.

The [study replay](evidence/README.md) requires six reference checks
under the import and socket diagnostic. The [model cases](evidence/model_cases.md#reproduction)
add three. The [experimental package](offline.md#reproduce-the-controls)
adds six [integration checks](evidence/test_profiles.py) and five
[consumer controls](evidence/test_consumer.py).
Ordinary pytest also runs three launcher regressions,
four [collection checks](collective_analysis.md), five
[synthetic life cycle checks](evidence/test_lifecycle.py) and the
[proposal attribution checks](pepmlm.md#reproduce-the-example).
The [optional capture comparison](optional_engine_review.md#editable-reader-check)
runs separately from the dedicated replay and needs Recorda.

| Optional input for ordinary pytest | Checks skipped if unset |
| --- | --- |
| `MODELMT_SAMPLE` | Four original-file checks, the AlphaFold specialist, one ModelMT comparison and the standalone consumer using the Sabueso capture |
| `MODELMT_MOLSYSMT` | Five archive checks using the pinned MolSysMT staging command and one optional Recorda comparison |
| `MODELMT_VIABLEMT` | One batch check requiring the pinned ViableMT receipt and eight retained profiles |

A configured path with missing or changed inputs fails its check. The
dedicated replay requires the variables for the selected mode. Run the
ModelMT profiles from the source root using `python -m`.

## What can we develop on Ixtlilton?

**Local check on 27 December 2026.** The current setup is sufficient to
review the [Python interface](public_api_design.md), replay the four cases
and develop small offline readers and comparisons. On this host Linux
reported 20 logical CPUs and 60 GiB of RAM. The driver reported three
RTX 2080 Ti devices with 11 GiB each. Budget each device separately.
These observations describe installed capacity. A job still needs the
resources allowed by the [site operator](https://git.uibcdf.org/MolI/MolI-Infraestructura/src/commit/1abd05f015bb1a6be9a2b837041c2fa8d69b84e8/operations/ixtlilton-local-ci.md#interim-manual-work-on-ixtlilton).

With the [extended replay inputs](evidence/model_cases.md#reproduction),
GPU visibility disabled and native thread counts limited to one, a single
run passed all nine checks with zero blocked attempts. GNU time reported
5.37 s elapsed and a maximum resident set of 236884 KiB. This measures
one small offline replay, including Python startup. It gives no estimate
for loading weights, a large archive or a whole collection.

```bash
export NUMEXPR_NUM_THREADS=1 NUMBA_NUM_THREADS=1 RAYON_NUM_THREADS=1
timeout 90s /usr/bin/time -f 'elapsed=%e seconds, maximum RSS=%M KiB, exit=%x' \
  python devguide/evidence/replay_offline.py --with-model-cases
```

**Local inference needs its own evaluation.** The development interpreter
had Python 3.14.10 and NumPy 2.5.5. Its distribution metadata listed
neither Torch nor Boltz. The [MolSysMT review of Boltz 2.2.1](https://git.uibcdf.org/MolI/molsysmt/src/commit/942c8483cfcd63ad5dc864c6caf76323359f27c1/devguide/scientific_models/execution.md#local-feasibility)
records Python below 3.13 and NumPy below 2. In [two clean CPU environments](evidence/boltz_python.md#isolated-cpu-checks),
`boltz-community` 2.16.2 and ModelMT passed installation, import and
package checks on Python 3.14.10. Both environments excluded MolSysMT.
The official Python 3.12 comparison and execution with weights remain open.
[ViableMT's ADMET-AI measurements](https://git.uibcdf.org/MolI/viablemt/src/commit/2138441eac76d0208d05c05ae90b7e551b7af562/devguide/M6_BATCH_RECEIVING.md)
show one use of this GPU type under a different environment and workload.

For a future [authorized trial](implementation_plan.md#4-qualify-a-first-local-engine-separately),
record the chosen model and assets, input size, batch size, device and
precision. Measure peak device and host memory, disk use and time for
loading, execution and release. Use those measurements and the intended
throughput to decide whether larger hardware is warranted.

## Data lifecycle

Commit reviewed documentation, code and small redistributable fixtures.
Reuse a provider's verified shared inputs in place when the provider
already maintains them. ModelMT-specific reusable inputs outside Git would
live under `<site-root>/modelmt/local_data/`. Ixtlilton uses
`/fast_data_2/MolI` as the site root. Preserve revision, trusted digest,
rights, source, authorized group access and a responsible owner. Do not
duplicate datasets between developer checkouts. No new shared data
directory or model assets are required for the study.

Store generated work in an operator-owned run directory. Use the site's
private disk-backed scratch for large outputs or disposable environments.
Small regenerable caches may be local and ignored. Preserve only required
receipts and verification artifacts, confirm jobs have stopped and remove
temporary files when the purpose ends. Keep secrets, weights and sensitive
inputs out of Git and journals.

## Package adoption

The [reporting tools](https://git.uibcdf.org/MolI/modelmt/commit/a5701a3f666179a845e4e76e9d487f60cfbff80b)
come from [PR #3](https://git.uibcdf.org/MolI/modelmt/pulls/3).
The package adds the starter's build configuration, MIT notice and checks.
See the [first root manifest](https://git.uibcdf.org/MolI/modelmt/src/commit/b20bb9f58626cc5c07db5c20d422f6611d266acb/pyproject.toml),
the [current manifest](../pyproject.toml) and the [dependency review](optional_engine_review.md).
The [first manifest comparison](https://git.uibcdf.org/MolI/MolSysSuite/issues/146#issuecomment-17834)
identified four required suite libraries and one test tool to register.
MolSysSuite [registered those dependencies](https://git.uibcdf.org/MolI/MolSysSuite/src/commit/df34b21f796c1abdc5a69736b7c9393fd2ffd08b/devguide/rollouts/component_admissions_20261227.md#first-modelmt-manifest)
and the optional MolSysMT integration, then removed ModelMT's temporary
missing-manifest exception. [ModelMT #1](https://git.uibcdf.org/MolI/modelmt/issues/1)
tracks verification of the source and installation.

The subsequent [provider inspection](providers.md) adds `packaging>=23.2`
as a direct external requirement for distribution name validation,
version parsing and Python specifiers. See the [23.2 change](https://packaging.pypa.io/en/stable/changelog.html)
and the [check of the minimum](evidence/boltz_python.md#distribution-inspection).
The review of the first manifest predates this addition.

On 27 December 2026 the [central checker](https://git.uibcdf.org/MolI/MolSysSuite/src/commit/77f67433c066895cfd35003777624856ca6762e4/devtools/scripts/check_repository.py)
checked the source against published `policy-v1.6.0` (commit `698fbdfd`)
with the admission above. It exited with status 1 and three outstanding
[badge findings](https://git.uibcdf.org/MolI/MolSysSuite/src/commit/77f67433c066895cfd35003777624856ca6762e4/devguide/repository_badges.md#forgejo-admission-review).
The README shows the registered role and links directly to the MIT notice.

| Finding | Available | Still needed |
| --- | --- | --- |
| `POLICY_BADGE` | [Policy workflow](../.github/workflows/molsyssuite-policy.yml) | Verified hosted workflow status endpoint |
| `PYTHON_BADGE` | [Target matrix](../.github/workflows/ci.yml) and local Python 3.14 source checks | Installed evidence across the declared range |
| `LICENSE_BADGE` | [License](../LICENSE) | Verified public image and destination |
