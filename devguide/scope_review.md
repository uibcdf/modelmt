# Which model operations should MolSysSuite share?

[Guide](README.md) · Scope review of 27 December 2026 ·
[ModelMT #1](https://git.uibcdf.org/MolI/modelmt/issues/1) ·
[MolSysSuite #146](https://git.uibcdf.org/MolI/MolSysSuite/issues/146)

## Recommendation

Develop ModelMT as the place where a scientist can work directly with a
molecular AI model and check what an output means for its actual input.
Offer the same operations to domain components. Start with structural
prediction and assessment. Test the proposed wider role against results
that contain no coordinates before choosing common Python types.

[MolI #16](https://git.uibcdf.org/MolI/MolI/issues/16) keeps scientific
responsibilities distributed. The [original proposal](https://git.uibcdf.org/MolI/modelmt/src/commit/015ea4a9242e400b73d633b535f29cb1e19b6dde/devguide/charter.md)
gave ModelMT a structural remit. Extending it to reusable model operations
across tasks is a proposal for review. It gives no component a new
dependency and transfers no existing adapter.

## What the neighbouring projects show

The following observations come from the cited source revisions, tests
and study reports. The [four-case comparison](evidence/model_cases.md)
also exercised the MolSysMT archive reader and ViableMT's retained
batch profiles. These examples use the owners' tools directly.

### Proteins

In the [1S3P comparison](https://git.uibcdf.org/MolI/molsysmt/src/commit/942c8483cfcd63ad5dc864c6caf76323359f27c1/devguide/scientific_models/protein.md#two-predictions-for-one-protein),
two published predictions share the displayed identifier and function
term. One used sequence alone and the other also used contacts. A table
keyed by identifier and term lost one prediction. The
[ProteinMT follow-up](https://git.uibcdf.org/MolI/proteinmt/src/commit/b992d6d6275631403aa435b48966790c1fc04c55/devguide/evidence/README.md)
also checks for exchanged data under unchanged identifiers.

**Implication.** Preserve each occurrence and verify its link to the
input evidence. A correction to contacts should flag the calculation
that consumed them. ProteinMT would evaluate the consequence
for the functional claim under [its own scope](https://git.uibcdf.org/MolI/MolSysSuite/issues/145).

### Peptides

The [PeptideMT composition tests](https://git.uibcdf.org/MolI/peptidemt/src/commit/f2a0d160b8c7d7b42e03df7ce2535a23f46eab28/tests/test_assessment_composition.py)
use invented results. They preserve distinct input views, a failed row
and an unsupported field. Two runs can call their output `score` and
produce different selections. Changing context while keeping sequence
letters fixed can invalidate composition.

**Implication.** Return the observed value with its task, occurrence and
effective input. Reuse PeptideMT's assessment and selection machinery.
Giving a model access to a sequence does not imply it evaluated every
chemical annotation supplied to the specialist.

### Small molecules

[ViableMT's experimental ADMET-AI route](https://git.uibcdf.org/MolI/viablemt/src/commit/2138441eac76d0208d05c05ae90b7e551b7af562/devguide/M6_ADMET_AI.md)
retains 41 native outputs and defines findings for eight tasks. Its
[tests](https://git.uibcdf.org/MolI/viablemt/src/commit/2138441eac76d0208d05c05ae90b7e551b7af562/tests/test_admet_profile.py)
check repeated molecular inputs in a batch, their individual identifiers
and access to a saved profile without the engine.

**Implication.** A common operation should preserve the evaluated
representation, every native task and the link to each input row.
ViableMT already owns this integration and interprets the selected
endpoints. Use its saved results to test the boundary before considering
any change in implementation ownership.

### Structures, complexes and samples

The [MolSysMT single-chain reader](https://git.uibcdf.org/MolI/molsysmt/src/commit/942c8483cfcd63ad5dc864c6caf76323359f27c1/molsysmt/build/load_structure_prediction.py)
can report failed slots alongside usable coordinates and confidence.
[BindingMT](https://git.uibcdf.org/MolI/bindingmt/src/commit/48aa084d0b800b33ed439eac2fa70a3b44d109e6/devguide/SCIENTIFIC_SCOPE.md)
needs explicit partner roles for joint predictions. Its proposed Boltz
route remains a separate question. [LandscapeMT](https://git.uibcdf.org/MolI/landscapemt/src/commit/3807806f00b53fb2769acdbf1f404b8888c08d15/README.md)
requires evidence about sampling to interpret a set of structures.

**Implication.** Delegate existing archive reading to MolSysMT. Test
whether the same identified structural result can support a separate
assessment and an association study. Reusing one sample gives neither
independent replication nor evidence of its population.

## The next review exercise

Use saved or explicitly synthetic records. Start with one supplied
identity and two structural samples. Contrast that with one proposal
of a new identity and two samples of the proposal. Then add a property
result with no coordinates. The [worked cases](architecture_cases.md)
show the expected distinctions on paper. The following checks still
require independent examples and consumer tests.

1. **Identify the common facts.** Recover the requested task, original
   and effective inputs, model and implementation revisions where known,
   actual access route, outcomes and original artifacts. Keep a reported
   execution distinct from an observed import.
2. **Keep the scientific differences.** A changed identity contradicts
   the first request. In the second it needs a link to the parent and a
   specialist's assessment of the allowed changes. In the third, check
   the endpoint and evaluated subject without inventing a structure.
3. **Challenge the links.** Reorder the records, repeat one display
   occurrence and exchange two outputs under their original labels.
   Recover the same valid associations. Reject a contradicted link or
   report insufficient evidence to check it. Preserve failures.
4. **Substitute one provider.** Use the [comparison exercise](provider_comparison.md)
   to expose differences in inputs, coverage and score definitions.
   Record what a direct caller and the receiving specialist can each
   verify offline. Keep any incompatible comparison visible.

If only a file conversion is missing, extend the existing reader. If
only one specialist needs an operation, keep it with that specialist.
Propose sharing a model operation when independent consumers can use the
same verified result and the team can identify which duplicated work
would disappear. Document the cost of maintaining provider revisions,
optional dependencies and compatibility with older results. A separate
technical library would need its own evidence under MolI #16.

The [ownership map](boundaries.md) identifies the parties to that review.
The [implementation plan](implementation_plan.md) keeps the first delivery
bounded while those decisions are open.
