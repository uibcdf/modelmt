"""Argument checks shared by the experimental profiles."""

import os
import re
from collections.abc import Mapping
from pathlib import Path
from types import MappingProxyType

from argdigest.core.caller import caller_matches
from packaging.utils import InvalidName, canonicalize_name

from ..exceptions import EvidenceError


def digest_manifest(manifest):
    if not isinstance(manifest, (str, os.PathLike)):
        raise EvidenceError(rule="path")
    path = os.fspath(manifest)
    if not isinstance(path, str) or not path.strip() or "\x00" in path:
        raise EvidenceError(rule="path")
    return Path(path)


def digest_manifest_sha256(manifest_sha256):
    if not isinstance(manifest_sha256, str) or not re.fullmatch(
        "[a-fA-F0-9]{64}", manifest_sha256
    ):
        raise EvidenceError(rule="digest")
    return manifest_sha256.lower()


def digest_flag(value):
    if type(value) is not bool:
        raise EvidenceError(rule="boolean")
    return value


def digest_distribution(distribution, caller=None):
    filtering = caller_matches(caller, ".list_profiles")
    if distribution is None and filtering:
        return None
    rule = "profile_distribution" if filtering else "distribution"
    if not isinstance(distribution, str) or distribution != distribution.strip():
        raise EvidenceError(rule=rule)
    try:
        return canonicalize_name(distribution, validate=True)
    except InvalidName as error:
        raise EvidenceError(rule=rule) from error


def digest_filter(value):
    if value is not None and (
        not isinstance(value, str) or not value or value.strip() != value
    ):
        raise EvidenceError(rule="profile_filter")
    return value


def digest_technology(technology, caller=None):
    if (
        not isinstance(technology, str)
        or not technology.isascii()
        or not technology
        or technology.strip() != technology
    ):
        rule = (
            "technology" if caller_matches(caller, ".assist") else "report_technology"
        )
        raise EvidenceError(rule=rule)
    return technology


def digest_model(model, caller=None):
    if caller_matches(caller, ".list_profiles"):
        return digest_filter(model)
    return molecular_input(model)


def digest_ref(ref):
    if not isinstance(ref, str) or not ref or ref != ref.strip():
        raise EvidenceError(rule="profile_ref")
    return ref


def digest_inspect_profile(inspect_profile):
    return None if inspect_profile is None else digest_ref(inspect_profile)


def digest_profile(profile):
    from ..experimental.profiles import ModelProfile

    return profile if isinstance(profile, ModelProfile) else digest_ref(profile)


def digest_registry(registry):
    from ..experimental.assets import AssetRegistry

    if registry is not None and not isinstance(registry, AssetRegistry):
        raise EvidenceError(rule="asset_selection")
    return registry


def digest_asset_ref(asset_ref):
    if asset_ref is not None and (
        not isinstance(asset_ref, str) or not asset_ref.strip()
    ):
        raise EvidenceError(rule="asset_ref")
    return asset_ref


def digest_root(root):
    return None if root is None else digest_manifest(root)


def digest_request(request):
    from ..experimental.requests import ModelRequest

    if not isinstance(request, ModelRequest):
        raise EvidenceError(rule="request")
    return request


def digest_assets(assets):
    from ..experimental.requests import AssetSelection

    if assets is not None and not isinstance(assets, AssetSelection):
        raise EvidenceError(rule="request_assets")
    return assets


def digest_limits(limits):
    if limits is None:
        return MappingProxyType({})
    if not isinstance(limits, Mapping):
        raise EvidenceError(rule="request_limits")
    values = dict(limits)
    for key, value in values.items():
        if (
            type(key) is not str
            or not key
            or not key.isprintable()
            or key != key.strip()
            or type(value) is not int
            or value < 0
        ):
            raise EvidenceError(rule="request_limits")
    return MappingProxyType(values)


def digest_id(value):
    if not isinstance(value, str) or not value.strip():
        raise EvidenceError(rule="identity")
    return value


def digest_mapping(mapping):
    if not isinstance(mapping, (tuple, list)) or not mapping:
        raise EvidenceError(rule="mapping")
    return tuple(mapping)


def digest_max_pairs(max_pairs):
    if type(max_pairs) is not int or max_pairs < 0:
        raise EvidenceError(rule="limit")
    return max_pairs


def molecular_input(value):
    # The native type and inventory are checked inside the selected route.
    if value is None:
        raise EvidenceError(rule="system")
    return value


ARGUMENT_DIGESTERS = {
    "inspect_profile": digest_inspect_profile,
    "technology": digest_technology,
    "request": digest_request,
    "assets": digest_assets,
    "limits": digest_limits,
    "registry": digest_registry,
    "asset_ref": digest_asset_ref,
    "root": digest_root,
    "distribution": digest_distribution,
    "manifest": digest_manifest,
    "manifest_sha256": digest_manifest_sha256,
    "model": digest_model,
    "family": digest_filter,
    "variant": digest_filter,
    "task": digest_filter,
    "route": digest_filter,
    "representation": digest_filter,
    "output": digest_filter,
    "ref": digest_ref,
    "profile": digest_profile,
    "reference": molecular_input,
    "model_id": digest_id,
    "reference_id": digest_id,
    "mapping": digest_mapping,
    "max_pairs": digest_max_pairs,
    "return_recorda": digest_flag,
    "skip_digestion": digest_flag,
}
