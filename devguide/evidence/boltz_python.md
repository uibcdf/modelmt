# Which Boltz distribution can use Python 3.14?

[Boltz review](../boltz.md) · Packaging evidence, 27 December 2026

**Keep Python 3.14 for ModelMT.** The [official distribution](https://pypi.org/project/boltz/2.2.1/)
excludes this interpreter. [boltz-community 2.16.2](https://pypi.org/project/boltz-community/2.16.2/)
is a separately maintained implementation with Python 3.14 test evidence.
Its base requirements resolved locally in a simulation. Neither distribution
is required for [reading a saved result](../offline.md).

## Are these different models?

Boltz-1 and Boltz-2 name models. The packages `boltz` and `boltz-community`
distribute code that can run them. The [community project](https://github.com/Novel-Therapeutics/boltz-community)
forked the [original code](https://github.com/jwohlwend/boltz). Its version
2.16.2 identifies a software release. It says nothing about the revision
of the weights used for a particular result.

We compared the constants in `boltz/main.py` in both verified wheels below.
The same two default URLs appear for each of `boltz1_conf.ckpt`,
`boltz2_conf.ckpt` and `boltz2_aff.ckpt`. Even the
[original code](https://github.com/jwohlwend/boltz/blob/v2.2.1/src/boltz/main.py#L32-L47)
uses the `boltz-community` namespace on Hugging Face. That name in an
asset URL cannot identify the Python package that produced an archive.
These URLs can change contents. We compared no weight bytes.

The [community changes](https://github.com/Novel-Therapeutics/boltz-community#readme)
include reporting chain labels in confidence JSON and returning a failure
exit code while preserving successful outputs. The [2.16.0 release](https://github.com/Novel-Therapeutics/boltz-community/releases/tag/v2.16.0)
also describes a per-record pTM fallback affecting confidence and ranking
in mixed batches. A shared checkpoint therefore leaves numerical agreement,
candidate order and output layout to be checked for the chosen profiles.

For ModelMT, keep one Boltz integration with an explicit distribution
and version for each supported implementation. Associate a verified
checkpoint digest and effective settings with a run when available.
For a saved result labelled only `Boltz-2`, keep the distribution unknown.

## Where the official restriction comes from

The [8 June 2025 change](https://github.com/jwohlwend/boltz/commit/c99b5ec1edbecceeaca3aa7c927dc671aeba97ba)
added the interpreter ceiling in `pyproject.toml`. The commit states the
change without identifying a runtime failure. The first release with the
ceiling was [2.1.0](https://github.com/jwohlwend/boltz/blob/v2.1.0/pyproject.toml).
The [current official source](https://github.com/jwohlwend/boltz/blob/main/pyproject.toml)
still listed 2.2.1 at review. A wheel marked `py3-none-any` remains
subject to its `Requires-Python` field.

We read all 18 releases listed by the [PyPI project index](https://pypi.org/pypi/boltz/json)
and each version's JSON metadata. The table groups releases by their
relevant requirements. It distinguishes the software version from the
Boltz-1 and Boltz-2 model names.

| Official package | Python metadata | Consequence on CPython 3.14 |
| --- | --- | --- |
| 2.1.0, 2.1.1, 2.2.0, 2.2.1 | `>=3.10,<3.13` | pip excludes all four before loading code. |
| 2.0.0 through [2.0.3](https://github.com/jwohlwend/boltz/blob/v2.0.3/pyproject.toml) | `>=3.10` | NumPy `>=1.26,<2` and Numba `==0.61.0` still prevent a supported environment. |
| 1.0.0 | `>=3.10` | NumPy `==1.26.3` and the same Numba pin. |
| 0.1.0 through 0.4.1 | `>=3.9` | NumPy `==1.26.3`. These earlier packages predate Boltz-2. |
| [0.0.0](https://pypi.org/project/boltz/0.0.0/) | `>=3.10` | The 2024 distribution declares no dependency set establishing a working installation. |

Two independent checks explain why deleting the ceiling would be
insufficient. [NumPy 1.26.4](https://numpy.org/doc/stable/release/1.26.4-notes.html)
supports Python 3.9–3.12. The [Numba 0.61.0 source build](https://github.com/numba/numba/blob/0.61.0/setup.py#L20-L46)
rejects Python 3.14 and later. We also compared the non-yanked wheel
tags on PyPI against `packaging.tags.sys_tags()` on this host. There were
zero matching files for NumPy 1.26.4, Numba 0.61.0, SciPy 1.13.1,
Gemmi 0.6.5, dm-tree 0.1.8, scikit-learn 1.6.1, Biopython 1.84
and PyYAML 6.0.2. Wheel absence alone leaves source builds untested.

## Community implementation

The [fork announcement](https://github.com/jwohlwend/boltz/issues/648)
and [release history](https://github.com/Novel-Therapeutics/boltz-community/releases)
describe dependency updates and behavioral changes. Version 2.16.2
requires Python `>=3.11`, NumPy `>=2.3.2`, Numba `>=0.63.0`, SciPy
`>=1.16.1` and Torch `>=2.10`. PyPI links the release to
[215a652d](https://github.com/Novel-Therapeutics/boltz-community/tree/215a652df9435dbcdd2af88a5898e873c5b4d412).
The [CPU jobs](https://github.com/Novel-Therapeutics/boltz-community/actions/runs/52024787786)
passed on Python 3.14 with Torch 2.10.0 and 2.15.0 and on Python 3.11
with Torch 2.10.0. The [GPU job](https://github.com/Novel-Therapeutics/boltz-community/actions/runs/52024787830)
also passed. Its name alone cannot establish its interpreter or support
for the local GPU. GitHub CLI 2.46.0 was below GH Run Receptor's minimum,
so we verified the job names, revision, conclusions and test steps via
the public Actions API.

Both wheels contain `boltz/main.py` and register `boltz = boltz.main:cli`.
Keep them in separate evaluation environments. Record the distribution,
version, imported module origin and implementation revision. A successful
`import boltz` alone cannot identify the provider. Check [PATCHR](../boltz.md#proposed-first-live-boundary)
for the same ambiguity. Never select the fork as an automatic fallback.

| Reviewed PyPI wheel | SHA-256 |
| --- | --- |
| `boltz-2.2.1-py3-none-any.whl` | `b8c62bbdede1922931d9203118f62c858f11aa699bf91fd4c05a5ed6a6d8b4fc` |
| `boltz_community-2.16.2-py3-none-any.whl` | `2e900a6139f2d0824b3dcadfc9f5f974935411694b104a8ef696c6aca45ebb72` |

## Resolver experiment

Linux x86-64, CPython 3.14.10, pip 26.2.2, packaging 26.3.
Against the local distribution metadata, 2 of 23 direct requirements
of the official 2.2.1 matched, 8 conflicted and 13 were absent. For the
fork, 10 of 22 matched, none conflicted and 12 were absent. These counts
exclude extras. Compare `Requires-Dist` with `importlib.metadata.version`
using `packaging.requirements.Requirement` and the current environment markers.

We simulated fresh resolutions from PyPI with `pip --isolated --no-cache-dir
install --dry-run --ignore-installed --only-binary=:all: --report ...`.
No engine was installed or imported.

| Request | First result |
| --- | --- |
| `boltz==2.2.1` | Rejected by the Python version check. |
| `boltz==2.0.3` | No compatible NumPy 1.26 wheel. |
| `boltz-community==2.16.2` | No binary for `antlr4-python3-runtime==4.9.*` required by Hydra. |

For the second community check, we verified the [ANTLR 4.9.3 source](https://pypi.org/project/antlr4-python3-runtime/4.9.3/#files)
against SHA-256 `f224469b4168294902bb1efa80a8bf7855f24c99aef99cbefc1bcd3cce77881b`.
We inspected its build configuration and built one temporary pure Python
wheel offline with `pip wheel --no-index --no-deps --no-build-isolation`,
Setuptools 84.2.1 and wheel 0.48.0. We repeated the dry run with
`--find-links` pointing to that wheel and `--constraint` fixing the ten
direct requirements already present here.

```text
numpy==2.5.5
rdkit==2026.9.2
requests==2.34.2
pandas==3.1.1
pyyaml==6.0.3
biopython==1.88
scipy==1.18.1
numba==0.68.1
gemmi==0.7.5
scikit-learn==1.9.1
```

pip selected 101 distributions including Torch 2.16.0, Hydra 1.3.8
and OmegaConf 2.3.1. Torch differs from the two Python 3.14 CPU jobs.
The simulation covered the base distribution in isolation from other
environment constraints. Local imports, the CUDA extra, checkpoint
compatibility, memory fit and numerical agreement remain untested.
Retain the official Python 3.12 comparison as a separate candidate.
