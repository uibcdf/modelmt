"""Explain the operations available for a technology without choosing an engine."""

from dataclasses import dataclass

from argdigest import arg_digest
from smonitor import signal

from ..exceptions import EvidenceError
from .catalogue import ProfileCapabilities, get_capabilities, get_profile, list_profiles
from .profiles import ModelProfile
from .report_guides import ReportGuide, list_report_guides
from .reports import ReviewReport, example_report, open_report

_PROVIDER_STATUS = {
    "identified": "The checked files match one installation. Runtime dependencies remain unchecked.",
    "incompatible_python": "The installed distribution excludes this Python version.",
    "absent": "The interpreter found neither the package nor its distribution.",
    "different_distribution": "A different distribution supplies the import name. ModelMT kept your selection.",
    "ambiguous": "Several installations claim the same import. Ownership is unclear.",
    "shadowed": "The import points to a different location from the expected installation.",
    "incomplete": "The selected installation lacks a required file or import.",
    "unverified": "Local evidence cannot identify the owner of the package.",
    "modified": "A file differs from its installation record. Check the original inventory.",
    "invalid_metadata": "The installation metadata could not be interpreted.",
    "unreadable": "The local check failed. Package availability is unknown.",
    "discovery_changed": "Cached and current package discovery differ. Check in a fresh interpreter.",
}
_READER_STATUS = {
    "reader_and_files_unchecked": "The reader package is discoverable. Its API and your files remain unchecked.",
    "missing_reader": "The required reader package was not found in this interpreter.",
    "reader_unverified": "The reader could not be checked safely. Availability is unknown.",
    "reader_probe_failed": "The reader check failed. Availability is unknown.",
    "reader_discovery_changed": "Reader discovery changed. Check in a fresh interpreter.",
    "external_reader": "Another component owns this reader. ModelMT did not inspect the local installation.",
}


def _observation(check):
    """Use an allowlist so machine summaries omit paths and unrelated distributions."""
    if check is None:
        return None
    provider = check.provider
    return {
        "profile": check.profile.ref,
        "checked_at": check.checked_at.isoformat(),
        "python_version": check.python_version,
        "provider_status": provider.status if provider else None,
        "version": provider.version if provider else None,
        "requires_python": provider.requires_python if provider else None,
        "reader_discoverable": check.reader_discoverable,
        "readable": check.readable,
        "reasons": list(check.reasons),
    }


def _describe_check(check):
    provider = check.provider
    if provider is None:
        return [_READER_STATUS.get(reason, reason) for reason in check.reasons]
    lines = [_PROVIDER_STATUS.get(provider.status, provider.status)]
    if provider.version is not None:
        lines.append(f"Installed version {provider.version}.")
        if "unreviewed_version" in check.reasons:
            lines.append("This version differs from the one reviewed in the catalogue.")
        if provider.requires_python:
            lines.append(
                f"The distribution declares Python {provider.requires_python}."
            )
        else:
            lines.append("The distribution declares no Python range.")
    return lines


def _describe_profile(profile):
    if profile.route == "local_python":
        purpose = f"Inspect {profile.distribution} metadata. Reviewed version {profile.reviewed_version}."
    elif profile.reader_dependency:
        purpose = f"Read {profile.format} with {profile.reader}. Requires {profile.reader_dependency}."
    else:
        purpose = f"External reader for {profile.format} supplied by {profile.reader}."
    return [profile.ref, f"  {purpose}", *("  " + line for line in profile.limitations)]


@dataclass(frozen=True, slots=True, kw_only=True)
class TechnologyHelp:
    """Available operations and, only on request, evidence for one exact profile."""

    technology: str
    guide: ReportGuide | None
    profiles: tuple[ModelProfile, ...]
    inspection: ProfileCapabilities | None = None

    @property
    def operations(self) -> tuple[str, ...]:
        """Public functions applicable to this name, independent of installed software."""
        names = []
        if self.guide:
            names.extend(("example_report", "open_report"))
        if self.profiles:
            names.extend(("get_profile", "get_capabilities"))
        if any(
            p.reader == "modelmt.experimental.open_prediction" for p in self.profiles
        ):
            names.append("open_prediction")
        if any(p.route == "local_python" for p in self.profiles):
            names.extend(("inspect_provider", "check_request", "verify_assets"))
        return tuple(names)

    @property
    def executable(self) -> bool:
        """This experimental API has no model execution adapter."""
        return False

    def _require_guide(self):
        if self.guide is None:
            raise EvidenceError(rule="technology_report")
        return self.guide

    @signal(tags=["modelmt", "assistance"])
    def example(self) -> ReviewReport:
        """Read the installed example for this technology."""
        return example_report(self._require_guide().technology)

    @signal(tags=["modelmt", "assistance"])
    def open_report(self, manifest, *, manifest_sha256) -> ReviewReport:
        """Verify both the saved report and the caller's choice of technology."""
        guide = self._require_guide()
        report = open_report(manifest, manifest_sha256=manifest_sha256)
        if report.guide != guide:
            raise EvidenceError(rule="report_mismatch")
        return report

    def to_dict(self) -> dict:
        """Return a detached JSON-ready summary without local file paths."""
        guide = self.guide
        return {
            "schema": "modelmt.assistance@1",
            "technology": self.technology,
            "operations": list(self.operations),
            "executable": self.executable,
            "execution_reason": "no_execution_adapter",
            "hardware_checked": False,
            "review": {
                "kind": guide.kind,
                "format": guide.format,
                "required_inputs": ["manifest", "manifest_sha256"],
                "outputs": list(guide.outputs),
                "native_reader": guide.native_reader,
                "interpretation": guide.interpretation,
            }
            if guide
            else None,
            "profiles": [
                {
                    "ref": p.ref,
                    "route": p.route,
                    "task": p.task,
                    "representation": p.representation,
                    "asset_roles": list(p.asset_roles),
                    "format": p.format,
                    "reader": p.reader,
                    "reader_dependency": p.reader_dependency,
                    "distribution": p.distribution,
                    "reviewed_version": p.reviewed_version,
                    "outputs": list(p.outputs),
                    "limitations": list(p.limitations),
                    "evidence": p.evidence,
                    "source": p.source,
                }
                for p in self.profiles
            ],
            "inspection": _observation(self.inspection),
        }

    def explain(self) -> str:
        """Describe supported work, its prerequisites and the limits of the evidence."""
        lines = [self.technology]
        if self.guide:
            kinds = ", ".join(self.guide.outputs)
            lines.extend(
                (
                    f"Report guide for this {self.guide.kind}. Recorded fields may include {kinds}.",
                    "",
                    f"Open a saved review ({self.guide.format}) with its independent SHA-256.",
                    self.guide.interpretation,
                    "The guide covers ModelMT reports only. Native exports are unsupported.",
                    f"Try  python -m modelmt.experimental --example {self.technology}",
                )
            )
        shown = (self.inspection.profile,) if self.inspection else self.profiles
        for profile in shown:
            lines.extend(["", *_describe_profile(profile)])
        if self.inspection:
            checked = self.inspection
            lines.extend(
                (
                    "",
                    f"Python {checked.python_version}  |  {checked.checked_at.isoformat(timespec='seconds')}",
                    *_describe_check(checked),
                )
            )
        elif any(
            p.reader_dependency or p.route == "local_python" for p in self.profiles
        ):
            lines.extend(
                (
                    "",
                    "No local check requested. Use --inspect with an exact profile reference.",
                )
            )
        elif not self.profiles:
            lines.extend(
                (
                    "",
                    "No software profile is available for inspection. Local compatibility is unknown.",
                )
            )
        lines.append(
            "ModelMT cannot run this technology. No execution adapter is available."
        )
        lines.append("Hardware requirements and available memory were not checked.")
        return "\n".join(lines)


@signal(tags=["modelmt", "assistance"])
def list_technologies() -> tuple[str, ...]:
    """List canonical names with report guidance or catalogue evidence, without probing."""
    names = [g.technology for g in list_report_guides()]
    names.extend(p.model for p in list_profiles())
    return tuple(dict.fromkeys(names))


@signal(tags=["modelmt", "assistance"])
@arg_digest()
def assist(technology, *, inspect_profile=None, skip_digestion=False) -> TechnologyHelp:
    """Find a technology by name. Only an explicit profile can trigger a local check.

    A unique family name is accepted for browsing. A profile always requires
    the complete owner, identifier and revision. No provider is imported.
    """
    key = technology.casefold()
    guide = next(
        (g for g in list_report_guides() if g.technology.casefold() == key), None
    )
    profiles = list_profiles(model=technology)
    if not guide and not profiles:
        profiles = list_profiles(family=technology)
        if len({p.model for p in profiles}) != 1:
            raise EvidenceError(rule="technology")

    check = None
    if inspect_profile is not None:
        if not profiles:
            raise EvidenceError(rule="no_inspection")
        selected = get_profile(inspect_profile)
        if selected not in profiles:
            raise EvidenceError(rule="technology_profile")
        check = get_capabilities(selected)
    return TechnologyHelp(
        technology=guide.technology if guide else profiles[0].model,
        guide=guide,
        profiles=profiles,
        inspection=check,
    )
