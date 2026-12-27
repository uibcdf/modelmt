# ModelMT developer guide instructions

Read [the root instructions](../AGENTS.md), the
[reporting protocol](reporting_protocol.md) and the
[shared instruction policy](../MOLSYSSUITE_GUIDE.md#durable-working-instructions).
Keep scientific decisions, study findings and dates in the owning guide or issue.

Use English and keep proposed interfaces separate from observed behavior.
Link evidence to its exact inputs and scope. Preserve failed and unavailable
observations. For changes to the study, replay the applicable
[offline controls](evidence/README.md) with pytest-receptor and document
any change to the method. Keep external data and temporary environments
out of the checkout as described in [development](development.md).

After a change to a queued or archived report, regenerate the indexes with
`python devtools/devguide_index.py` from the repository root. Run
`python devtools/devguide_index.py --check` before committing.
