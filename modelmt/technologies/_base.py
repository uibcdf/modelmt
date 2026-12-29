"""Immutable declarations and the common operations bound to each module."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ..experimental import ReviewReport, TechnologyHelp


@dataclass(frozen=True, slots=True, kw_only=True)
class ModelProfile:
    """One model label, task, representation and access route.

    A reader names the operation that handled saved data. Distribution and
    reviewed_version describe producer software only where it is known.
    Outputs describe the scope of the profile, including optional fields.
    """

    profile_id: str
    revision: int
    model: str
    family: str
    task: str
    representation: str
    route: str
    outputs: tuple[str, ...]
    asset_roles: tuple[str, ...]
    evidence: str
    source: str
    limitations: tuple[str, ...]
    variant: str | None = None
    model_revision: str | None = None
    distribution: str | None = None
    reviewed_version: str | None = None
    reader: str | None = None
    reader_dependency: str | None = None
    format: str | None = None
    owner: str = "modelmt"
    reviewed_on: str = "2026-12-27"

    @property
    def ref(self) -> str:
        """Return the exact catalogue reference to retain across processes."""
        return f"{self.owner}/{self.profile_id}@{self.revision}"


@dataclass(frozen=True, slots=True)
class ReportGuide:
    """Scope of a review. A technology label describes the subject of the report."""

    technology: str
    kind: str
    outputs: tuple[str, ...]
    interpretation: str
    example_sha256: str
    format: str = field(default="modelmt.review@1", init=False)
    native_reader: bool = field(default=False, init=False)
    executable: bool = field(default=False, init=False)


GUIDE = (
    "https://git.uibcdf.org/MolI/modelmt/src/commit/"
    "e79e1dec40e6a4b18a96c62d8fd391defb55014b/devguide/"
)
EVIDENCE = GUIDE + "evidence/"


@dataclass(frozen=True, slots=True, kw_only=True)
class Technology:
    """One catalogue name with a review guide, exact profiles, or both.

    The descriptors are available before the experimental operations load.
    Only a call needs the common readers or inspection machinery.
    """

    guide: ReportGuide | None = None
    profiles: tuple[ModelProfile, ...] = ()
    provider: tuple[str, tuple[str, ...]] | None = None
    saved_operation: str | None = None

    @property
    def name(self) -> str:
        if self.guide:
            return self.guide.technology
        if self.profiles:
            return self.profiles[0].model
        raise ValueError("A technology needs a guide or a profile.")

    def info(self, *, inspect_profile=None) -> TechnologyHelp:
        """Describe this technology. Only an exact profile requests inspection."""
        from ..experimental import assist

        return assist(self.name, inspect_profile=inspect_profile)

    def capabilities(self, *, inspect_profile=None) -> dict:
        """Return the detached modelmt.assistance@1 summary for this technology."""
        return self.info(inspect_profile=inspect_profile).to_dict()

    def example(self) -> ReviewReport:
        """Open the packaged, invented review for this technology."""
        return self.info().example()

    def open_report(self, manifest, *, manifest_sha256) -> ReviewReport:
        """Verify the review against its independent digest and this technology."""
        return self.info().open_report(manifest, manifest_sha256=manifest_sha256)

    def explain(self, report: ReviewReport, *, result_id=None, output_id=None) -> str:
        """Explain a matching review or one output identified by both retained IDs."""
        from ..experimental.reports import _check_report_guide

        _check_report_guide(report, self.guide)
        if result_id is None and output_id is None:
            return report.explain()
        return report.explain_output(result_id=result_id, output_id=output_id)
