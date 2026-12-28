"""Check the invented histories in architecture_cases.md without a model runtime."""

import json
from itertools import chain
from pathlib import Path

import pytest


@pytest.fixture
def history():
    return json.loads(Path(__file__).with_name("lifecycle.json").read_text("utf-8"))


def test_alias_needs_issuer_and_catalogue_revision(history):
    request = history["request"]
    profiles = history["profiles"]
    selected = {}
    for key, resolution in history["resolutions"].items():
        assert resolution["request"] == request["id"]
        catalogue = history["catalogues"][resolution["catalogue"]]
        ids = catalogue[request["label"]]
        names = [profiles[i]["model"] for i in ids]
        assert [name.split("/")[-1] for name in names] == ["fold", "fold"]
        (match,) = [i for i in ids if profiles[i]["model"] == request["model"]]
        assert match == resolution["profile"]
        profile = profiles[match]
        assert resolution["model"] == profile["model"]
        assert resolution["revision"] == profile["revision"]
        assert resolution["effective_input"] == "S"
        assert resolution["assets"] == profile["assets"]
        assert resolution["code"] == profile["code"] == "C7"
        selected[key] = (profile["revision"], profile["assets"]["weights"])
    assert selected == {"A": (1, "W1"), "B": (2, "W2")}


def test_asset_checks_need_roles_and_the_original_selection(history):
    expected = history["resolutions"]["A"]["assets"]
    swapped = {"weights": "K", "config": "W1"}
    replacement = history["resolutions"]["B"]["assets"]
    assert set(swapped.values()) == set(expected.values())
    for observed, changed in [
        (swapped, {"weights", "config"}),
        (replacement, {"weights"}),
    ]:
        assert {
            role for role in expected if observed[role] != expected[role]
        } == changed


def test_reopen_partial_and_final_predictions_without_the_catalogue(history):
    del history["catalogues"], history["profiles"]
    predictions = history["predictions"]
    assert predictions["P1"]["predecessor"] == "P1a"
    origins = {}
    failures = {}
    selections = {}
    fulfilled = {}
    for key, result in predictions.items():
        run_id = result["run"]
        run = history["runs"][run_id]
        resolution = history["resolutions"][run["resolution"]]
        selections[key] = (resolution["revision"], resolution["assets"]["weights"])
        fulfilled[key] = set()
        failures[key] = []
        for outcome_id in result["outcomes"]:
            row = run["outcomes"][outcome_id]
            if row["status"] == "failed":
                assert row["candidate"] is None
                failures[key].append((row["attempt"], row["slot"]))
            else:
                assert row["status"] == "available"
                assert row["slot"] not in fulfilled[key]
                fulfilled[key].add(row["slot"])
                ref = (key, row["candidate"])
                assert ref not in origins
                origins[ref] = (run_id, outcome_id)

    assert selections == {"P1a": (1, "W1"), "P1": (1, "W1"), "P2": (2, "W2")}
    slots = set(history["request"]["slots"])
    assert fulfilled == {"P1a": {0}, "P1": slots, "P2": slots}
    assert failures == {"P1a": [(1, 1)], "P1": [(1, 1)], "P2": []}
    assert origins == {
        ("P1a", "c0"): ("R1", "o1"),
        ("P1", "c0"): ("R1", "o1"),
        ("P1", "c1"): ("R1", "o3"),
        ("P2", "c0"): ("R2", "o1"),
        ("P2", "c1"): ("R2", "o2"),
    }
    assert len(set(origins.values())) == 4


def test_batch_positions_survive_a_retry(history):
    batch = history["batch"]
    assert list(chain.from_iterable(batch["plan"])) == batch["inputs"]
    attempts = {a["id"]: a for a in batch["attempts"]}
    assert len(attempts) == len(batch["attempts"]) == 3
    assert len({a["instance"] for a in attempts.values()}) == 1
    assert [a["subset"] for a in attempts.values() if "retry_of" not in a] == [0, 1]
    (retry,) = [a for a in attempts.values() if "retry_of" in a]
    initial = attempts[retry["retry_of"]]
    assert initial["subset"] == retry["subset"] == 1
    assert initial["status"] == "interrupted" and not initial["rows"]
    positions = {}
    for attempt in attempts.values():
        for index, occurrence in enumerate(attempt["rows"]):
            assert occurrence == batch["plan"][attempt["subset"]][index]
            assert occurrence not in positions
            positions[occurrence] = (attempt["id"], index)
    assert positions == {"i0": (1, 0), "i1": (1, 1), "i2": (3, 0)}


def test_contact_correction_is_scoped_to_individual_outputs(history):
    affected, unaffected, uncertain = set(), set(), set()
    for output in history["outputs"]:
        ref = (output["result"], output["id"])
        if "contacts-1" in output["consumed"]:
            affected.add(ref)
        elif output["complete"]:
            unaffected.add(ref)
        else:
            uncertain.add(ref)
    assert affected == {("A1", "score2")}
    assert unaffected == {("A1", "score")}
    assert uncertain == {("A2", "score")}
