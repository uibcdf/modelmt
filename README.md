# ModelMT

**Molecular structure prediction and model assessment**

A predictor returns several structures. One sample has the highest overall
score, another agrees better with observations in the region of interest,
and a third has no usable coordinates. A scientist needs to recover all
three outcomes and explain why the answer changes with the question.

ModelMT is a proposed scientific component of MolSysSuite within **MolI**,
the Molecular Intelligence platform. Its two proposed responsibilities are
generating structural candidates for supplied molecular identities and
assessing structural models from any source. Researchers should be able to
use either capability directly, including without Moli, the optional agent.

**Project definition and offline evidence.** This repository contains the
[developer guide](devguide/README.md), a
[comparison against two reference copies](devguide/evidence/README.md)
and a [worked example of related samples](devguide/collective_analysis.md).
There is no installable ModelMT package, qualified predictor, public API
or release.
The specialist modules discussed here are proposals. No weights are included.

- [What would ModelMT do?](devguide/charter.md)
- [What should a mature ModelMT enable within MolI?](devguide/scientific_vision.md)
- [Which conclusions survive a change in evidence?](devguide/design_review.md)
- [How could a scientist challenge a result in MolI?](devguide/moli_integration.md)
- [How would it work with MolSysMT, BindingMT and other components?](devguide/boundaries.md)
- [What should users be able to ask?](devguide/operations.md)
- [What would justify a scientific claim?](devguide/validation.md)
- [Where does implementation start?](devguide/implementation_plan.md)

Follow [ModelMT #1](https://git.uibcdf.org/MolI/modelmt/issues/1) for
local review and [MolSysSuite #146](https://git.uibcdf.org/MolI/MolSysSuite/issues/146)
for scope and admission. This repository records a proposal independently of
the central membership decision.
