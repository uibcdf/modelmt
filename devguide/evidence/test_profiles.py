"""Exercise the experimental package against the independent evidence controls."""

import json
import shutil
from dataclasses import replace
from hashlib import sha256
from pathlib import Path
from unittest.mock import Mock

import numpy as np
import pytest
from offline_support import PINS, pin
from receive_sample import SourceSample, audit_archived_sample, inspect_archived_sample
from test_model_cases import _archive_inputs, _example_inputs, _source, _stage_archive
from test_reference import _axis, _changed_copy, _coordinates


def test_modelmt_receives_deposit(tmp_path):
    """Use the study receipt, original JSON and observations independently of ModelMT."""
    root = _source("MODELMT_SAMPLE")
    import pyunitwizard as puw
    import sabueso

    import modelmt.experimental as mmt
    from modelmt.exceptions import EvidenceError

    expected = {name: digest for name, digest in PINS.items() if name.startswith("AF-")}
    for name in expected:
        shutil.copyfile(pin(root / name)["path"], tmp_path / name)
    with puw.context(standard_units=["picometer", "fs"]):
        saved = mmt.alphafold.open_deposit(str(root))
        copy = mmt.open_alphafold_deposit(tmp_path)
        receipt = saved.to_dict()
        assert receipt == copy.to_dict()
        assert receipt["sha256"] == expected
        assert receipt["profile"] == "modelmt/alphafold-db@1"
        assert receipt["reader"] == "sabueso.get_prediction_confidence"
        assert receipt["reader_version"] == sabueso.__version__
        assert receipt["result_id"] == (
            "modelmt.alphafold-db@1:sha256:"
            "f1ee95c1252609c1f2323b0ca59c2cd7366d22887ecaa4ce3b595a4a7a33bd87"
        )
        assert (saved.entry_id, saved.revision) == ("AF-P52270-F1", 6)
        assert (saved.accession, saved.sequence_start, saved.sequence_end) == (
            "P52270",
            1,
            251,
        )
        assert saved.pipeline == "AlphaFold Monomer v2.0 pipeline"
        assert receipt["checkpoint"] is None
        assert receipt["global_plddt"] == {"entry": 97.31, "modelcif": 97.32}
        assert receipt["plddt_disagrees"] is True
        assert receipt["pae"] == {
            "axes": ["aligned_on", "predicted_position"],
            "chain": "A",
            "shape": [251, 251],
            "unit": "angstrom",
        }
        encoded = json.dumps(receipt, allow_nan=False)
        assert str(root) not in encoded and str(tmp_path) not in encoded
        assert all(
            term in saved.explain() for term in ("97.31", "97.32", "differ", "unknown")
        )
        (raw,) = json.loads(
            (tmp_path / "AF-P52270-F1-predicted_aligned_error_v6.json").read_bytes()
        )
        original = raw["predicted_aligned_error"]
        for record in (saved, copy):
            values = puw.get_value(record.get_pae(), to_unit="angstrom")
            np.testing.assert_array_equal(values, original)
            assert (values[0, 4], values[4, 0]) == (11, 6)
            values[0, 4] = 0
            assert puw.get_value(record.get_pae(), to_unit="angstrom")[0, 4] == 11
        receipt["sha256"].clear()
        receipt["pae"]["axes"].reverse()
        assert saved.to_dict() == copy.to_dict()
    for name in expected:
        path = tmp_path / name
        original_bytes = path.read_bytes()
        path.write_bytes(original_bytes[:-1] + bytes([original_bytes[-1] ^ 1]))
        with pytest.raises(EvidenceError) as error:
            mmt.alphafold.open_deposit(tmp_path)
        assert error.value.rule == "deposit_pin"
        assert any(name in note for note in error.value.__notes__)
        path.write_bytes(original_bytes)
    np.testing.assert_array_equal(
        puw.get_value(copy.get_pae(), to_unit="angstrom"), original
    )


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


def test_saved_reference_rejects_another_import(tmp_path, monkeypatch):
    manifest, digest = _stage_archive(tmp_path, monkeypatch)
    import molsysmt as msm
    import pyunitwizard as puw

    import modelmt.experimental as mmt

    reader = Mock(wraps=msm.build.load_structure_prediction)
    monkeypatch.setattr(msm.build, "load_structure_prediction", reader)
    original = mmt.open_prediction(manifest, manifest_sha256=digest)
    refs = [(original.result_id, original.outcomes[i].candidate_id) for i in (2, 1, 2)]
    assert len(set(refs)) == 2
    assert reader.call_count == 1

    moved = manifest.parent.rename(tmp_path / "relocated") / manifest.name
    received = mmt.open_prediction(moved, manifest_sha256=digest)
    samples = [inspect_archived_sample(received, ref) for ref in refs]
    assert [s["reference"] for s in samples] == refs
    assert [s["rank"] for s in samples] == [2, 1, 2]
    assert [s["output_index"] for s in samples] == [1, 0, 1]
    assert [s["ptm"].value for s in samples] == [0.65, 0, 0.65]
    assert samples[1]["pae"].status == "unavailable"
    assert samples[1]["pae"].value is None
    pae = samples[0]["pae"]
    assert pae.axes == ("alignment_token", "evaluated_token")
    np.testing.assert_array_equal(
        puw.get_value(pae.value, to_unit="angstrom"), [[0, 3], [7, 0]]
    )
    a, b = (s["artifacts"] for s in samples[:2])
    assert a["mmcif"]["sha256"] == b["mmcif"]["sha256"]
    assert a["confidence"]["sha256"] != b["confidence"]["sha256"]
    for artifacts, slot in ((a, 2), (b, 1)):
        payload = moved.parent / f"confidence_example_model_{slot}.json"
        assert (
            artifacts["confidence"]["sha256"]
            == sha256(payload.read_bytes()).hexdigest()
        )
    assert reader.call_count == 2

    # A second valid manifest retains the same local keys and scientific values.
    data = json.loads(moved.read_bytes())
    data["candidates"].reverse()
    moved.write_text(json.dumps(data))
    changed_digest = sha256(moved.read_bytes()).hexdigest()
    other = mmt.open_prediction(moved, manifest_sha256=changed_digest)
    assert other.result_id != received.result_id
    key = refs[0][1]
    current = inspect_archived_sample(other, (other.result_id, key))
    assert current["ptm"].value == samples[0]["ptm"].value
    assert current["artifacts"] == a
    monkeypatch.setattr(
        mmt.Prediction, "get_confidence", Mock(side_effect=AssertionError("stale read"))
    )
    with pytest.raises(ValueError, match="Unexpected result"):
        inspect_archived_sample(other, refs[0])
    assert reader.call_count == 3


def _source_sample(target, files, rank):
    """Keep the fixture's declared values and the actual pre-archive digests."""
    stem = f"example_model_{rank}"

    def digest(name):
        return sha256((files / name).read_bytes()).hexdigest()

    return SourceSample(
        record_id="example",
        input_sha256=sha256(target.read_bytes()).hexdigest(),
        sequence_sha256=sha256(b"GG").hexdigest(),
        rank=rank,
        mapping={
            "token_to_position": (0, 1),
            "position_to_group_index": (0, 1),
            "position_to_chain_index": (0, 0),
            "label_seq_id": ("1", "2"),
            "group_id": ("21", "23"),
            "chain_id": "A",
            "auth_asym_id": "A",
        },
        mmcif_sha256=digest(f"{stem}.cif"),
        confidence_sha256=digest(f"confidence_{stem}.json"),
        plddt_sha256=digest(f"plddt_{stem}.npz"),
        pae_sha256=digest(f"pae_{stem}.npz") if rank == 2 else None,
        ptm={1: 0.0, 2: 0.65}[rank],
        plddt=(0.4, 0.8),
        pae_angstrom=((0, 3), (7, 0)) if rank == 2 else None,
    )


def test_associations_before_archiving(tmp_path, monkeypatch):
    import modelmt.experimental as mmt

    target, files = _example_inputs(tmp_path)
    first, second = (_source_sample(target, files, rank) for rank in (1, 2))
    assert first.mmcif_sha256 == second.mmcif_sha256
    assert first.confidence_sha256 != second.confidence_sha256

    def receive(folder):
        manifest, pin = _archive_inputs(folder, monkeypatch, target, folder / "files")
        result = mmt.open_prediction(manifest, manifest_sha256=pin)
        assert [o.status for o in result.outcomes] == [
            "missing",
            "valid",
            "valid",
            "invalid",
        ]
        return result

    def audit(result, slot, expected):
        ref = (result.result_id, result.outcomes[slot].candidate_id)
        return audit_archived_sample(result, ref, expected)

    original = receive(tmp_path)
    assert audit(original, 1, first)["status"] == "consistent"
    assert audit(original, 2, second)["status"] == "consistent"
    assert audit(original, 2, None) == {
        "reference": (original.result_id, original.outcomes[2].candidate_id),
        "status": "unverified",
        "conflicts": (),
    }
    unexpected = replace(second, pae_sha256=None, pae_angstrom=None)
    assert audit(original, 2, unexpected)["conflicts"] == ("pae_sha256", "pae")
    missing = replace(
        first, pae_sha256=second.pae_sha256, pae_angstrom=second.pae_angstrom
    )
    assert audit(original, 1, missing)["conflicts"] == ("pae_sha256", "pae")
    assert audit(original, 2, replace(second, rank=1))["conflicts"] == ("rank",)
    wrong = replace(second, mapping={**second.mapping, "group_id": ("23", "21")})
    assert audit(original, 2, wrong)["conflicts"] == ("mapping",)
    # Isolate a file mismatch from a mismatch in the interpreted values.
    wrong = replace(first, confidence_sha256=second.confidence_sha256)
    assert audit(original, 1, wrong)["conflicts"] == ("confidence_sha256",)
    wrong = replace(second, pae_angstrom=((0, 7), (3, 0)))
    assert audit(original, 2, wrong)["conflicts"] == ("pae",)

    # Both modified deliveries get fresh, correct archive pins. The independent
    # records above must still reveal the changes that preceded the archive.
    swapped = shutil.copytree(files, tmp_path / "swapped" / "files")
    a, b = (swapped / f"confidence_example_model_{rank}.json" for rank in (1, 2))
    one, two = a.read_bytes(), b.read_bytes()
    a.write_bytes(two)
    b.write_bytes(one)
    exchanged = receive(swapped.parent)
    for slot, expected in ((1, first), (2, second)):
        check = audit(exchanged, slot, expected)
        assert check["status"] == "conflict"
        assert check["conflicts"] == ("confidence_sha256", "ptm")

    transposed = shutil.copytree(files, tmp_path / "transposed" / "files")
    np.savez(
        transposed / "pae_example_model_2.npz", pae=np.transpose(second.pae_angstrom)
    )
    reversed_axes = receive(transposed.parent)
    assert audit(reversed_axes, 1, first)["status"] == "consistent"
    check = audit(reversed_axes, 2, second)
    assert check["status"] == "conflict"
    assert check["conflicts"] == ("pae_sha256", "pae")
    assert len({x.result_id for x in (original, exchanged, reversed_axes)}) == 3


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
