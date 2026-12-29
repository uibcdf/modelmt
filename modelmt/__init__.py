"""Molecular AI model evidence and structural assessment."""

from importlib.metadata import PackageNotFoundError, version

from smonitor.integrations import register_provider

from . import technologies
from ._private.smonitor import PACKAGE_ROOT

register_provider(PACKAGE_ROOT, provider="modelmt")

try:
    __version__ = version("modelmt")
except PackageNotFoundError:
    __version__ = "0.1.0+unknown"

_COMMON = ("assist", "list_technologies", "get_capabilities")
__all__ = ["__version__", "technologies", *_COMMON, *technologies.__all__]


def __getattr__(name):
    """Expose experimental shortcuts without loading the readers at import time."""
    if name in technologies.__all__:
        return getattr(technologies, name)
    if name in _COMMON:
        from . import experimental

        return getattr(experimental, name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def __dir__():
    return sorted(set(globals()) | set(__all__))
