"""Bounded local documents shared by registries and review reports."""

import hashlib
import json
import os
import stat
from contextlib import contextmanager
from pathlib import Path

from ..exceptions import EvidenceError

_MAX_MANIFEST_BYTES = 1024 * 1024


def _unique_object(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("Duplicate field")
    return result


def _number(literal):
    """Do not turn a nonzero observation into a reported zero on float underflow."""
    value = float(literal)
    if value == 0 and any(d in "123456789" for d in literal.lower().partition("e")[0]):
        raise ValueError("Number underflow")
    return value


@contextmanager
def _regular_file(name, *, directory=None):
    """Open only a regular file and check its identity across the open."""
    before = os.stat(name, dir_fd=directory, follow_symlinks=False)
    if not stat.S_ISREG(before.st_mode):
        raise _UnsafeFile
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
    with os.fdopen(os.open(name, flags, dir_fd=directory), "rb") as stream:
        opened = os.fstat(stream.fileno())
        if not stat.S_ISREG(opened.st_mode) or not os.path.samestat(before, opened):
            raise _UnsafeFile
        yield stream, opened


class _UnsafeFile(OSError):
    """The file is special, a link or was replaced while opening it."""


def read_manifest(path, *, file_rule):
    """Read at most one byte beyond the limit, even if the file grows."""
    try:
        with _regular_file(Path(path)) as (stream, _):
            return stream.read(_MAX_MANIFEST_BYTES + 1)
    except OSError:
        raise EvidenceError(rule=file_rule) from None


def decode_manifest(raw, pin, *, file_rule, pin_rule, schema_rule):
    """Check the byte identity before decoding any user-supplied field."""
    if not isinstance(raw, bytes) or len(raw) > _MAX_MANIFEST_BYTES:
        raise EvidenceError(rule=file_rule)
    if hashlib.sha256(raw).hexdigest() != pin:
        raise EvidenceError(rule=pin_rule)
    try:
        return json.loads(
            raw.decode("utf-8"), object_pairs_hook=_unique_object, parse_float=_number
        )
    except (ValueError, RecursionError):
        raise EvidenceError(rule=schema_rule) from None
