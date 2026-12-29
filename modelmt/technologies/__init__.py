"""Experimental technology modules. Only the modules listed here participate."""

from . import admet_ai, alphafold, bindcraft, boltz, diffpepbuilder, pepmlm, pepprclip
from ._registry import build_registry

# Keep discovery order independent of imports, the filesystem and installed engines.
_MODULES = (pepmlm, diffpepbuilder, pepprclip, bindcraft, boltz, alphafold, admet_ai)
_REGISTRY = build_registry(tuple(module._entry for module in _MODULES))
__all__ = [module.__name__.rsplit(".", 1)[-1] for module in _MODULES]
