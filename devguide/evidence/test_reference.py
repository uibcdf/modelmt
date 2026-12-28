"""Offline controls for one reference-sensitivity study, independent of a ModelMT package."""

import json
import os
from hashlib import sha256
from pathlib import Path

import numpy as np
import pytest

PINS = {
    "AF-P52270-F1-model_v6.cif": "5f33a9bc769eed6f07d4e775431d714137fbc7f5a0d1bfcf1609c79683d66c41",
    "AF-P52270-F1-predicted_aligned_error_v6.json": "ac8e81cf534efe8a4baa8377d4577779daabf01bcb50b3a77b3ab912876874e8",
    "AF-P52270-F1-prediction-api.json": "f4a42682a479b14597601351fa5cec6402ee8287c7edb86f30f1100deb193917",
    "1tcd.pdb": "6a67597ad4d07d36fad72c7059a80b2297dc1218291b06261cae1f072e3c204d",
}


def _pin(path):
    digest = sha256(path.read_bytes()).hexdigest()
    if digest != PINS[path.name]:
        raise ValueError(f"Input mismatch for {path.name}")
    return {"path": path, "sha256": digest}


def _neighbors(distances):
    return (distances < 15.0) & ~np.eye(len(distances), dtype=bool)


def _agreement(prediction, reference, pairs):
    counts = pairs.sum(axis=1)
    if np.any(counts == 0):
        raise ValueError("No comparison for at least one selected site")
    errors = np.abs(prediction - reference)
    hits = sum(((errors < t) & pairs).sum(axis=1) for t in (0.5, 1.0, 2.0, 4.0))
    return 25 * hits / counts


def test_strict_thresholds_and_empty_denominator():
    ref = np.array([[0, 10, 15], [10, 0, 8], [15, 8, 0]], dtype=float)
    pred = np.array([[0, 10.5, 15], [10.5, 0, 10], [15, 10, 0]])
    pairs = _neighbors(ref)
    assert not pairs[0, 2] and not pairs.diagonal().any()
    np.testing.assert_array_equal(_agreement(pred, ref, pairs), [75, 50, 25])
    with pytest.raises(ValueError, match="No comparison"):
        _agreement(pred, ref, np.zeros_like(pairs))


def test_reject_changed_bytes_before_parsing(tmp_path):
    artifact = tmp_path / "AF-P52270-F1-model_v6.cif"
    artifact.write_bytes(b"substituted")
    with pytest.raises(ValueError, match="Input mismatch"):
        _pin(artifact)


@pytest.fixture(scope="module")
def originals():
    root = os.environ.get("MODELMT_SAMPLE")
    if not root:
        pytest.skip(
            "Set MODELMT_SAMPLE to the local Sabueso capture for the original data"
        )
    import molsysmt as msm
    import sabueso as sab

    root = Path(root)
    cif = _pin(root / "AF-P52270-F1-model_v6.cif")
    pae = _pin(root / "AF-P52270-F1-predicted_aligned_error_v6.json")
    entry = _pin(root / "AF-P52270-F1-prediction-api.json")
    crystal = _pin(Path(msm.systems["TcTIM"]["1tcd.pdb"]))
    tile = sab.get_prediction_confidence(
        {
            "provider": "AlphaFold DB",
            "model_id": "AF-P52270-F1",
            "version": 6,
            "accession": "P52270",
            "artifacts": {"coordinates": cif, "pae": pae},
        }
    )
    return (
        tile,
        pae["path"],
        json.loads(entry["path"].read_bytes()),
        cif["path"],
        crystal["path"],
    )


def test_preserve_provider_discrepancy_and_pae_direction(originals):
    import pyunitwizard as puw

    tile, pae, entries, _, _ = originals
    (entry,) = [row for row in entries if row["entryId"] == "AF-P52270-F1"]
    # The database entry revision and the reported pipeline have separate labels.
    assert entry["latestVersion"] == 6
    assert entry["toolUsed"] == "AlphaFold Monomer v2.0 pipeline"
    assert entry["uniprotAccession"] == "P52270"
    assert (entry["sequenceStart"], entry["sequenceEnd"]) == (1, 251)
    assert entry["globalMetricValue"] == 97.31
    assert tile.fields["global_confidence"]["value"]["mean_plddt"] == 97.32
    for i, j, expected in [(1, 5, 11), (5, 1, 6)]:
        cell = tile.pae(pae, ("A", "A"), aligned_region=[i], predicted_region=[j])
        assert cell["status"] == "acquired"
        assert cell["aligned_on"][0]["reference_position"] == i
        assert cell["predicted_position"][0]["reference_position"] == j
        np.testing.assert_array_equal(
            puw.get_value(cell["value"], to_unit="angstrom"), [[expected]]
        )


def _axis(system, chain, first):
    import molsysmt as msm

    atoms = msm.select(system, selection=f'atom_name=="CA" and chain_id=="{chain}"')
    data = msm.get(
        system,
        element="atom",
        selection=atoms,
        group_id=True,
        group_name=True,
        output_type="dictionary",
    )
    assert list(map(int, data["group_id"])) == list(range(first, 252))
    return atoms[4 - first :], list(data["group_name"])[4 - first :]


def _distances(system, indices):
    import molsysmt as msm

    distances = msm.structure.get_distances(
        system, selection=indices, structure_indices=0, pbc=False
    )
    values = msm.pyunitwizard.get_value(distances, to_unit="angstrom")[0]
    assert values.shape == (248, 248) and np.isfinite(values).all()
    return values


@pytest.fixture(scope="module")
def structures(originals):
    import molsysmt as msm

    return tuple(
        msm.convert(str(path), to_form="molsysmt.MolSys", get_missing_bonds=False)
        for path in originals[3:]
    )


def test_same_prediction_two_reference_copies(originals, structures):
    tile = originals[0]
    local = tile.plddt("A")["items"]
    assert [row["reference_position"] for row in local] == list(range(1, 252))
    assert np.mean([row["value"] for row in local[3:]]) == pytest.approx(
        97.68, abs=0.005
    )

    model, crystal = structures
    model_axis, a_axis, b_axis = (
        _axis(model, "A", 1),
        _axis(crystal, "A", 4),
        _axis(crystal, "B", 3),
    )
    assert model_axis[1] == a_axis[1] == b_axis[1]
    pred = _distances(model, model_axis[0])
    a, b = _distances(crystal, a_axis[0]), _distances(crystal, b_axis[0])
    np.testing.assert_array_equal(
        _agreement(pred, pred, _neighbors(pred)), np.full(248, 100)
    )
    ma, mb = _neighbors(a), _neighbors(b)
    common = ma & mb
    assert [m.sum() // 2 for m in (ma, mb, common)] == [6612, 6548, 6442]
    for left, right, means, changed in [
        (ma, mb, [99.58, 96.77], 30),
        (common, common, [99.56, 97.04], 28),
    ]:
        x, y = _agreement(pred, a, left), _agreement(pred, b, right)
        np.testing.assert_allclose([x.mean(), y.mean()], means, rtol=0, atol=0.005)
        assert np.count_nonzero(abs(x - y) > 5) == changed
    wrong_order = pred[::-1, ::-1]
    assert _agreement(wrong_order, a, ma).mean() == pytest.approx(26.66, abs=0.005)


def _coordinates(system):
    import molsysmt as msm

    return msm.pyunitwizard.get_value(
        msm.get(system, coordinates=True), to_unit="nm"
    ).copy()


def _changed_copy(system, xyz):
    import molsysmt as msm

    other = msm.copy(system)
    msm.set(other, coordinates=msm.pyunitwizard.quantity(xyz, "nm"))
    return other


def test_distance_score_cannot_identify_a_reflection(structures):
    import molsysmt as msm

    model, _ = structures
    xyz = _coordinates(model)
    atoms, _ = _axis(model, "A", 1)
    initial = _distances(model, atoms)
    expected = msm.structure.get_alpha_carbon_chirality(model)
    status = expected["status"][0]
    assert (status == "l_like").sum() == 234
    assert (status == "achiral_glycine").sum() == 17
    for factors, orientation in [([-1, -1, 1], 1), ([-1, 1, 1], -1)]:
        other = _changed_copy(model, xyz * factors)
        observed = _distances(other, atoms)
        np.testing.assert_allclose(observed, initial, rtol=0, atol=1e-10)
        scores = _agreement(observed, initial, _neighbors(initial))
        np.testing.assert_array_equal(scores, np.full(248, 100))
        measured = msm.structure.get_alpha_carbon_chirality(other)
        np.testing.assert_array_equal(
            measured["group_indices"], expected["group_indices"]
        )
        np.testing.assert_array_equal(measured["sign"], orientation * expected["sign"])
        expected_status = np.where(
            status == "achiral_glycine",
            status,
            "l_like" if orientation == 1 else "d_like",
        )
        np.testing.assert_array_equal(measured["status"][0], expected_status)
    np.testing.assert_array_equal(xyz, _coordinates(model))


def test_identical_internal_distances_can_hide_wrong_relative_placement(structures):
    import molsysmt as msm

    model, _ = structures
    atoms, _ = _axis(model, "A", 1)
    initial = _distances(model, atoms)
    groups = np.asarray(msm.get(model, element="atom", group_index=True))
    np.testing.assert_array_equal(groups[atoms], np.arange(3, 251))
    xyz = _coordinates(model)
    shifted = xyz.copy()
    # The two halves are artificial test partitions, with no domain assignment.
    second = groups >= 127
    shifted[:, second, 0] += 1.0
    other = _changed_copy(model, shifted)
    observed = _distances(other, atoms)
    pairs = _neighbors(initial)
    in_second = second[atoms]
    internal = pairs & (in_second[None, :] == in_second[:, None])
    crossing = pairs & ~internal
    assert [m.sum() // 2 for m in (pairs, internal, crossing)] == [6724, 5144, 1580]
    assert crossing.any(axis=1).sum() == 203
    np.testing.assert_allclose(
        observed[internal], initial[internal], rtol=0, atol=1e-10
    )
    np.testing.assert_array_equal(
        _agreement(observed, initial, internal), np.full(248, 100)
    )
    assert _agreement(observed, initial, pairs).mean() == pytest.approx(
        84.174335, abs=1e-6
    )
    # Each crossing pair contributes once, including those beyond every tolerance.
    errors = np.abs(observed - initial)[np.triu(crossing, 1)]
    assert len(errors) == 1580
    assert (errors >= 4).sum() == 769
    fraction = np.mean([np.mean(errors < t) for t in (0.5, 1, 2, 4)])
    assert 100 * fraction == pytest.approx(24.208861, abs=1e-6)
    np.testing.assert_array_equal(xyz, _coordinates(model))
