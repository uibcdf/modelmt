"""Molecular AI model evidence and structural assessment."""

from importlib.metadata import PackageNotFoundError, version

from smonitor.integrations import register_provider

from ._private.smonitor import PACKAGE_ROOT

register_provider(PACKAGE_ROOT, provider="modelmt")

try:
    __version__ = version("modelmt")
except PackageNotFoundError:
    __version__ = "0.1.0+unknown"

__all__ = ["__version__"]
