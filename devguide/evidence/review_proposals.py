"""Reconcile one invented delivery with the reviewer's independent notes."""

import json
from hashlib import sha256
from pathlib import Path
from typing import NamedTuple

PIN = "7064338a844df4bc3fa11710a7c4d71d4669a4c5e5fbc332fe8cbf0d55534640"


class Entry(NamedTuple):
    """The token belongs to the reviewer. All other IDs belong to this result."""

    token: str
    attempt: str
    proposal: str | None
    identity: str | None
    score: str | None
    value: int | None


# These notes are supplied separately from the file, including the two
# observed numbers. Nothing here is a native provider field or measurement.
REVIEW = (
    Entry("entry-1", "a1", "p1", "object-A", "s1", 0),
    Entry("entry-2", "a2", "p2", "object-A", "s2", 7),
    Entry("entry-3", "a3", "p3", "object-B", "s3", None),
    Entry("entry-4", "a4", None, None, None, None),
)


def _unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate key {key}")
        result[key] = value
    return result


def _index(rows, key):
    if not isinstance(rows, list) or any(
        not isinstance(row, dict) or not isinstance(row.get(key), str) for row in rows
    ):
        raise ValueError(f"Invalid records for {key}")
    return _unique((row[key], row) for row in rows)


def _check_entry(entry, attempt, score):
    if entry.proposal is None:
        if attempt != {
            "attempt_id": entry.attempt,
            "status": "failed",
            "reason": "interrupted",
        }:
            raise ValueError(f"Unexpected failure record for {entry.token}")
        return
    if attempt != {
        "attempt_id": entry.attempt,
        "status": "available",
        "output_id": entry.proposal,
        "identity": entry.identity,
    }:
        raise ValueError(f"Unexpected proposal for {entry.token}")
    expected = {
        "output_id": entry.score,
        "subject": entry.proposal,
        "producer": "example/scorer@1",
        "definition": "example/number@1",
        "status": "available",
        "value": entry.value,
    }
    if entry.value is None:
        expected.update(status="unavailable", reason="not_reported")
    # A JSON false must never pass as the recorded integer zero.
    if score != expected or type(score["value"]) is not type(entry.value):
        raise ValueError(f"Unexpected score for {entry.token}")


def review(path, *, expected_sha256):
    """Check the entire example before returning any observations in caller order."""
    data = Path(path).read_bytes()
    if sha256(data).hexdigest() != expected_sha256:
        raise ValueError("Changed delivery")
    doc = json.loads(data, object_pairs_hook=_unique)
    fields = {"schema", "result_id", "run_id", "generator", "attempts", "scores"}
    if not isinstance(doc, dict) or doc.keys() != fields:
        raise ValueError("Unexpected delivery fields")
    if (
        doc["schema"] != "example.proposals@1"
        or doc["result_id"] != "demo-result"
        or doc["run_id"] != "demo-run"
    ):
        raise ValueError("Unexpected result or run")
    if doc["generator"] != {
        "name": "example/generator",
        "revision": None,
        "reason": "not_recorded",
    }:
        raise ValueError("Unexpected generator provenance")
    attempts = _index(doc.pop("attempts"), "attempt_id")
    scores = _index(doc.pop("scores"), "output_id")
    if attempts.keys() != {e.attempt for e in REVIEW} or scores.keys() != {
        e.score for e in REVIEW if e.score is not None
    }:
        raise ValueError("Unexpected attempt or score inventory")

    rows = []
    for entry in REVIEW:
        attempt = attempts[entry.attempt]
        score = scores.get(entry.score)
        _check_entry(entry, attempt, score)
        rows.append({"token": entry.token, "attempt": attempt, "score": score})
    return {
        "source_schema": doc["schema"],
        "sha256": expected_sha256,
        "result_id": doc["result_id"],
        "run_id": doc["run_id"],
        "generator": doc["generator"],
        "rows": rows,
    }


if __name__ == "__main__":
    if __package__:
        from .offline_support import ALL_ENGINES, watch_offline
    else:
        from offline_support import ALL_ENGINES, watch_offline

    attempts = watch_offline(ALL_ENGINES | {"pepmlm"})
    report = review(Path(__file__).with_name("proposals.json"), expected_sha256=PIN)
    if attempts:
        raise SystemExit(f"Blocked attempts: {attempts}")
    print(json.dumps(report, allow_nan=False))
