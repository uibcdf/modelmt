# Reporting and project status

The [MolI Git operations guide](https://git.uibcdf.org/MolI/MolI-git/src/branch/main/MOLI_GIT_GUIDE.md)
identifies the internal tracker. Follow the [suite reporting protocol](https://git.uibcdf.org/MolI/MolSysSuite/src/commit/934d3b2ef2c6f9b91b2a41e992d417c671a1f390/devguide/reporting_protocol.md)
and the [external publication rule](../MOLSYSSUITE_GUIDE.md#human-approval-for-external-issues-and-pull-requests).
Agents need explicit permission from Diego Prada Gracia or Liliana Marisol
Moreno Vargas before publishing external issues or pull requests, including
remote drafts.

[ModelMT #1](https://git.uibcdf.org/MolI/modelmt/issues/1) tracks the
initial project review. [MolSysSuite #146](https://git.uibcdf.org/MolI/MolSysSuite/issues/146)
owns the shared boundary and admission decision. The charter, studies and
roadmap are planning materials. Open a separate issue for each independently
closable defect or implementation. Use full Forgejo URLs across repositories.

Report the smallest reproducible question, expected and observed outcome,
artifact identity, software revision, missing evidence, impact and an
acceptance check. For a suspected scientific error include the affected
axes, assumptions, controls and which prior conclusions might change.
Keep confidential data in authorized storage. Track upstream work with its
owner and link the consumer requirement. Record the resolution, revision,
regression guard or lasting rule and remaining limitations.

## Local reports

The [admission decision](https://git.uibcdf.org/MolI/MolSysSuite/src/commit/934d3b2ef2c6f9b91b2a41e992d417c671a1f390/devguide/rollouts/component_admissions_20261227.md#modelmt)
registers ModelMT as an active, incubating primary scientific component.
The [official starter](https://git.uibcdf.org/MolI/MolSysSuite/src/commit/934d3b2ef2c6f9b91b2a41e992d417c671a1f390/devguide/new_component_starter_kit.md)
provided the queues, template and checks using `policy-v1.6.0` and
[admission 20166aa](https://git.uibcdf.org/MolI/MolSysSuite/src/commit/20166aa343637df56fb214ebada4d941edb8f626/suite.toml).
Package support, scientific qualification and distribution remain separate
owner reviews under [ModelMT #1](https://git.uibcdf.org/MolI/modelmt/issues/1).

Start from the [report template](templates/report.md). Replace its example
URL with the full Forgejo URL of the issue in this repository. Place a report
in [pending bugs](pending_bugs/README.md) or [pending proposals](pending_proposals/README.md).
Each report needs its own issue. Keep dated studies and planning documents
in place. On closure, record the decision, date and durable guard or policy,
move the report to the [archive](archive/README.md) and synchronize the issue.
Preserve historical evidence and append dated corrections.

Run these checks from the repository root after a report changes.

```bash
python devtools/devguide_index.py
python devtools/devguide_index.py --check
python -m pytest --receptor=llm tests/test_reporting_protocol.py
```
