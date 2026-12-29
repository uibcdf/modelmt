# ModelMT

[![MolSysSuite: Scientific Component](https://img.shields.io/badge/MolSysSuite-scientific%20component-0b7285?labelColor=24292f)](https://github.com/uibcdf/molsyssuite/blob/main/devguide/repository_badges.md#scientific-component)

**Model Multi-Toolkit**

ModelMT is an incubating scientific component of MolSysSuite within **MolI**,
the Molecular Intelligence platform. Its purpose is to help researchers
and other components work with **molecular AI models** for proteins,
peptides, small molecules and their complexes.

Researchers would be able to inspect a model's capabilities and versions,
run supported tasks, reopen saved results and compare methods on the
same molecular question. PeptideMT, BindingMT and ProteinMT
could use the same operations while retaining their own scientific
decisions. Researchers could also use ModelMT directly without an agent.

**Explore ModelMT.** From the repository root or an installation of
this development version, list the available technologies, check what
one supports and ask about a single output of an invented example.

```bash
python -m modelmt.experimental
python -m modelmt.experimental --technology PepMLM
python -m modelmt.experimental --example PepMLM --output s1
```

The [Python assistant](devguide/assistance.md) offers the same guidance,
including a JSON summary for other components. It checks the local
environment only when you explicitly choose a catalogue profile to inspect.

If you know the technology, use its [experimental Python module](devguide/technologies.md).
For example, open an invented report and ask about one recorded output.

```python
from modelmt import bindcraft

report = bindcraft.example()
print(bindcraft.explain(report, result_id=report.result_id, output_id="s2"))
```

The [four report guides](devguide/reports.md) also cover DiffPepBuilder,
PepPrCLIP and BindCraft. They explain which attempt produced each record,
what is missing and where an interpretation would go beyond the evidence.
The reader accepts ModelMT review files only. It cannot open native
exports or run these technologies.

**First application — structural prediction and independent assessment.**

A predictor returns several structures. One sample has the highest overall
score, another agrees better with observations in the region of interest,
and a third has no usable coordinates. A scientist needs to recover all
three outcomes and explain why the answer changes with the question.

The [experimental Python package](devguide/offline.md) reopens pinned
single-chain archives through MolSysMT, preserves failed attempts and
compares explicitly matched sites in two structures. These operations
work without a predictor or model weights. The
[AlphaFold module](devguide/alphafold.md#alphafold-db-receiving-case)
also reopens one original AlphaFold DB deposit through Sabueso, explains
why both reported confidence values matter and verifies the directed
error matrix. The [experimental catalogue](devguide/model_catalogue.md)
lets callers find five profiles by task, representation, route or output.
It records evidence for saved results separately from observations of
the two Boltz Python distributions. A caller can also
[verify a versioned set of local files](devguide/assets.md) against a
trusted manifest without loading a model. [Request checks](devguide/requests.md)
combine these observations with the caller's task, ordered input references,
outputs and count limits. They report why the request cannot run.
The [scope review](devguide/scope_review.md)
explores how other model outputs could share this infrastructure.

**Project definition and offline evidence.** This repository contains the
[developer guide](devguide/README.md),
[four offline cases](devguide/evidence/model_cases.md), a
[comparison against two reference copies](devguide/evidence/README.md)
and a [worked example of related samples](devguide/collective_analysis.md).
This is development source. There is no stable API, qualified predictor
or public release. See the [starter license notice](LICENSE).

- [How can I run the offline examples?](devguide/offline.md)
- [Can a separate program verify the deposited model and both comparisons?](devguide/offline.md#verify-a-deposit-from-a-separate-program)
- [Which Boltz distribution does my Python environment see?](devguide/providers.md)
- [Which Boltz implementations support Python 3.14?](devguide/evidence/boltz_python.md)
- [What would ModelMT do?](devguide/charter.md)
- [Which models are under consideration, and why Boltz-2 and AlphaFold first?](devguide/engine_inventory.md)
- [What would it take to reopen a BioEmu2 ensemble?](devguide/bioemu.md)
- [Which of the 15 methods requested by PeptideMT have ModelMT profiles?](devguide/peptidemt_inventory.md)
- [How can eight saved results share four identifiers?](devguide/evidence/model_cases.md#reading-outputs-without-coordinates)
- [How can I find a model profile for my task?](devguide/model_catalogue.md)
- [How can I check a local copy of model assets?](devguide/assets.md)
- [What would prevent a particular request from running?](devguide/requests.md)
- [How can I audit a change of implementation or local files?](devguide/requests.md#audit-one-request-across-four-checks)
- [How do I check a candidate reference after moving an archive?](devguide/implementation_plan.md#check-a-saved-sample-reference)
- [How would I use ModelMT from Python or another component?](devguide/public_api_design.md)
- [How would ModelMT identify, run and inspect a model?](devguide/architecture.md)
- [What happens when the weights change?](devguide/architecture_cases.md#changing-the-weights)
- [What should a mature ModelMT enable within MolI?](devguide/scientific_vision.md)
- [Which conclusions survive a change in evidence?](devguide/design_review.md)
- [How could a scientist challenge a result in MolI?](devguide/moli_integration.md)
- [How would it work with MolSysMT, BindingMT and other components?](devguide/boundaries.md)
- [What should users be able to ask?](devguide/operations.md)
- [What would justify a scientific claim?](devguide/validation.md)
- [Where does implementation start?](devguide/implementation_plan.md)

Follow [ModelMT #1](https://git.uibcdf.org/MolI/modelmt/issues/1) for
local review. The [suite decision](https://git.uibcdf.org/MolI/MolSysSuite/src/commit/934d3b2ef2c6f9b91b2a41e992d417c671a1f390/devguide/rollouts/component_admissions_20261227.md#modelmt)
accepts the first two offline profiles for development. The broader model
management proposal remains under review.
