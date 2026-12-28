# First implementation plan

[Guide](README.md) · Milestones and outstanding checks

Milestones 1–4 cover structural prediction and assessment. The broader
[mission](charter.md) also raises questions about models that produce
other kinds of results. Review those questions before generalizing the
structural interfaces.

## 0. Resolve ownership and establish the repository baseline

The [suite decision](https://git.uibcdf.org/MolI/MolSysSuite/src/commit/934d3b2ef2c6f9b91b2a41e992d417c671a1f390/devguide/rollouts/component_admissions_20261227.md#modelmt)
admitted ModelMT and accepted the two offline profiles for development.
ModelMT owns provider implementations, prediction evidence and method
validation. [ModelMT #1](https://git.uibcdf.org/MolI/modelmt/issues/1)
tracks local review.
Resolve the [open decision on single-chain prediction](boundaries.md#open-decision-on-single-chain-prediction)
with [MolSysMT #755](https://git.uibcdf.org/MolI/molsysmt/issues/755).
Record the agreed division of work for joint predictions with
[BindingMT #55](https://git.uibcdf.org/MolI/bindingmt/issues/55).
Existing consumers must remain usable during review.

The [experimental catalogue](model_catalogue.md) covers the Boltz-2
archive, an AlphaFold DB deposit, saved ADMET-AI results and two Boltz
distributions. [ModelMT #6](https://git.uibcdf.org/MolI/modelmt/issues/6)
tracks discovery, exact choice and the limited local checks.
[ModelMT #7](https://git.uibcdf.org/MolI/modelmt/issues/7) adds an
[asset registry](assets.md) and local byte verification with inert files.
[ModelMT #8](https://git.uibcdf.org/MolI/modelmt/issues/8) adds an
[offline request check](requests.md) for declared references and count
limits. It separates selection identity from local observations.
The [priorities and their sources](engine_inventory.md#where-the-priorities-come-from)
still require separate review of original exports, compatible inputs,
producer assets and any proposed executor.

Use the [scope exercise](scope_review.md#the-next-review-exercise) to
compare a saved prediction for a supplied identity, a proposal of a new
identity and a property result. The [architecture cases](architecture_cases.md)
give expected counts and failure conditions for this review. Record
which checks can use existing tools, which require model-specific
knowledge and which belong to a domain specialist. For each proposed
shared operation, name the users, the validation owner and the cost
of maintaining the integration.
Bring the wider scope to the suite review separately from the decision
on the first structural delivery.

The [four-case comparison](evidence/model_cases.md) recovered input
occurrences, batch positions, native values and the specialist's subset
from eight saved ViableMT profiles. Preserve this example as a check
against conflating results with the same native identifier. The Boltz-2
archive and representation cases still need original provider outputs.
Before choosing common types, test the [proposed references](public_api_design.md#save-a-result-and-recover-one-output)
with an independent consumer and check the separate identity-proposal case.
Keep the structural milestones below independently reviewable.

The [package foundation](development.md#package-adoption) uses the
official starter. The [suite dependency review](development.md#package-adoption)
registered the first manifest and removed its temporary exception.
Use the central guide synchronizer for adopted relationships. Verify
the import, test tools, dependency metadata and packaged artifacts in
the supported profile before claiming a runnable package.

## 1. Deliver one verified offline path with a scientific comparison

**In progress.** The [source implementation](offline.md) supports
single-candidate projection, readback and a mapped distance assessment.
The [integration cases](evidence/test_profiles.py) exercise both through
the reviewed MolSysMT checkout. The [standalone consumer](evidence/README.md#standalone-consumer)
checks an original AlphaFold DB deposit through Sabueso and recomputes
both mapped assessments in a fresh process under [ModelMT #9](https://git.uibcdf.org/MolI/modelmt/issues/9).
An original Boltz-2 export for the archive route, a check owned by another
component and a clean installation including the MolSysMT reader are
still required.

Consume an existing single-chain manifest through the public MolSysMT
reader. Preserve the manifest and digest. Build candidate records through
explicit output indices. Expose read-only inspection, one native projection
and a selected confidence query. Preserve the optional capture policy.
Supply an example that opens a moved archive without the engine.
Use the [proposed objects](native_objects.md) to test selection by ID,
repeated projections and a missing slot. Apply the [taxonomy](model_taxonomy.md)
to separate verified provider identity from unknown training or weight
details. Verify that [opening a saved result](architecture.md#two-ways-to-obtain-a-result)
does not resolve a current alias or require the original checkpoint.
Require explicit evidence for every asserted identity.

In the same milestone, assess a supplied structural model without requiring
a provider record. Contrast a local and a relational endpoint and attach
the mapped support, eligibility and limitations to each. Exercise the
[constructed controls](evidence/README.md#two-blind-spots-in-the-distance-comparison)
and make the disagreement recoverable from a fresh process. A user should
be able to trace a surprising result back to its evidence. A reader alone
would leave the central scientific question unanswered.

Exit when original, missing, failed, reordered, damaged and incompatible
cases satisfy [the validation matrix](validation.md). Include an authorized
provider-produced example independent of the synthetic archive writer.
Do not alter the existing MolSysMT return value to fit this design.

## 2. Compare providers and alternative references

Test the [provider substitution case](provider_comparison.md) first with
two offline examples and different native fields. Require a negative
result for incompatible observables and a changed effective input.
Use a deposited AlphaFold DB example and an original export with different
axis conventions. Delegate source retrieval and existing confidence handling
to Sabueso. Compare common and specialist readback, including an unavailable
field. Record the relation between a native sample and any top-level alias.

Extend the first assessment to multiple references.
Reproduce the [two-copy comparison](evidence/README.md) and control for
missing observations, ambiguity and changes of reference. Require fresh
process readback with source hashes and unchanged earlier assessments.

Repeat the [collection exercise](collective_analysis.md) on real exports
after documenting the molecular correspondence and the evidence for
shared ancestry. Recompute support from individual samples under each
declared weighting. Test that repeating a display occurrence leaves
candidate counts unchanged. A real comparison may have a different
outcome from the synthetic exercise.

## 3. Demonstrate one real cross-component handoff

With BindingMT agree on two declared occurrences, distinct atom witnesses
and the orientation of pair data. Keep all placements and admission decisions
at the consumer. Prove it can open one archived result, retrieve the desired
axes and reject a deliberately switched map. Repeat after a molecular
reorder. With Praxis verify that the stored protocol identifies the result
and exclusions without rerunning inference. Include the
[change-of-evidence exercise](moli_integration.md#change-one-assumption-at-a-time)
with at least one affected result and one unaffected sibling.

## 4. Qualify a first local engine separately

Review [Boltz](boltz.md) first. Start from the [local environment check](development.md#what-can-we-develop-on-ixtlilton).
The [community CPU checks](evidence/boltz_python.md#isolated-cpu-checks)
cover installation and imports. [Provider inspection](providers.md) checks
the selected implementation without an engine import. The current
[request checks](requests.md) leave every profile unavailable for execution.
Establish the environment, assets, rights, offline behavior, site
allocation and time limits. Use a recording substitute to compare the
effective requests through common and specialist APIs before a live run.
Test a [change of weights](architecture_cases.md#changing-the-weights)
between preflight and execution, and a partial retry under the original
resolution. Preserve all actual outputs and failed slots. Record
precision and variation under repeated conditions and read back on a
machine without the engine.

Keep generation unavailable if any prerequisite remains unresolved.
The earlier readback and assessment products remain independently useful.
A first technical run would still leave the [scientific benchmark](scientific_benchmarks.md)
pending. See the [roadmap](roadmap.md) for later extensions.
