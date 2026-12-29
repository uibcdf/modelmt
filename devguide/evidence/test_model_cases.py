"""Offline receiving cases. The AlphaFold DB control lives in test_reference.py."""

import json
import os
import runpy
import sys
from hashlib import sha256
from itertools import chain
from pathlib import Path

import numpy as np
import pytest


def _source(variable):
    folder = os.environ.get(variable)
    if not folder:
        pytest.skip(f"Set {variable} for this offline case")
    return Path(folder).resolve(strict=True)


def _verified(path, expected):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != expected:
        raise ValueError(f"Input mismatch for {path.name}")
    return raw


def _example_inputs(tmp_path, *, empty=False):
    """Write the invented source files before the archive step."""
    target = tmp_path / "target.txt"
    target.write_bytes(b"GG")
    files = tmp_path / "files"
    files.mkdir()
    cif = _verified(
        Path(__file__).with_name("synthetic.cif"),
        "31f6e802b79acb9d73ed2c3d29c6a3b8443e531701425fdcbd922499dc5602e9",
    )
    # Slot 0 is missing. Slots 1 and 2 share coordinates. Slot 3 has invalid pTM.
    for slot, score in [] if empty else [(1, 0.0), (2, 0.65), (3, 1.5)]:
        stem = f"example_model_{slot}"
        (files / f"{stem}.cif").write_bytes(cif)
        (files / f"confidence_{stem}.json").write_text(json.dumps({"ptm": score}))
        np.savez(files / f"plddt_{stem}.npz", plddt=[0.4, 0.8])
    if not empty:
        np.savez(files / "pae_example_model_2.npz", pae=[[0, 3], [7, 0]])
    return target, files


def _archive_inputs(tmp_path, monkeypatch, target, files):
    """Stage one copy through the documented MolSysMT archive command."""
    source = _source("MODELMT_MOLSYSMT")
    script = source / "devtools/scripts/archive_structure_prediction.py"
    _verified(
        script, "7c818c974478660ed7ff01406b5bb9c3370f5832a22592875b8ed7df04a06322"
    )
    archive = tmp_path / "archive"
    args = [str(script), str(target), str(files), str(archive)]
    with monkeypatch.context() as patch:
        patch.setattr(
            sys, "argv", [*args, "--record-id", "example", "--n-candidates", "4"]
        )
        runpy.run_path(str(script), run_name="__main__")

    original = archive / "manifest.json"
    pin = sha256(original.read_bytes()).hexdigest()
    manifest = archive.rename(tmp_path / "moved") / original.name
    return manifest, pin


def _stage_archive(tmp_path, monkeypatch, *, empty=False):
    target, files = _example_inputs(tmp_path, empty=empty)
    return _archive_inputs(tmp_path, monkeypatch, target, files)


def test_boltz_archive_associations(tmp_path, monkeypatch):
    manifest, pin = _stage_archive(tmp_path, monkeypatch)
    import molsysmt as msm
    from smonitor.integrations.diagnostic import FormatError

    saved = msm.build.load_structure_prediction(
        manifest, manifest_sha256=pin, return_report=True
    )
    report = saved["report"]
    assert report["schema"] == "molsysmt.structure_prediction@1"
    assert report["engine"] == "Boltz-2" and report["provenance"] is None
    rows = sorted(report["candidates"], key=lambda r: r["requested_rank"])
    assert len({r["candidate_id"] for r in rows}) == 4
    assert [r["status"] for r in rows] == ["missing", "valid", "valid", "invalid"]
    assert [r["output_index"] for r in rows] == [None, 0, 1, None]
    assert rows[0]["reasons"] == ["missing_mmcif"]
    assert rows[3]["reasons"] == ["invalid_ptm"]
    assert len(saved["candidates"]) == len(saved["confidence"]) == 2
    assert (
        rows[1]["artifacts"]["mmcif"]["sha256"]
        == rows[2]["artifacts"]["mmcif"]["sha256"]
    )
    selected = [rows[i] for i in (2, 1, 2)]
    fields = [saved["confidence"][r["output_index"]] for r in selected]
    assert [f["ptm"] for f in fields] == [0.65, 0.0, 0.65]
    assert fields[1]["pae"] is None
    assert rows[1]["unavailable_confidence"] == ["pae"]
    pae = msm.pyunitwizard.get_value(fields[0]["pae"], to_unit="angstrom")
    np.testing.assert_array_equal(pae, [[0, 3], [7, 0]])
    for row in selected:
        assert row["token_to_position"] == row["position_to_group_index"] == [0, 1]
        model = saved["candidates"][row["output_index"]]
        assert list(msm.get(model, element="group", group_id=True)) == ["21", "23"]

    # Exchange a valid file for another of the same role after sealing.
    first = manifest.parent / "confidence_example_model_1.json"
    second = manifest.parent / "confidence_example_model_2.json"
    first.write_bytes(second.read_bytes())
    with pytest.raises(FormatError, match="changed_or_missing_confidence"):
        msm.build.load_structure_prediction(
            manifest, manifest_sha256=pin, return_report=True
        )


def test_esm2_question_with_invented_layers():
    """A pooled value can hide a layer substitution or an exchanged position."""
    data = json.loads(Path(__file__).with_name("representation.json").read_bytes())
    assert data["requested_positions"] == [0, 1, 2]
    assert data["tokens"][0] == {"token": 0, "position": None, "role": "special"}
    positions = {
        t["position"]: t["token"] for t in data["tokens"] if t["role"] == "residue"
    }
    assert positions == {0: 1, 1: 2}
    missing = set(data["requested_positions"]) - positions.keys()
    assert missing == {2}
    assert data["omissions"] == [{"position": 2, "reason": "truncated"}]
    values = np.asarray(data["layers"]["L"])
    other = np.asarray(data["layers"]["M"])
    indices = [positions[p] for p in sorted(positions)]
    np.testing.assert_array_equal(values[indices], [[2, 0], [4, 2]])
    np.testing.assert_array_equal(values[indices].mean(axis=0), [3, 1])
    np.testing.assert_allclose(values.mean(axis=0), [5, 11 / 3])
    np.testing.assert_array_equal(other[indices].mean(axis=0), [3, 1])
    assert not np.array_equal(values[positions[0]], other[positions[0]])


def _check_admet_profile(profile, device, witness, endpoints):
    (report,) = profile.provider_reports
    payload = report.payload
    provider = payload["provider"]
    inputs = payload["input"]
    assert (provider["distribution"], provider["version"]) == ("admet-ai", "2.0.1")
    assert len({item["sha256"] for item in provider["models"]}) == 10
    assert profile.candidate.id == inputs["candidate_id"] == witness["candidate_id"]
    assert profile.id == profile.candidate.id + ":admet-ai"
    assert payload["batch"] == witness["batch"]
    assert (
        payload["parameters"]["device"]
        == dict(profile.configuration)["device"]
        == device
    )
    assert payload["scientific_status"] == "experimental_unqualified"
    raw = payload["raw_predictions"]
    tasks = list(chain.from_iterable(payload["checkpoint_task_order"]))
    assert len(raw) == len(tasks) == 41
    assert raw.keys() == set(tasks) == {t["id"] for t in provider["tasks"]}
    assert len(profile.findings) == len(endpoints) == 8
    assert {f.id for f in profile.findings} == set(report.finding_ids)
    assert {f.endpoint.id for f in profile.findings} == endpoints.keys()
    for finding in profile.findings:
        assert finding.endpoint == endpoints[finding.endpoint.id]
        assert finding.representation_id == inputs["representation_id"]
        assert finding.value == raw[finding.endpoint.id.removeprefix("admet_ai:")]
    return payload


def test_admet_saved_batches(tmp_path):
    """Reopen both sets of four retained ViableMT profiles in a different order."""
    source = _source("MODELMT_VIABLEMT")
    receipt = source / "devguide/evidence/m6-admetai-batch-2026-12-03.json"
    data = json.loads(
        _verified(
            receipt, "85de0e89cfef469dec966efbaf493261e12ff8d1b506bba4677f80425c1c4341"
        )
    )
    pins = data["fresh_process_readback"]["byte_identical_profiles"]
    import viablemt as vmt

    endpoints = {e.id: e for e in vmt.get_admet_endpoints()}
    profiles = {}
    by_input = {}
    for device in ("cpu", "cuda"):
        folder = source / f"build/m6-batch-receiving/{device}-final/output"
        records = data["attempts"][f"{device}-final"]["measurements"]["comparisons"]
        by_file = {r["profile"]: r for r in records if r["batch"] is not None}
        assert len(by_file) == 4
        # These two occurrences share an input representation, but not a receipt.
        with pytest.raises(ValueError, match="Input mismatch"):
            _verified(folder / "batch-1.json", pins[f"{device}/batch-0.json"])
        for i in (3, 1, 0, 2):
            name = f"batch-{i}.json"
            digest = pins[f"{device}/{name}"]
            original = _verified(folder / name, digest)
            profile = vmt.load_profile(folder / name)
            payload = _check_admet_profile(profile, device, by_file[name], endpoints)
            stage = tmp_path / f"{device}-{name}"
            vmt.save_profile(profile, stage)
            assert stage.read_bytes() == original
            profiles[digest] = profile.id
            batch = payload["batch"]
            assert (batch["input_index"], batch["chunk_index"], batch["row_index"]) == (
                i,
                i // 3,
                i % 3,
            )
            by_input[device, batch["input_index"]] = payload

    assert len(profiles) == 8 and len(set(profiles.values())) == 4
    assert len({p["batch"]["input_manifest_sha256"] for p in by_input.values()}) == 1
    # A profile ID, an input manifest or a molecule alone would lose observations.
    for device in ("cpu", "cuda"):
        inputs = [by_input[device, i]["input"] for i in range(4)]
        assert len({item["candidate_id"] for item in inputs}) == 4
        assert len({item["submitted_smiles"] for item in inputs}) == 3
        assert inputs[0]["submitted_smiles"] == inputs[1]["submitted_smiles"]
        a, b = (by_input[device, i]["raw_predictions"] for i in (0, 1))
        assert sum(a[k] != b[k] for k in a) == {"cpu": 0, "cuda": 5}[device]

    differences = []
    for i in range(4):
        cpu, cuda = by_input["cpu", i], by_input["cuda", i]
        assert cpu["provider"] == cuda["provider"]
        assert cpu["input"] == cuda["input"]
        left, right = cpu["raw_predictions"], cuda["raw_predictions"]
        differences.extend(abs(left[k] - right[k]) for k in left)
    assert len(differences) == 164
    assert np.count_nonzero(differences) == 103
    assert max(differences) == 6.67572021484375e-06
