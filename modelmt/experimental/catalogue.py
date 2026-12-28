"""Browse reviewed model profiles separately from observing this interpreter."""

import platform
import sys
from dataclasses import dataclass, field
from datetime import datetime, timezone
from importlib.util import find_spec

from argdigest import arg_digest
from depdigest import is_installed
from smonitor import signal

from ..exceptions import EvidenceError, ProfileLookupError
from .assets import AssetCheck, AssetRegistry, _verify_selected
from .profiles import PROFILES, ModelProfile
from .providers import ProviderInspection, _safe_to_probe, inspect_provider


@dataclass(frozen=True, slots=True, kw_only=True)
class ProfileCapabilities:
    """An observation of one route. None means no local conclusion was drawn."""

    profile: ModelProfile
    reasons: tuple[str, ...]
    reader_discoverable: bool | None = None
    provider: ProviderInspection | None = None
    readable: bool | None = None
    executable: bool = False
    assets_available: bool | None = None
    authorized: bool | None = None
    scientifically_evaluated: bool | None = None
    python_version: str = field(default_factory=platform.python_version)
    python_executable: str = field(default_factory=lambda: sys.executable)
    prefix: str = field(default_factory=lambda: sys.prefix)
    checked_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    asset_check: AssetCheck | None = None


def _mismatches(profile, task, representation, route, output):
    """Use the same contract for a search and a pinned consumer request."""
    checks = (
        ("task", task is None or task == profile.task),
        (
            "representation",
            representation is None or representation == profile.representation,
        ),
        ("route", route is None or route == profile.route),
        ("output", output is None or output in profile.outputs),
    )
    return tuple(name for name, matches in checks if not matches)


@signal(tags=["modelmt", "catalogue"])
@arg_digest()
def list_profiles(
    *,
    task=None,
    representation=None,
    route=None,
    output=None,
    model=None,
    family=None,
    variant=None,
    distribution=None,
    skip_digestion=False,
) -> tuple[ModelProfile, ...]:
    """Match all supplied filters without probing the environment.

    Model, family and variant labels ignore case. Distribution names follow Python
    package normalization. Task, representation, route and output are exact
    identifiers. An empty tuple means that no reviewed profile matched.
    """
    return tuple(
        item
        for item in PROFILES
        if not _mismatches(item, task, representation, route, output)
        and (model is None or model.casefold() == item.model.casefold())
        and (family is None or family.casefold() == item.family.casefold())
        and (
            variant is None
            or (item.variant and variant.casefold() == item.variant.casefold())
        )
        and (distribution is None or distribution == item.distribution)
    )


def _resolve(ref):
    if not isinstance(ref, str) or not ref:
        raise EvidenceError(rule="profile_ref")
    exact = [item for item in PROFILES if item.ref == ref]
    if len(exact) == 1:
        return exact[0]

    # Offer choices without silently upgrading a reference or selecting an
    # implementation from a model label, even when there is only one match.
    stem = ref.partition("@")[0]
    alternatives = tuple(
        item.ref
        for item in PROFILES
        if stem in (item.profile_id, item.ref.partition("@")[0])
        or ref.casefold() in (item.model.casefold(), item.family.casefold())
    )
    if not alternatives:
        raise ProfileLookupError()
    if "@" in ref and "/" in stem and not exact:
        raise ProfileLookupError(rule="unknown_revision", alternatives=alternatives)
    rule = "ambiguous_profile" if len(alternatives) > 1 else "inexact_profile"
    raise ProfileLookupError(rule=rule, alternatives=alternatives)


@signal(tags=["modelmt", "catalogue"])
@arg_digest()
def get_profile(
    ref,
    *,
    task=None,
    representation=None,
    route=None,
    output=None,
    skip_digestion=False,
) -> ModelProfile:
    """Resolve one exact owner/id@revision and check any required fields."""
    selected = _resolve(ref)
    mismatches = _mismatches(selected, task, representation, route, output)
    if mismatches:
        raise ProfileLookupError(rule="profile_mismatch", mismatches=mismatches)
    return selected


def _check_selection(registry, asset_ref, root, profile=None):
    if not isinstance(registry, AssetRegistry) or asset_ref is None or root is None:
        raise EvidenceError(rule="asset_selection")
    assets = registry.get_assets(asset_ref)
    if profile is None:
        profile = _resolve(assets.profile_ref)
    return _verify_selected(profile, registry, assets, root)


@signal(tags=["modelmt", "assets"])
@arg_digest()
def verify_assets(registry, asset_ref, *, root, skip_digestion=False) -> AssetCheck:
    """Check one exact set of local files without importing or inspecting a provider.

    Supply a pinned AssetRegistry, an owner/name@revision and an authorized
    directory. Inspect each file's status before relying on this observation.
    """
    return _check_selection(registry, asset_ref, root)


def _selected_profile(profile):
    """Require the current catalogue's exact record before any local probe."""
    if isinstance(profile, ModelProfile):
        selected = _resolve(profile.ref)
        if selected != profile:
            raise ProfileLookupError(
                rule="changed_profile", alternatives=(selected.ref,)
            )
        return selected
    return _resolve(profile)


@signal(tags=["modelmt", "catalogue"])
@arg_digest()
def get_capabilities(
    profile, *, registry=None, asset_ref=None, root=None, skip_digestion=False
) -> ProfileCapabilities:
    """Observe only the selected route, without loading an engine.

    Accept a catalogue profile or its exact reference. A discoverable reader
    still needs the required API and a verified input. ModelMT exposes no
    live prediction adapter for any of these profiles. Supply registry,
    asset_ref and root together to check selected local files on this call.
    """
    selected = _selected_profile(profile)
    check = None
    if any(value is not None for value in (registry, asset_ref, root)):
        check = _check_selection(registry, asset_ref, root, selected)

    if selected.route == "local_python":
        provider = inspect_provider(selected.distribution)
        reasons = ["no_execution_adapter"]
        if provider.status != "identified":
            reasons.append("provider_" + provider.status)
        if (
            provider.version is not None
            and provider.version != selected.reviewed_version
        ):
            reasons.append("unreviewed_version")
        if check is not None and not check.available:
            reasons.append("assets_unverified")
        return ProfileCapabilities(
            profile=selected,
            provider=provider,
            reasons=tuple(reasons),
            asset_check=check,
            assets_available=None if check is None else check.available,
        )

    if selected.reader_dependency:
        module = selected.reader_dependency
        if not _safe_to_probe(module):
            return ProfileCapabilities(profile=selected, reasons=("reader_unverified",))
        # DepDigest may have cached an earlier environment. Do not clear
        # the application's cache or report stale absence as a failed read.
        try:
            found = is_installed(module)
            current = find_spec(module) is not None
        except (OSError, ImportError, ValueError):
            return ProfileCapabilities(
                profile=selected, reasons=("reader_probe_failed",)
            )
        if found != current:
            return ProfileCapabilities(
                profile=selected, reasons=("reader_discovery_changed",)
            )
        return ProfileCapabilities(
            profile=selected,
            reader_discoverable=found,
            readable=None if found else False,
            reasons=("reader_and_files_unchecked",) if found else ("missing_reader",),
        )

    # A study using another component's reader is a reference to that
    # operation. It does not register an integration or probe its imports.
    return ProfileCapabilities(profile=selected, reasons=("external_reader",))
