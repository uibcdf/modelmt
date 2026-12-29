"""The same report must make sense to a person and an independent reader."""

import json
import subprocess
import sys
from dataclasses import FrozenInstanceError
from hashlib import sha256
from pathlib import Path

import pytest

from modelmt import experimental as mmt
from modelmt.exceptions import EvidenceError

NAMES = ("PepMLM", "DiffPepBuilder", "PepPrCLIP", "BindCraft")


def _document(name="PepMLM"):
    return json.loads(mmt.example_report(name).raw)


def _repin(doc):
    raw = json.dumps(doc).encode()
    return mmt.ReviewReport(raw=raw, manifest_sha256=sha256(raw).hexdigest())


def test_guides_distinguish_examples_from_support():
    guides = mmt.list_report_guides()
    assert tuple(g.technology for g in guides) == NAMES
    assert [g.kind for g in guides] == ["model", "method", "workflow", "workflow"]
    for guide in guides:
        assert guide.format == "modelmt.review@1"
        assert not guide.native_reader and not guide.executable
        assert not mmt.list_profiles(model=guide.technology)
        with pytest.raises(FrozenInstanceError):
            guide.executable = True


@pytest.mark.parametrize("name", NAMES)
def test_reopen_copied_example(tmp_path, name):
    original = mmt.example_report(name.swapcase())
    assert original.guide.technology == name and original.example
    expected = original.guide.example_sha256
    assert sha256(original.raw).hexdigest() == expected
    path = tmp_path / "moved.json"
    path.write_bytes(original.raw)
    moved = mmt.open_report(path, manifest_sha256=expected.upper())
    path.unlink()
    assert moved == original
    assert moved.result_id == "modelmt.review@1:sha256:" + expected
    assert moved.explain() == original.explain()
    assert "Invented example" in moved.explain()
    assert "cannot establish binding" in moved.explain()
    with pytest.raises(TypeError):
        moved.outputs["extra"] = None
    with pytest.raises(FrozenInstanceError):
        moved.attempts[0].status = "failed"
    for key, item in moved.outputs.items():
        assert moved.get_output(result_id=original.result_id, output_id=key) == item
        with pytest.raises(FrozenInstanceError):
            item.value = 5


def test_scores_and_failed_attempt_match_independent_review():
    report = mmt.example_report("PepMLM")
    assert report.summary == mmt.ReportSummary(4, 1, 3, 2, 2, 1)
    assert report.revision is None and report.run_id == "demo-run"
    source = Path(__file__).parents[1] / "devguide/evidence/proposals.json"
    fixture = json.loads(source.read_bytes())
    for attempt in fixture["attempts"]:
        (row,) = (a for a in report.attempts if a.attempt_id == attempt["attempt_id"])
        assert (row.status, row.reason, row.proposal_id, row.identity) == (
            attempt["status"],
            attempt.get("reason"),
            attempt.get("output_id"),
            attempt.get("identity"),
        )
    for score in fixture["scores"]:
        item = report.get_output(
            result_id=report.result_id, output_id=score["output_id"]
        )
        assert all(getattr(item, key) == value for key, value in score.items())
    text = report.explain()
    assert "revision unknown" in text and "distinct identities 2" in text
    assert "p1 and p2 both describe object-A" in text
    assert (
        text.index("p1 (object-A)")
        < text.index("score 0")
        < text.index("p2 (object-A)")
        < text.index("score 7")
    )
    assert "zero was reported" in text and "score unavailable (not reported)" in text
    assert "Failed (interrupted)" in text and "no recorded proposal" in text


def test_structure_associations_are_independent_of_row_order():
    doc = _document("DiffPepBuilder")
    doc["example"] = False
    first = _repin(doc)
    doc["outputs"].reverse()
    second = _repin(doc)
    assert "Saved review" in second.explain()
    assert first.result_id != second.result_id
    assert first.outputs == second.outputs
    assert first.summary == mmt.ReportSummary(2, 0, 2, 2, 2, 1)
    assert [(o.subject, o.value, o.mapping) for o in second.outputs.values()] == [
        ("p1", "shape-A", "map-A"),
        ("p1", "shape-B", "map-B"),
        ("p2", None, None),
    ]
    assert "structure shape-A, mapping map-A" in second.explain()
    assert "does not verify coordinates" in second.explain()


def test_position_has_a_collection_and_a_source():
    report = mmt.example_report("PepPrCLIP")
    item = report.outputs["r1"]
    assert item.collection == report.collection == "demo/list@3"
    assert item.collection_size == report.collection_size == 12
    assert item.producer == "example/reviewer@1" and item.subject == "p1"
    assert "position 4 of 12 in demo/list@3" in report.explain()
    assert "no probability" in report.explain()
    assert report.outputs["r2"].value is None
    assert report.summary.proposals == 2


def test_workflow_label_cannot_supply_unknown_provenance():
    report = mmt.example_report("BindCraft")
    structure, score, unknown = report.outputs.values()
    assert structure.producer != score.producer
    assert unknown.producer is None and structure.mapping is None
    assert report.summary == mmt.ReportSummary(2, 1, 1, 1, 2, 1)
    text = report.explain()
    assert "Source example/writer@2" in text and "Source example/reader@3" in text
    assert "Source unknown" in text and "mapping unknown" in text
    assert "which structure a score describes" in text


def test_a_report_can_have_only_failed_attempts():
    doc = _document()
    doc.update(attempts=doc["attempts"][-1:], outputs=[], run_id=None)
    report = _repin(doc)
    assert report.summary == mmt.ReportSummary(1, 1, 0, 0, 0, 0)
    assert (
        "Run unknown" in report.explain() and "Failed (interrupted)" in report.explain()
    )


def test_substitution_and_wrong_reference(tmp_path):
    report = mmt.example_report("PepMLM")
    source = tmp_path / "review.json"
    source.write_bytes(b"\xff")
    with pytest.raises(EvidenceError) as exc:
        mmt.open_report(source, manifest_sha256=report.manifest_sha256)
    assert exc.value.rule == "report_pin"
    doc = json.loads(report.raw)
    # A replacement can be internally consistent. It must not inherit the old reference.
    doc["outputs"][0]["subject"], doc["outputs"][1]["subject"] = "p1", "p2"
    other = _repin(doc)
    source.write_bytes(other.raw)
    with pytest.raises(EvidenceError, match="SHA-256"):
        mmt.open_report(source, manifest_sha256=report.manifest_sha256)
    assert other.outputs["s1"].subject != report.outputs["s1"].subject
    with pytest.raises(EvidenceError, match="same saved review"):
        other.get_output(result_id=report.result_id, output_id="s1")
    with pytest.raises(EvidenceError, match="same saved review"):
        report.get_output(result_id=report.result_id, output_id="absent")
    missing = report.get_output(result_id=report.result_id, output_id="s3")
    assert missing.value is None and missing.reason == "not_reported"


@pytest.mark.parametrize("name", [None, [], " pepmlm", "BindCraft2", "../pepmlm"])
def test_no_fallback_or_path_from_technology(name):
    with pytest.raises(EvidenceError) as exc:
        mmt.example_report(name)
    assert exc.value.rule == "report_technology"


@pytest.mark.parametrize(
    "tech,path,change,rule",
    [
        ("PepMLM", (), {"schema": "example.proposals@1"}, "report_schema"),
        ("PepMLM", (), {"example": 1}, "report_schema"),
        ("PepMLM", (), {"attempts": []}, "report_schema"),
        ("PepMLM", (), {"outputs": []}, "report_links"),
        ("PepMLM", ("attempts", 0), {"attempt_id": "a2"}, "report_attempt"),
        ("PepMLM", ("attempts", 0), {"proposal_id": "p2"}, "report_attempt"),
        ("PepMLM", ("attempts", 3), {"proposal_id": "p4"}, "report_attempt"),
        ("PepMLM", ("attempts", 3), {"reason": ""}, "report_attempt"),
        ("PepMLM", ("outputs", 0), {"output_id": "s1"}, "report_links"),
        ("PepMLM", ("outputs", 0), {"subject": "object-A"}, "report_links"),
        ("PepMLM", ("outputs", 0), {"definition": "no-revision"}, "report_output"),
        ("PepMLM", ("outputs", 0), {"producer": "bad\ntext@1"}, "report_output"),
        ("PepMLM", ("outputs", 0), {"units": "unknown"}, "report_output"),
        ("PepMLM", ("outputs", 1), {"value": False}, "report_output"),
        ("PepMLM", ("outputs", 1), {"value": float("nan")}, "report_output"),
        ("PepMLM", ("outputs", 1), {"value": float("inf")}, "report_output"),
        ("PepMLM", ("outputs", 1), {"value": None}, "report_output"),
        ("PepMLM", ("outputs", 2), {"value": 0}, "report_output"),
        ("PepMLM", ("outputs", 2), {"reason": None}, "report_output"),
        ("DiffPepBuilder", ("outputs", 1), {"mapping": {}}, "report_output"),
        ("DiffPepBuilder", ("outputs", 1), {"kind": "score"}, "report_output"),
        ("PepPrCLIP", (), {"collection": None}, "report_collection"),
        ("PepPrCLIP", ("collection",), {"size": True}, "report_collection"),
        ("PepPrCLIP", ("collection",), {"ref": "draft"}, "report_collection"),
        (
            "PepPrCLIP",
            ("outputs", 0),
            {"collection": "demo/list@2"},
            "report_collection",
        ),
        (
            "PepPrCLIP",
            ("outputs", 1),
            {"collection": "demo/list@2"},
            "report_collection",
        ),
        ("PepPrCLIP", ("outputs", 0), {"value": 0}, "report_collection"),
        ("PepPrCLIP", ("outputs", 0), {"value": 13}, "report_collection"),
        ("PepPrCLIP", ("outputs", 0), {"value": True}, "report_collection"),
        ("BindCraft", ("outputs", 0), {"kind": "rank"}, "report_output"),
    ],
)
def test_reject_invalid_report_even_with_new_digest(tech, path, change, rule):
    doc = _document(tech)
    row = doc
    for key in path:
        row = row[key]
    row.update(change)
    with pytest.raises(EvidenceError) as caught:
        _repin(doc)
    assert caught.value.rule == rule


def test_only_bounded_unambiguous_local_json(tmp_path):
    path = tmp_path / "report.json"
    raw = mmt.example_report("PepMLM").raw.replace(
        b'"a1"', b'"a1", "attempt_id":"a1"', 1
    )
    for payload in (raw, b"{", b"\xff", b"[" * 4000, b"[]"):
        path.write_bytes(payload)
        with pytest.raises(EvidenceError) as caught:
            mmt.open_report(path, manifest_sha256=sha256(payload).hexdigest())
        assert caught.value.rule == "report_schema"
    link = tmp_path / "link"
    link.symlink_to(path)
    path.write_bytes(b" " * (1024 * 1024 + 1))
    for bad in (path, link, tmp_path, tmp_path / "missing"):
        with pytest.raises(EvidenceError) as caught:
            mmt.open_report(bad, manifest_sha256="a" * 64)
        assert caught.value.rule == "report_file"
        assert str(tmp_path) not in str(caught.value)


def test_small_nonzero_values_cannot_be_explained_as_reported_zero():
    raw = mmt.example_report("PepMLM").raw.replace(b'"value": 0', b'"value": 1e-999')
    with pytest.raises(EvidenceError):
        mmt.ReviewReport(raw=raw, manifest_sha256=sha256(raw).hexdigest())


def test_all_examples_in_an_offline_reader_process():
    script = """
from devguide.evidence.offline_support import ALL_ENGINES, watch_offline
blocked = ALL_ENGINES | {"peptidemt", "molsysmt", "pepmlm", "diffpepbuilder", "pepprclip", "bindcraft"}
attempts = watch_offline(blocked)
import modelmt.experimental as api
for guide in api.list_report_guides():
    report = api.example_report(guide.technology)
    assert report.example and report.guide.interpretation in report.explain()
assert not attempts, attempts
"""
    child = subprocess.run(
        [sys.executable, "-B", "-c", script],
        text=True,
        capture_output=True,
        timeout=20,
    )
    assert child.returncode == 0, child.stderr


def _cli(*args):
    return subprocess.run(
        [sys.executable, "-B", "-m", "modelmt.experimental", *args],
        capture_output=True,
        text=True,
        timeout=20,
    )


def test_terminal_and_python_agree(tmp_path):
    listing = _cli()
    assert listing.returncode == 0 and all(name in listing.stdout for name in NAMES)
    report = mmt.example_report("PepMLM")
    saved = tmp_path / "report.json"
    saved.write_bytes(report.raw)
    for result in (
        _cli("--example", "PepMLM"),
        _cli("--report", saved, "--sha256", report.manifest_sha256),
    ):
        assert result.returncode == 0, result.stderr
        assert (
            result.stdout
            == report.explain() + "\n\nResult ID  " + report.result_id + "\n"
        )


def test_terminal_never_prints_unverified_values(tmp_path):
    path = tmp_path / "review.json"
    path.write_bytes(mmt.example_report("PepMLM").raw)
    for args, message in (
        (["--report", path], "together"),
        (["--report", path, "--sha256", "f" * 64], "expected SHA-256"),
        (["--example", "unknown"], "Choose PepMLM"),
    ):
        result = _cli(*args)
        assert result.returncode == 2 and result.stdout == ""
        assert result.stderr.count(message) == 1 and "Traceback" not in result.stderr


def test_terminal_discovers_names_and_reports_capabilities():
    names = _cli("--json")
    assert names.returncode == 0
    assert json.loads(names.stdout) == {"technologies": list(mmt.list_technologies())}
    info = mmt.assist("PepMLM")
    text = _cli("--technology", "pepmlm")
    assert text.returncode == 0 and text.stdout == info.explain() + "\n"
    data = _cli("--technology", "PepMLM", "--json")
    assert data.returncode == 0 and json.loads(data.stdout) == info.to_dict()
    ref = "modelmt/alphafold-db@1"
    check = _cli("--technology", "AlphaFold", "--inspect", ref, "--json")
    assert check.returncode == 0
    selected = json.loads(check.stdout)["inspection"]
    assert selected["profile"] == ref and selected["reasons"] == ["external_reader"]


def test_terminal_checks_name_before_explaining_one_output(tmp_path):
    report = mmt.example_report("PepMLM")
    path = tmp_path / "copy.json"
    path.write_bytes(report.raw)
    saved = ["--report", path, "--sha256", report.manifest_sha256]
    text = report.explain_output(result_id=report.result_id, output_id="s1")
    for selection in (["--example", "PepMLM"], [*saved, "--technology", "PepMLM"]):
        result = _cli(*selection, "--output", "s1")
        assert result.returncode == 0
        assert result.stdout == text + "\n\nResult ID  " + report.result_id + "\n"
    for args, diagnostic in (
        ([*saved, "--technology", "BindCraft"], "different technology"),
        ([*saved, "--output", "wrong"], "same saved review"),
        (["--inspect", "modelmt/boltz-2-original@1"], "--technology"),
        (["--technology", "Boltz", "--inspect", "Boltz"], "Several profiles"),
        (["--output", "s1"], "Select an"),
        (["--example", "PepMLM", "--json"], "Use --json"),
    ):
        failure = _cli(*args)
        assert failure.returncode == 2 and not failure.stdout
        assert diagnostic in failure.stderr and "object-A" not in failure.stderr
        assert "Traceback" not in failure.stderr
