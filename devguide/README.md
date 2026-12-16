# ModelMT developer guide

**Status on 15 December 2026.** Private project definition, proposed
interfaces, one offline assessment study and a synthetic collection example.
ModelMT has no installable library or live provider. Start with
[the charter](charter.md) and the [scientific responsibilities](boundaries.md). The
[repo overview](../README.md) links the local and central reviews.

## Choose a route

| I want to… | Start here | Then inspect |
| --- | --- | --- |
| Evaluate the proposal critically | [Design review](design_review.md) | [Consequences for MolI](moli_integration.md) |
| Understand why this component could exist | [Scientific charter](charter.md) | [Long-term scientific vision](scientific_vision.md) |
| Define a modelling problem | [Comparative, conditional, joint and integrative tasks](modelling_tasks.md) | [Questions and operations](operations.md) |
| Know what can be concluded about part of a model | [Regions, relations and observations](structural_evidence.md) | [Two blind spots in distance scores](evidence/README.md#two-blind-spots-in-the-distance-comparison) |
| Compare many results | [Diversity, grouping and consensus](collective_analysis.md) | [Executable arithmetic checks](evidence/test_collection.py) |
| Substitute a provider | [Interchange and collection controls](provider_comparison.md) | [What a consumer can verify](validation.md#what-a-consumer-should-be-able-to-discover) |
| Inspect a saved prediction | [Conceptual model](conceptual_data_model.md) | [Records](records.md) and [portable archives](archives.md) |
| Work with a molecular system | [Molecular interchange](molecular_interchange.md) | [Confidence and scope](confidence.md) |
| Compare a model with observations | [Assessment](assessment.md) | [Reproduce the 1TCD study](evidence/README.md) |
| Understand the proposed Python interface | [Native objects and worked trace](native_objects.md) | [API design](public_api_design.md), [architecture](architecture.md) and [provenance](provenance.md) |
| Identify a method or model revision | [Model taxonomy](model_taxonomy.md) | [Capability evidence](validation.md) |
| Find a technology named by Tamarind Bio | [Two-article inventory](tamarind_inventory.md) | [Responsibilities across MolI](boundaries.md) |
| Evaluate a technology | [Provider inventory](engine_inventory.md) | [Integration policy](engine_integration.md), [Boltz](boltz.md) and [AlphaFold](alphafold.md) |
| Collaborate across MolI | [Boundaries](boundaries.md) | [Reference cases](reference_cases.md) |
| Check a claim | [Validation matrix](validation.md) | [Scientific benchmarks](scientific_benchmarks.md) |
| Plan implementation | [First milestones](implementation_plan.md) | [Longer-term roadmap](roadmap.md) |
| Contribute | [Development](development.md) | [Instructions](AGENTS.md) and [reporting](reporting_protocol.md) |

## Three distinctions to carry through a review

1. **A prediction and a molecular system.** A prediction can contain
   several candidates and failed slots. A native molecular view exposes
   one or several compatible structures, with an explicit correspondence.
2. **Provider confidence and measured agreement.** The first records a
   claim by the source. The second depends on an endpoint, a reference
   and the sites that were actually compared. The reference can change
   while the candidate stays fixed.
3. **Generation and use.** Specialist modules would generate or reopen
   the result. Another component can use it to study an interface, a
   functional hypothesis or an ensemble. Each consumer owns its decision.

**Proposed** denotes a design under review. **Observed** identifies an
executed control with stated inputs and limits. **Qualified** requires
evidence for a defined operation, version and scope. No ModelMT provider
or accuracy claim currently carries that designation.
