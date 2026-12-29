"""Validate the in-package declarations before exposing any of their views."""

from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType

from packaging.utils import canonicalize_name

from ._base import ModelProfile, ReportGuide, Technology


@dataclass(frozen=True, slots=True)
class Registry:
    names: tuple[str, ...]
    by_name: Mapping[str, Technology]
    guides: tuple[ReportGuide, ...]
    profiles: tuple[ModelProfile, ...]
    providers: Mapping[str, tuple[str, tuple[str, ...]]]


def build_registry(entries: tuple[Technology, ...]) -> Registry:
    """Derive ordered views and unambiguous aliases from a single inventory."""
    names = {}
    families = {}
    profiles = {}
    providers = {}
    for entry in entries:
        key = entry.name.casefold()
        if key in names:
            raise ValueError(f"Duplicate technology {entry.name}")
        names[key] = entry
        if entry.provider:
            root, files = entry.provider
            # Dotted names can import a parent package during discovery.
            if not root.isidentifier() or not files:
                raise ValueError(f"Invalid provider for {entry.name}")
        for profile in entry.profiles:
            if profile.model != entry.name or profile.ref in profiles:
                raise ValueError(f"Conflicting profile {profile.ref}")
            profiles[profile.ref] = profile
            family = profile.family.casefold()
            if families.setdefault(family, entry) is not entry:
                families[family] = None
            if profile.route != "local_python":
                continue
            dist = profile.distribution
            if (
                not entry.provider
                or not dist
                or canonicalize_name(dist, validate=True) != dist
            ):
                raise ValueError(f"Invalid provider for {profile.ref}")
            if providers.setdefault(dist, entry.provider) != entry.provider:
                raise ValueError(f"Conflicting provider {dist}")

    aliases = dict(names)
    for family, entry in families.items():
        if family in names and names[family] is not entry:
            raise ValueError(f"Family conflicts with technology {family}")
        if entry is not None:
            aliases[family] = entry
    return Registry(
        names=tuple(entry.name for entry in entries),
        by_name=MappingProxyType(aliases),
        guides=tuple(entry.guide for entry in entries if entry.guide),
        profiles=tuple(profiles.values()),
        providers=MappingProxyType(providers),
    )
