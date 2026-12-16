# Development, data and governance

[Guide](README.md) · Current review stage

## Working on this repository

Start with [AGENTS.md](../AGENTS.md), [the shared guide](../MOLSYSSUITE_GUIDE.md)
and [the reporting protocol](reporting_protocol.md). The initial guide
snapshot is byte-identical to the [central revision](https://git.uibcdf.org/MolI/MolSysSuite/src/commit/e0685579f48ba90cfea17d23f1df297fd62957cc/MOLSYSSUITE_GUIDE.md)
with SHA-256 `999e527f1e2014ec74491e3ca4d4ff994ddc0465f93390bfd9e4b3c80efd9abb`.
Formal membership and registered synchronization remain pending.

Keep the charter and proposed interfaces consistent with owner decisions.
Distinguish an executable test from an illustrative Python sketch. Before
publishing changes, inspect the diff, verify local links and run the
applicable checks from the repository root.

```bash
git diff --check
ruff check devguide/evidence
ruff format --check devguide/evidence
python -m pytest --receptor=llm devguide/evidence
```

The dedicated [study replay](evidence/README.md) runs six reference
checks under the import and socket diagnostic. The ordinary pytest command
also runs a launcher regression and four [collection checks](collective_analysis.md).
Without `MODELMT_SAMPLE`, the original-file cases skip in ordinary pytest
and the dedicated replay declines to certify the study. There is no
package installation step yet.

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

## Package adoption after approval

Receive the central Python starter and applicable relationships. Check
ArgDigest public validation, DepDigest optional imports, SMonitor diagnostics,
PyUnitWizard quantities, Recorda capture, Ackredit attribution and developer
tools against actual use. Record justified non-applicability where appropriate.
Evaluate dependency floors and clean installed tests separately from an
editable checkout. Review license, documentation, CI, release evidence and
distribution before making any corresponding claim. No dependency or
shared-environment change is part of this project definition.
