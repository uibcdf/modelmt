"""Optional import names. No route offers installation commands."""

from .exceptions import MissingReaderError

LIBRARIES = {
    # Both distributions claim this name. Never infer an installer from it.
    "boltz": {"type": "soft", "pypi": None, "conda": None},
    "molsysmt": {"type": "soft", "pypi": None, "conda": None},
    "sabueso": {"type": "soft", "pypi": None, "conda": None},
}
EXCEPTION_CLASS = MissingReaderError
DOC_URL = "https://git.uibcdf.org/MolI/modelmt/src/branch/main/devguide/offline.md"
