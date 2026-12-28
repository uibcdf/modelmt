"""Exercise the experimental package against the independent evidence controls."""

import json
from hashlib import sha256
from pathlib import Path

import numpy as np
import pytest
from offline_support import pin
from test_model_cases import _source, _stage_archive
from test_reference import _axis, _changed_copy, _coordinates


def test_modelmt_receives_reordered_archive(tmp_path, monkeypatch):
    manifest, pin = _stage_archive(tmp_path, monkeypatch)
    import molsysmt as msm
    import pyunitwizard as puw
    from smonitor.integrations.diagnostic import FormatError

    import modelmt.experimental as mmt
    from modelmt.exceptions import EvidenceError

    # Change row order without changing the order of the underlying payloads.
    data = json.loads(manifest.read_bytes())
    ids = [r["candidate_id"] for r in data["candidates"]]
    data["candidates"].reverse()
    manifest.write_text(json.dumps(data))
    with pytest.raises(FormatError, match="manifest_sha256_mismatch"):
        mmt.open_prediction(manifest, manifest_sha256=pin)
    pin = sha256(manifest.read_bytes()).hexdigest()
    with puw.context(standard_units=["picometer", "fs"]):
        result = mmt.open_prediction(manifest, manifest_sha256=pin.upper())
        assert result.manifest_sha256 == pin
        assert tuple(result.candidates) == tuple(ids[1:3])
        assert [row.source_id for row in result.outcomes] == ids
        assert [row.candidate_id for row in result.outcomes] == [None, *ids[1:3], None]
        assert result.outcomes[-1].reasons == ("invalid_ptm",)
        assert result.report["provenance"] is None
        assert [
            result.get_confidence(candidate_id=ids[i], metric="ptm").value
            for i in (2, 1, 2)
        ] == [0.65, 0.0, 0.65]
        missing = result.get_confidence(candidate_id=ids[1], metric="pae")
        assert missing.status == "unavailable" and missing.value is None
        pae = result.get_confidence(candidate_id=ids[2], metric="pae")
        assert pae.axes == ("alignment_token", "evaluated_token")
        np.testing.assert_array_equal(
            puw.get_value(pae.value, to_unit="angstrom"), [[0, 3], [7, 0]]
        )
        assert result.get_mapping(candidate_id=ids[2])["group_id"] == ("21", "23")
    with pytest.raises(TypeError):
        result.report["candidates"][0]["status"] = "valid"
    with pytest.raises(EvidenceError):
        result.to_molsys(candidate_id=ids[0])
    with pytest.raises(EvidenceError):
        result.get_confidence(candidate_id=ids[1], metric="unknown")
    result.get_confidence(candidate_id=ids[1], metric="plddt").value[0] = 0
    assert result.get_confidence(candidate_id=ids[1], metric="plddt").value[0] == 0.4
    view = result.to_molsys(candidate_id=ids[2], return_report=True)
    (row,) = view["report"]["structures"]
    assert (row["candidate_id"], row["output_index"], row["structure_index"]) == (
        ids[2],
        1,
        0,
    )
    original = _coordinates(view["molecular_system"])
    msm.set(view["molecular_system"], coordinates=puw.quantity(original + 1, "nm"))
    np.testing.assert_array_equal(
        _coordinates(result.to_molsys(candidate_id=ids[2])), original
    )
    moved = manifest.parent.rename(tmp_path / "again") / manifest.name
    assert mmt.open_prediction(moved, manifest_sha256=pin).result_id == result.result_id
    (moved.parent / "confidence_example_model_1.json").write_bytes(b"{}")
    with pytest.raises(FormatError, match="changed_or_missing_confidence"):
        mmt.open_prediction(moved, manifest_sha256=pin)


def test_modelmt_receives_empty_archive(tmp_path, monkeypatch):
    manifest, pin = _stage_archive(tmp_path, monkeypatch, empty=True)
    import modelmt.experimental as mmt
    from modelmt.exceptions import EvidenceError

    result = mmt.open_prediction(manifest, manifest_sha256=pin)
    assert not result.candidates
    assert [o.status for o in result.outcomes] == ["missing"] * 4
    with pytest.raises(EvidenceError):
        result.to_molsys(candidate_id=result.outcomes[0].source_id)


def test_modelmt_two_references_and_relative_placement():
    source = _source("MODELMT_SAMPLE")
    import molsysmt as msm
    import pyunitwizard as puw

    import modelmt.experimental as mmt
    from modelmt.exceptions import EvidenceError

    model, crystal = (
        msm.convert(
            str(pin(file)["path"]), to_form="molsysmt.MolSys", get_missing_bonds=False
        )
        for file in (
            source / "AF-P52270-F1-model_v6.cif",
            Path(msm.systems["TcTIM"]["1tcd.pdb"]),
        )
    )
    atoms, names = _axis(model, "A", 1)
    scores = []
    for chain, start in [("A", 4), ("B", 3)]:
        other, labels = _axis(crystal, chain, start)
        assert names == labels
        mapping = [
            mmt.SiteMatch(str(i + 4), a, b, "left" if i < 124 else "right")
            for i, (a, b) in enumerate(zip(atoms, other, strict=True))
        ]
        with puw.context(standard_units=["angstrom", "fs"]):
            result = mmt.assess(
                model,
                reference=crystal,
                model_id="AF-P52270-F1 v6",
                reference_id="1TCD " + chain,
                mapping=mapping,
            )
        assert result.reference_id == "1TCD " + chain
        assert len(result.pairs) == {"A": 6612, "B": 6548}[chain]
        scores.append(np.array([entry.score for entry in result.local]))
    np.testing.assert_allclose(
        np.mean(scores, axis=1), [99.58, 96.77], rtol=0, atol=0.005
    )
    assert np.count_nonzero(abs(scores[0] - scores[1]) > 5) == 30

    groups = np.asarray(msm.get(model, element="atom", group_index=True))
    xyz = _coordinates(model)
    xyz[:, groups >= 127, 0] += 1.0
    shifted = _changed_copy(model, xyz)
    matches = [
        mmt.SiteMatch(s.site_id, s.model_atom, s.model_atom, s.region)
        for s in reversed(mapping)
    ]
    args = dict(reference=model, model_id="shifted", reference_id="original")
    result = mmt.assess(shifted, **args, mapping=matches)
    assert result.within.n_pairs == 5144 and result.within.score == 100
    assert result.between.n_pairs == 1580
    assert result.between.score == pytest.approx(24.208861, abs=1e-6)
    assert result.mapping[0].site_id == "251"
    assert mmt.assess(model, **args, mapping=matches[:1]).local[0].score is None
    for invalid in ([matches[0]] * 2, [], [mmt.SiteMatch("a", 999999, 1, "left")]):
        with pytest.raises(EvidenceError):
            mmt.assess(shifted, **args, mapping=invalid)
    with pytest.raises(EvidenceError, match="budget"):
        mmt.assess(shifted, **args, mapping=matches, max_pairs=10)
