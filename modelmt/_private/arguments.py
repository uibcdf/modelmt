"""Argument checks shared by the experimental profiles."""

import os
import re
from pathlib import Path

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


def digest_distribution(distribution):
    if not isinstance(distribution, str) or distribution != distribution.strip():
        raise EvidenceError(rule="distribution")
    try:
        return canonicalize_name(distribution, validate=True)
    except InvalidName as error:
        raise EvidenceError(rule="distribution") from error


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
    "distribution": digest_distribution,
    "manifest": digest_manifest,
    "manifest_sha256": digest_manifest_sha256,
    "model": molecular_input,
    "reference": molecular_input,
    "model_id": digest_id,
    "reference_id": digest_id,
    "mapping": digest_mapping,
    "max_pairs": digest_max_pairs,
    "return_recorda": digest_flag,
    "skip_digestion": digest_flag,
}
