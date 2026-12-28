"""Independent receiving controls for the pinned AlphaFold DB study."""

import json
import os
import shutil
import subprocess
import sys
from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest
from offline_support import PINS
from receive_deposit import _check_pae, _verify, receive


def test_receive_deposit_in_fresh_process(tmp_path):
    sample = os.environ.get("MODELMT_SAMPLE")
    if not sample:
        pytest.skip("Set MODELMT_SAMPLE to the pinned Sabueso capture")
    import modelmt

    # The standalone copy has no test helpers or archive writer. Supply the
    # package root only for source runs. Installed runs use their own interpreter.
    for name in ("receive_deposit.py", "offline_support.py"):
        shutil.copyfile(Path(__file__).with_name(name), tmp_path / name)
    env = dict(os.environ, MODELMT_SAMPLE=str(Path(sample).resolve(strict=True)))
    paths = [str(tmp_path)]
    root = Path(__file__).resolve().parents[2]
    if Path(modelmt.__file__).resolve() == root / "modelmt/__init__.py":
        paths.append(str(root))
    env["PYTHONPATH"] = os.pathsep.join(paths)
    child = subprocess.run(
        [sys.executable, "-B", "-P", "receive_deposit.py"],
        env=env,
        cwd=tmp_path,
        text=True,
        capture_output=True,
        timeout=60,
        check=False,
    )
    assert child.returncode == 0, child.stderr
    report = json.loads(child.stdout)
    assert report["sha256"] == PINS
    assert report["profile"] == "modelmt/alphafold-db@1"
    assert report["model"] == "AF-P52270-F1 v6"
    assert report["pipeline"] == "AlphaFold Monomer v2.0 pipeline"
    assert report["global_plddt"] == {"entry": 97.31, "modelcif": 97.32}
    assert report["pae"] == {
        "axes": ["aligned_on", "predicted_position"],
        "unit": "angstrom",
        "cells_checked": 251**2,
        "A1_to_A5": 11,
        "A5_to_A1": 6,
    }
    assert report["method"] == "modelmt.mapped-distance-agreement@1"
    assert report["sites"] == 248
    # Independent reference study, ascending positions on both copies.
    # Within and between entries contain (eligible pairs, threshold hits).
    for chain, pairs, mean, within, between in (
        ("A", 6612, 99.58, (5076, 20217), (1536, 6122)),
        ("B", 6548, 96.77, (5016, 19442), (1532, 6062)),
    ):
        copy = report["copies"][chain]
        assert copy["reference"] == "1TCD " + chain
        assert copy["pairs"] == pairs == copy["within_pairs"] + copy["between_pairs"]
        assert copy["mean_percent"] == pytest.approx(mean, abs=0.005)
        for scope, (count, hits) in (("within", within), ("between", between)):
            assert copy[scope + "_pairs"] == count
            assert copy[scope + "_percent"] == 25 * hits / count
    assert report["difference_over_five_points"] == [
        *range(130, 139),
        *range(169, 180),
        183,
        198,
        199,
        200,
        202,
        214,
        215,
        216,
        235,
        236,
    ]


def test_refuse_replacement_before_reading(tmp_path):
    (tmp_path / "AF-P52270-F1-model_v6.cif").write_bytes(b"replacement")
    with pytest.raises(ValueError, match="Input mismatch"):
        receive(tmp_path)


def test_refuse_reversed_pae():
    import pyunitwizard as puw

    labels = [
        {"chain_id": "A", "position": p, "reference_position": p} for p in range(1, 252)
    ]
    raw = np.zeros((251, 251))
    raw[6, 8] = 7  # Outside both displayed cells.
    block = {
        "status": "acquired",
        "source": {"sha256": "a" * 64},
        "orientation": ["aligned_on", "predicted_position"],
        "aligned_on": labels,
        "predicted_position": labels,
        "value": puw.quantity(raw, "angstrom"),
    }
    assert _check_pae(block, raw, "a" * 64)["cells_checked"] == 63001
    with pytest.raises(ValueError, match="directed source"):
        _check_pae({**block, "value": puw.quantity(raw.T, "angstrom")}, raw, "a" * 64)
    with pytest.raises(ValueError, match="directed source"):
        _check_pae({**block, "value": puw.quantity(raw, "nm")}, raw, "a" * 64)
    with pytest.raises(ValueError, match="axis"):
        _check_pae({**block, "aligned_on": labels[::-1]}, raw, "a" * 64)


def test_refuse_incorrect_assessment_associations():
    from modelmt import experimental as mmt
    from modelmt.experimental.assessment import Agreement, Pair

    sites = {4: ("X", 0, [0, 0, 0]), 5: ("X", 1, [1, 0, 0])}
    args = ("model", "ref", sites, sites, [4, 5])
    mapping = (mmt.SiteMatch("4", 0, 0, "left"), mmt.SiteMatch("5", 1, 1, "left"))
    full = Agreement(1, 100)
    pair = Pair(0, 1, 1, 1, 4)
    result = mmt.Assessment(
        "model", "ref", mapping, (pair,), (full, full), full, Agreement(0, None)
    )
    assert _verify(result, *args) == {4: 100, 5: 100}
    # Both sites keep identical labels and scores under a false assignment.
    switched = tuple(replace(s, reference_atom=1 - s.reference_atom) for s in mapping)
    for change, message in (
        ({"reference_id": "other"}, "identity"),
        ({"mapping": switched}, "correspondence"),
        ({"mapping": mapping[::-1]}, "positions"),
        ({"mapping": mapping[:1]}, "positions"),
        ({"pairs": (replace(pair, second=0),)}, "pair association"),
        ({"local": (full, Agreement(2, 100))}, "denominator"),
        ({"between": Agreement(0, 0)}, "score"),
    ):
        with pytest.raises(ValueError, match=message):
            _verify(replace(result, **change), *args)
