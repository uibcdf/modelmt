"""Check attribution in the invented proposal review without a provider."""

import json
import shutil
import subprocess
import sys
from hashlib import sha256
from pathlib import Path

import pytest
from review_proposals import PIN, review

SOURCE = Path(__file__).with_name("proposals.json")


def test_relocated_review_in_fresh_process(tmp_path):
    for name in (SOURCE.name, "offline_support.py", "review_proposals.py"):
        shutil.copyfile(SOURCE.with_name(name), tmp_path / name)
    child = subprocess.run(
        [sys.executable, "-E", "-S", "-B", "review_proposals.py"],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        timeout=15,
        check=True,
    )
    report = json.loads(child.stdout)
    assert report == review(SOURCE, expected_sha256=PIN)
    assert report["source_schema"] == "example.proposals@1"
    assert report["sha256"] == PIN
    assert report["result_id"] == "demo-result" and report["run_id"] == "demo-run"
    assert report["generator"]["revision"] is None
    assert report["generator"]["reason"] == "not_recorded"
    rows = report["rows"]
    assert [r["token"] for r in rows] == ["entry-1", "entry-2", "entry-3", "entry-4"]
    assert [r["attempt"]["attempt_id"] for r in rows] == ["a1", "a2", "a3", "a4"]
    assert [
        (
            r["attempt"]["output_id"],
            r["attempt"]["identity"],
            r["score"]["subject"],
            r["score"]["value"],
        )
        for r in rows[:3]
    ] == [
        ("p1", "object-A", "p1", 0),
        ("p2", "object-A", "p2", 7),
        ("p3", "object-B", "p3", None),
    ]
    assert rows[0]["score"]["status"] == "available"
    assert rows[2]["score"]["status"] == "unavailable"
    assert rows[2]["score"]["reason"] == "not_reported"
    assert rows[3]["attempt"]["status"] == "failed"
    assert rows[3]["attempt"]["reason"] == "interrupted"
    assert rows[3]["score"] is None


def _repinned(tmp_path, doc):
    path = tmp_path / SOURCE.name
    raw = json.dumps(doc).encode()
    path.write_bytes(raw)
    return review(path, expected_sha256=sha256(raw).hexdigest())


def test_digest_before_decode_and_order_independent_associations(tmp_path):
    path = tmp_path / SOURCE.name
    path.write_bytes(b"invalid JSON")
    with pytest.raises(ValueError, match="Changed delivery"):
        review(path, expected_sha256=PIN)
    doc = json.loads(SOURCE.read_bytes())
    doc["attempts"].reverse()
    doc["scores"].reverse()
    reordered = _repinned(tmp_path, doc)
    assert reordered["sha256"] != PIN
    assert reordered["rows"] == review(SOURCE, expected_sha256=PIN)["rows"]


@pytest.mark.parametrize("field", ["value", "subject", "output_id"])
def test_reject_swaps_between_repeated_identities(tmp_path, field):
    doc = json.loads(SOURCE.read_bytes())
    a, b = doc["scores"][:2]
    a[field], b[field] = b[field], a[field]
    with pytest.raises(ValueError, match="Unexpected score for entry-1"):
        _repinned(tmp_path, doc)


@pytest.mark.parametrize(
    "location, field, replacement, error",
    [
        ((), "schema", "example.proposals@2", "Unexpected result"),
        ((), "extra", True, "Unexpected delivery fields"),
        ((), "result_id", "another-result", "Unexpected result"),
        ((), "run_id", "another-run", "Unexpected result"),
        (("generator",), "revision", "assumed", "generator provenance"),
        (("scores", 0), "definition", "different", "Unexpected score"),
        (("scores", 0), "producer", "example/scorer@2", "Unexpected score"),
        (("scores", 1), "value", False, "Unexpected score"),
        (("scores", 2), "value", 0, "Unexpected score"),
        (("scores", 2), "output_id", "s1", "Duplicate key"),
        (("scores", 2), "output_id", None, "Invalid records"),
        (("attempts", 0), "identity", "object-A", "Unexpected proposal"),
        (("attempts", 0), "attempt_id", "a2", "Duplicate key"),
        (("attempts", 1), "output_id", "p1", "Unexpected failure"),
    ],
)
def test_reject_inconsistent_delivery(tmp_path, location, field, replacement, error):
    doc = json.loads(SOURCE.read_bytes())
    row = doc
    for key in location:
        row = row[key]
    row[field] = replacement
    with pytest.raises(ValueError, match=error):
        _repinned(tmp_path, doc)


@pytest.mark.parametrize("table", ["attempts", "scores"])
def test_reject_incomplete_inventory(tmp_path, table):
    doc = json.loads(SOURCE.read_bytes())
    doc[table].pop()
    with pytest.raises(ValueError, match="inventory"):
        _repinned(tmp_path, doc)
