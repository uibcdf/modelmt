"""Check the arithmetic of the synthetic collection example, without an engine."""

import json
from collections import Counter
from fractions import Fraction
from itertools import combinations
from pathlib import Path
from statistics import mean

import pytest

SHORT = {("A", "1"), ("A", "2"), ("A", "3")}
LONG = {("B", "1"), ("C", "1")}


def _read_example():
    data = json.loads(
        Path(__file__).with_name("collection.json").read_text(encoding="utf-8")
    )
    assert data["observable"] == {
        "name": "separation",
        "sites": ["left", "right"],
        "unit": "pm",
    }
    return data


def _models(rows):
    return {
        (row["prediction_id"], row["candidate_id"]): row
        for row in rows
        if row["candidate_id"] is not None
    }


def _short_share(groups):
    counts = Counter(groups.values())
    if not counts:
        return None
    weight = sum(Fraction(1, counts[g]) for k, g in groups.items() if k in SHORT)
    return weight / len(counts)


def test_occurrence_candidate_and_coverage_counts():
    data = _read_example()
    rows = data["outcomes"]
    assert len(rows) == len({(r["prediction_id"], r["slot"]) for r in rows}) == 7
    assert [r["reason"] for r in rows if r["candidate_id"] is None] == [
        "failed_attempt"
    ]
    models = _models(rows)
    assert len(models) == 6
    assert models[("D", "1")]["reason"] == "unmapped_site"
    available = {key for key, row in models.items() if row["value"] is not None}
    assert available == SHORT | LONG
    display = list(map(tuple, data["display"]))
    assert len(display) == 7 and set(display) == set(models)
    assert Counter(display)[("A", "1")] == 2
    measured = [key for key in display if key in available]
    assert (sum(k in SHORT for k in measured), len(measured)) == (4, 6)
    assert (len(set(measured) & SHORT), len(set(measured))) == (3, 5)
    # Showing B/1 four more times reverses the row majority alone.
    repeated = measured + [("B", "1")] * 4
    assert sum(k in SHORT for k in repeated) < len(repeated) / 2
    assert _short_share({k: k for k in repeated}) == Fraction(3, 5)


def test_distinct_scopes_and_tied_representatives():
    data = _read_example()
    models = _models(data["outcomes"])
    values = {k: row["value"] for k, row in models.items() if row["value"] is not None}
    pairs = {
        frozenset((i, j)): abs(values[i] - values[j])
        for i, j in combinations(values, 2)
    }
    assert sorted(pairs.values()) == [20, 20, 40, 40, 560, 580, 600, 600, 620, 640]
    assert mean(pairs.values()) == 372
    assert max(values[k] for k in SHORT) < min(values[k] for k in LONG)
    assert mean(values.values()) == 460 and 460 not in values.values()
    assert data["pair_tolerance_pm"] == 50
    compatible = {
        pair
        for pair, difference in pairs.items()
        if difference <= data["pair_tolerance_pm"]
    }
    # The two declared sets are disjoint cliques with no cross edges in this fixture.
    assert compatible == {
        frozenset(p) for group in (SHORT, LONG) for p in combinations(group, 2)
    }
    for group, expected in [(SHORT, {("A", "2")}), (LONG, LONG)]:
        costs = {i: sum(abs(values[i] - values[j]) for j in group) for i in group}
        assert {
            i for i, cost in costs.items() if cost == min(costs.values())
        } == expected


@pytest.mark.parametrize("reverse", [False, True])
def test_source_weighting_changes_the_conclusion(reverse):
    rows = _read_example()["outcomes"]
    models = _models(rows[::-1] if reverse else rows)
    groups = {
        k: row["source_group"] for k, row in models.items() if row["value"] is not None
    }
    assert len({groups[k] for k in SHORT}) == 1
    assert len(set(groups.values())) == 3
    assert _short_share({k: k for k in groups}) == Fraction(3, 5)
    assert _short_share(groups) == Fraction(1, 3)
    assert _short_share({**groups, ("C", "1"): groups[("B", "1")]}) == Fraction(1, 2)
    # Splitting the weight inside a group must also work for conflicting samples.
    assert _short_share(
        {("A", "1"): "x", ("B", "1"): "x", ("C", "1"): "y"}
    ) == Fraction(1, 4)
    assert _short_share({}) is None
