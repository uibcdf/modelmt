# ModelMT developer guide

**Status on 29 December 2026.** Model Multi-Toolkit is an active,
incubating member of MolSysSuite. Try the [offline operations](offline.md)
for the available readers and comparisons. For the wider proposal see the
[charter](charter.md), [scope review](scope_review.md) and
[division of responsibilities](boundaries.md). The [repository overview](../README.md)
links the local and central reviews.

The [inventory](engine_inventory.md) explains the choice of Boltz-2
and AlphaFold for the first review. The [experimental catalogue](model_catalogue.md)
lets callers find a model profile and inspect the evidence for its route. The
[architecture](architecture.md) follows that choice through to a result
that other components can inspect. Its [worked cases](architecture_cases.md)
use invented data with [selected checks](evidence/test_lifecycle.py). The
[Python proposal](public_api_design.md) covers direct use and calls from
other components. Structural prediction and assessment come first.
The [offline study](evidence/README.md) and [synthetic collection](collective_analysis.md)
from 15 December examine structural assessment. The [four-case comparison](evidence/model_cases.md)
uses saved AlphaFold DB and ViableMT results alongside invented structural
and representation data. No live provider has been qualified.

## Choose a route

| I want to… | Start here | Then inspect |
| --- | --- | --- |
| Run the experimental package | [Offline examples](offline.md) | [Integration checks](evidence/test_profiles.py) and [development](development.md) |
| Find out what I can do with a technology | [Assistance in Python and the terminal](assistance.md) | [One output](assistance.md#understand-one-output) and [a structured answer](assistance.md#use-the-answer-in-another-component) |
| Work with a specific technology | [Seven Python modules](technologies.md) | [Receive a saved review](technologies.md#reopen-a-review-in-another-component) and [add a technology](technologies.md#add-a-technology) |
| Understand a saved review in plain English | [Four reports in Python or the terminal](reports.md) | [File format](reports.md#what-can-i-open) and [reader tests](../tests/test_reports.py) |
| Verify a deposited result in a fresh process | [Standalone consumer](offline.md#verify-a-deposit-from-a-separate-program) | [Original files](evidence/README.md#source-and-provenance) and [receiving controls](evidence/test_consumer.py) |
| Reopen one AlphaFold DB entry in Python | [AlphaFold specialist](alphafold.md#alphafold-db-receiving-case) | [Reader requirements](optional_engine_review.md#alphafold-db-deposit) and [cross-component references](alphafold.md#keep-a-reference-in-another-component) |
| Understand the proposed BioEmu2 support | [BioEmu and BioEmu2](bioemu.md) | [Evidence needed for a reader](bioemu.md#evidence-needed-for-the-first-reader) and [collection semantics](collective_analysis.md) |
| Identify a local Boltz distribution without importing it | [Provider inspection](providers.md) | [Identity controls](../tests/test_providers.py) and [wheel comparison](evidence/boltz_python.md#distribution-inspection) |
| Evaluate Boltz on Python 3.14 | [Version and dependency review](evidence/boltz_python.md) | [Isolated CPU checks](evidence/boltz_python.md#isolated-cpu-checks) and [Boltz profiles](boltz.md) |
| Evaluate the proposal critically | [Design review](design_review.md) | [Consequences for MolI](moli_integration.md) |
| Compare Boltz-2, AlphaFold DB, a representation and ADMET-AI | [What survives reopening](evidence/model_cases.md) | [Reproduction](evidence/model_cases.md#reproduction) and [case tests](evidence/test_model_cases.py) |
| Understand why this component could exist | [Scientific charter](charter.md) | [Long-term scientific vision](scientific_vision.md) |
| Decide where a model integration belongs | [Evidence from neighbouring components](scope_review.md) | [Responsibilities and handoffs](boundaries.md) |
| Understand the concepts and execution paths | [Architecture](architecture.md) | [Worked cases](architecture_cases.md) and [scientific identities](conceptual_data_model.md) |
| Find a model by task, representation or route | [Experimental catalogue](model_catalogue.md) | [Priority models](engine_inventory.md) and [cases beyond structures](engine_inventory.md#cases-for-the-wider-proposal) |
| Check local files for a specific profile and asset revision | [Asset registry](assets.md) | [Synthetic manifest](evidence/assets/registry.json) and [verification controls](../tests/test_assets.py) |
| Check a request without running a model | [Repeated input example](requests.md) | [Request controls](../tests/test_requests.py) and [proposed execution](public_api_design.md#check-a-request-and-run-it-once) |
| Audit a profile change and a local file change | [Run the four checks](requests.md#audit-one-request-across-four-checks) | [Standalone example](evidence/audit_request.py) and [verification](evidence/README.md#request-audit) |
| Identify which code and weights produced a result | [Model life cycle](model_lifecycle.md) | [Engine checks](engine_integration.md) and [provenance](provenance.md) |
| Understand a batch, retry or revised result | [Worked histories](architecture_cases.md#reopening-a-partial-result) | [Output references](records.md#referring-to-an-exact-result) and [reuse](model_lifecycle.md#what-can-be-reused) |
| Define a modelling problem | [Comparative, conditional, joint and integrative tasks](modelling_tasks.md) | [Questions and operations](operations.md) |
| Know what can be concluded about part of a model | [Regions, relations and observations](structural_evidence.md) | [Two blind spots in distance scores](evidence/README.md#two-blind-spots-in-the-distance-comparison) |
| Compare many results | [Diversity, grouping and consensus](collective_analysis.md) | [Executable arithmetic checks](evidence/test_collection.py) |
| Substitute a provider | [Interchange and collection controls](provider_comparison.md) | [What a consumer can verify](validation.md#what-a-consumer-should-be-able-to-discover) |
| Inspect a saved prediction | [Structural predictions](conceptual_data_model.md#structural-predictions) | [Records](records.md) and [portable archives](archives.md) |
| Work with a molecular system | [Molecular interchange](molecular_interchange.md) | [Confidence and scope](confidence.md) |
| Compare a model with observations | [Assessment](assessment.md) | [Reproduce the 1TCD study](evidence/README.md) |
| Use ModelMT from Python or another component | [Proposed Python interface](public_api_design.md) | [Native objects and worked trace](native_objects.md) and [provenance](provenance.md) |
| Decide what belongs in a family module | [Common and specialist APIs](public_api_design.md#which-api-should-a-caller-use) | [Audit questions](public_api_design.md#what-can-an-audit-establish) and [first Boltz example](public_api_design.md#technology-modules-and-diagnostics) |
| Decide what fits on the current hardware | [Local development check](development.md#what-can-we-develop-on-ixtlilton) | [Engine requirements](engine_integration.md) |
| Identify a method or model revision | [Model taxonomy](model_taxonomy.md) | [Capability evidence](validation.md) |
| Find a technology named by Tamarind Bio | [Two-article inventory](tamarind_inventory.md) | [Responsibilities across MolI](boundaries.md) |
| Explore AI methods and tools for peptide binder studies | [35 entries by type of result](peptide_binder_inventory.md) | [What ModelMT can verify today](peptide_binder_inventory.md#what-modelmt-can-verify-today) |
| Check which proposal a score belongs to | [PepMLM evidence review](pepmlm.md) | [Run the invented example](pepmlm.md#reproduce-the-example) and [compare the three review questions](peptide_binder_inventory.md#first-three-software-reviews) |
| Check a method requested by PeptideMT | [15 method records](peptidemt_inventory.md) | [Catalogue decisions](engine_inventory.md#methods-requested-by-peptidemt) and [Peptriever example](peptidemt_inventory.md#peptriever) |
| Evaluate a technology | [Provider inventory](engine_inventory.md) | [Integration policy](engine_integration.md), [Boltz](boltz.md) and [AlphaFold](alphafold.md) |
| Collaborate across MolI | [Boundaries](boundaries.md) | [Reference cases](reference_cases.md) |
| Check a claim | [Validation matrix](validation.md) | [Scientific benchmarks](scientific_benchmarks.md) |
| Plan the next change | [Priorities, status and dependencies](implementation_plan.md#order-of-work) | [Original Boltz export](implementation_plan.md#check-an-original-boltz-export) and [longer-term roadmap](roadmap.md) |
| Contribute | [Development](development.md) | [Instructions](AGENTS.md) and [reporting](reporting_protocol.md) |

## Four distinctions to carry through a review

1. **An AI model and its output.** One implementation can expose several
   tasks. A structure, a learned representation and a property score each
   need their own interpretation and validation.
2. **A prediction and a molecular system.** A prediction can contain
   several candidates and failed slots. A native molecular view exposes
   one or several compatible structures, with an explicit correspondence.
3. **Provider confidence and measured agreement.** The first records a
   claim by the source. The second depends on an endpoint, a reference
   and the sites that were actually compared. The reference can change
   while the candidate stays fixed.
4. **Generation and use.** Specialist modules would generate or reopen
   the result. Another component can use it to study an interface, a
   functional hypothesis or an ensemble. Each consumer owns its decision.

**Proposed** denotes a design under review. **Observed** identifies an
executed control with stated inputs and limits. **Qualified** requires
evidence for a defined operation, version and scope. No ModelMT provider
or accuracy claim currently carries that designation.
