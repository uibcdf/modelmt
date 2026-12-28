"""The current archive reader is a source integration under review."""

from .exceptions import MissingReaderError

LIBRARIES = {"molsysmt": {"type": "soft", "pypi": None, "conda": None}}
EXCEPTION_CLASS = MissingReaderError
DOC_URL = "https://git.uibcdf.org/MolI/modelmt/src/branch/main/devguide/offline.md"
