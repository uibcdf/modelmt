"""Check declared request metadata without reading inputs or invoking a model."""

import hashlib
import json
import math
import re
from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from types import MappingProxyType

from argdigest import arg_digest
from smonitor import signal

from .._private.arguments import digest_asset_ref, digest_limits, digest_root
from ..exceptions import EvidenceError, ProfileLookupError
from .assets import AssetRegistry, ModelAssets, _check_association
from .catalogue import (
    ProfileCapabilities,
    _mismatches,
    _selected_profile,
    get_capabilities,
)
from .profiles import ModelProfile


def _reference(value):
    return (
        type(value) is str
        and bool(value)
        and value.isprintable()
        and value == value.strip()
    )


def _references(items):
    if not isinstance(items, (list, tuple)) or not all(
        _reference(item) for item in items
    ):
        raise EvidenceError(rule="request")
    return tuple(items)


def _mapping(values, rule):
    if not isinstance(values, Mapping) or not all(_reference(name) for name in values):
        raise EvidenceError(rule=rule)
    return dict(values)


def _identity(kind, **fields):
    data = json.dumps(fields, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return f"modelmt.{kind}@1:sha256:{hashlib.sha256(data.encode('ascii')).hexdigest()}"


@dataclass(frozen=True, slots=True, kw_only=True)
class ModelRequest:
    """A declaration of intent. Each position in inputs is a separate occurrence."""

    task: str
    representation: str
    inputs: tuple[str, ...] = field(repr=False)
    outputs: tuple[str, ...]
    route: str = "local_python"
    evidence: Mapping[str, str] = field(default_factory=dict, repr=False)
    options: Mapping[str, bool | int | float | str] = field(
        default_factory=dict, repr=False
    )
    request_id: str = field(init=False)

    def __post_init__(self):
        if not all(
            _reference(name) for name in (self.task, self.representation, self.route)
        ):
            raise EvidenceError(rule="request")
        inputs = _references(self.inputs)
        outputs = _references(self.outputs)
        if len(outputs) != len(set(outputs)):
            raise EvidenceError(rule="request_outputs")
        evidence = _mapping(self.evidence, "request_evidence")
        for name, value in evidence.items():
            if type(value) is not str or not re.fullmatch("[a-fA-F0-9]{64}", value):
                raise EvidenceError(rule="request_evidence")
            evidence[name] = value.lower()
        options = _mapping(self.options, "request_options")
        for value in options.values():
            if type(value) not in (bool, int, float, str) or (
                type(value) is float and not math.isfinite(value)
            ):
                raise EvidenceError(rule="request_options")
        request_id = _identity(
            "request",
            task=self.task,
            representation=self.representation,
            inputs=inputs,
            outputs=outputs,
            route=self.route,
            evidence=evidence,
            options=options,
        )
        object.__setattr__(self, "inputs", inputs)
        object.__setattr__(self, "outputs", outputs)
        object.__setattr__(self, "evidence", MappingProxyType(evidence))
        object.__setattr__(self, "options", MappingProxyType(options))
        object.__setattr__(self, "request_id", request_id)


@dataclass(frozen=True, slots=True, kw_only=True)
class AssetSelection:
    """An explicit choice for a check. A registry alone never selects a revision."""

    registry: AssetRegistry
    asset_ref: str | None = None
    root: Path | None = field(default=None, repr=False)

    def __post_init__(self):
        if not isinstance(self.registry, AssetRegistry):
            raise EvidenceError(rule="request_assets")
        digest_asset_ref(self.asset_ref)
        root = digest_root(self.root)
        if root is not None:
            object.__setattr__(self, "root", root.absolute())


@dataclass(frozen=True, slots=True, kw_only=True)
class RequestResolution:
    """The exact selection so far. Local paths, clock times and checks stay separate."""

    request_id: str
    requested_profile: str = field(repr=False)
    profile: ModelProfile | None
    provider_version: str | None
    manifest_sha256: str | None
    asset_ref: str | None = field(repr=False)
    assets: ModelAssets | None
    limits: Mapping[str, int]

    resolution_id: str = field(init=False)

    def __post_init__(self):
        limits = digest_limits(self.limits)
        object.__setattr__(self, "limits", limits)
        resolution_id = _identity(
            "resolution",
            request_id=self.request_id,
            requested_profile=self.requested_profile,
            profile=self.profile.ref if self.profile else None,
            provider_version=self.provider_version,
            manifest_sha256=self.manifest_sha256,
            asset_ref=self.asset_ref,
            resolved_assets=self.assets.ref if self.assets else None,
            limits=dict(limits),
        )
        object.__setattr__(self, "resolution_id", resolution_id)


@dataclass(frozen=True, slots=True, kw_only=True)
class CheckedRequest:
    """A fresh observation of a request. No profile has an execution adapter."""

    request: ModelRequest
    resolution: RequestResolution
    capabilities: ProfileCapabilities | None = field(repr=False)
    reasons: tuple[str, ...]
    unsupported_outputs: tuple[str, ...]
    unsupported_limits: tuple[str, ...]
    profile_choices: tuple[str, ...]
    asset_choices: tuple[str, ...]
    checked_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    ready: bool = field(default=False, init=False)


def _check_declaration(request, limits):
    reasons = []
    counts = {"max_inputs": len(request.inputs), "max_outputs": len(request.outputs)}
    if not request.inputs:
        reasons.append("empty_inputs")
    if not request.outputs:
        reasons.append("empty_outputs")
    if request.options:
        # No profile declares any supported execution options yet.
        reasons.append("unsupported_options")
    unsupported = tuple(sorted(set(limits) - counts.keys()))
    if unsupported:
        reasons.append("unsupported_limits")
    for name, count in counts.items():
        if name in limits and count > limits[name]:
            reasons.append(name + "_exceeded")
    return reasons, unsupported


def _resolve_assets(profile, selection):
    choices = tuple(
        item.ref for item in selection.registry.list_assets(profile_ref=profile.ref)
    )
    if selection.asset_ref is None:
        return None, choices, "asset_choice_required" if choices else "missing_assets"
    try:
        item = selection.registry.get_assets(selection.asset_ref)
        _check_association(profile, item)
    except EvidenceError as error:
        return None, choices, error.rule
    return item, (), "asset_root_required" if selection.root is None else None


@signal(tags=["modelmt", "request"])
@arg_digest()
def check_request(
    request, *, profile, assets=None, limits=None, skip_digestion=False
) -> CheckedRequest:
    """Resolve an explicit request against the reviewed catalogue without execution.

    Use ModelRequest with ordered input references, an exact profile or ref,
    an optional AssetSelection and optional max_inputs and max_outputs counts.
    Incompatible declarations return structured reasons before local probes.
    A compatible declaration can still have missing or unknown prerequisites.
    """
    if limits is None or skip_digestion:
        limits = digest_limits(limits)
    reasons, unsupported_limits = _check_declaration(request, limits)
    profile_choices = asset_choices = unsupported_outputs = ()
    selected = resolved_assets = capabilities = None
    try:
        selected = _selected_profile(profile)
    except ProfileLookupError as error:
        reasons.append(error.rule)
        profile_choices = error.alternatives
    else:
        mismatches = _mismatches(
            selected, request.task, request.representation, request.route, None
        )
        reasons.extend(name + "_mismatch" for name in mismatches)
        unsupported_outputs = tuple(
            name for name in request.outputs if name not in selected.outputs
        )
        if unsupported_outputs:
            reasons.append("unsupported_outputs")
        if selected.route == "saved_result":
            reasons.append("saved_result_only")

    # A rejected request must not touch local files or inspect a provider.
    if not reasons and assets is not None:
        resolved_assets, asset_choices, problem = _resolve_assets(selected, assets)
        if problem:
            reasons.append(problem)
    if not reasons:
        if assets is None:
            capabilities = get_capabilities(selected)
            if selected.asset_roles:
                reasons.append("missing_assets")
        else:
            capabilities = get_capabilities(
                selected,
                registry=assets.registry,
                asset_ref=assets.asset_ref,
                root=assets.root,
            )
        reasons.extend(capabilities.reasons)
        if selected.model_revision is None:
            reasons.append("model_revision_unknown")
        reasons.extend(
            ("inputs_unverified", "authorization_unchecked", "resources_unchecked")
        )
        if request.evidence:
            reasons.append("evidence_unverified")

    provider = capabilities.provider if capabilities is not None else None
    resolution = RequestResolution(
        request_id=request.request_id,
        requested_profile=profile.ref if isinstance(profile, ModelProfile) else profile,
        profile=selected,
        provider_version=provider.version if provider is not None else None,
        manifest_sha256=assets.registry.manifest_sha256 if assets is not None else None,
        asset_ref=assets.asset_ref if assets is not None else None,
        assets=resolved_assets,
        limits=limits,
    )
    return CheckedRequest(
        request=request,
        resolution=resolution,
        capabilities=capabilities,
        reasons=tuple(reasons),
        unsupported_outputs=unsupported_outputs,
        unsupported_limits=unsupported_limits,
        profile_choices=profile_choices,
        asset_choices=asset_choices,
    )
