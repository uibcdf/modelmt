"""Receive the pinned AF-P52270-F1 deposit using only public package operations."""

import json
import os
from math import fsum
from pathlib import Path

if __package__:
    from .offline_support import ALL_ENGINES, pin, watch_offline
else:
    from offline_support import ALL_ENGINES, pin, watch_offline

METHOD = "modelmt.mapped-distance-agreement@1"


def _check_pae(block, raw, digest):
    """Compare both labelled axes and every cell to the original JSON in Å."""
    import numpy as np
    import pyunitwizard as puw

    axes = ["aligned_on", "predicted_position"]
    if (
        block["status"] != "acquired"
        or block["orientation"] != axes
        or block["source"]["sha256"] != digest
    ):
        raise ValueError("Unexpected PAE evidence")
    expected = [("A", i, i) for i in range(1, 252)]
    for axis in axes:
        labels = [
            (row["chain_id"], row["position"], row["reference_position"])
            for row in block[axis]
        ]
        if labels != expected:
            raise ValueError(f"Unexpected PAE axis {axis}")
    values = puw.get_value(block["value"], to_unit="angstrom")
    if values.shape != (251, 251) or not np.array_equal(values, raw):
        raise ValueError("PAE differs from the directed source matrix")
    return {
        "axes": axes,
        "unit": "angstrom",
        "cells_checked": values.size,
        "A1_to_A5": float(values[0, 4]),
        "A5_to_A1": float(values[4, 0]),
    }


def _sites(system, chain, start):
    """Match the original one-based labels before selecting shared positions."""
    import molsysmt as msm
    import pyunitwizard as puw

    atoms = msm.select(system, selection=f'atom_name=="CA" and chain_id=="{chain}"')
    labels = msm.get(
        system,
        element="atom",
        selection=atoms,
        chain_id=True,
        atom_name=True,
        group_id=True,
        group_name=True,
        output_type="dictionary",
    )
    if (
        set(labels["chain_id"]) != {chain}
        or set(labels["atom_name"]) != {"CA"}
        or list(map(int, labels["group_id"])) != list(range(start, 252))
    ):
        raise ValueError(f"Unexpected Cα labels on chain {chain}")
    xyz = puw.get_value(msm.get(system, coordinates=True), to_unit="angstrom")
    return {
        int(position): (name, int(atom), xyz[0, atom])
        for position, name, atom in zip(
            labels["group_id"], labels["group_name"], atoms, strict=True
        )
        if int(position) >= 4
    }


def _verify(result, model_id, reference_id, model, reference, positions):
    """Check the returned evidence against positions in the two source systems."""
    import numpy as np

    if (
        (result.model_id, result.reference_id) != (model_id, reference_id)
        or result.method != METHOD
        or result.unit != "angstrom"
        or result.radius != 15
        or result.thresholds != (0.5, 1, 2, 4)
    ):
        raise ValueError("Unexpected assessment identity or method")
    if (
        sorted(positions) != sorted(model)
        or model.keys() != reference.keys()
        or [s.site_id for s in result.mapping] != [str(p) for p in positions]
    ):
        raise ValueError("Incomplete or reordered positions")
    for position, site in zip(positions, result.mapping, strict=True):
        name, atom, _ = model[position]
        other, target, _ = reference[position]
        region = "left" if position < 128 else "right"
        if name != other or (site.model_atom, site.reference_atom, site.region) != (
            atom,
            target,
            region,
        ):
            raise ValueError(f"Incorrect site correspondence at {position}")

    # Independent oracle for this small fixture. Use the original coordinates,
    # without calling the distance implementation used by ModelMT.
    def distances(sites):
        xyz = np.array([sites[p][2] for p in positions])
        return np.linalg.norm(xyz[:, None] - xyz[None, :], axis=2)

    observed, expected = distances(model), distances(reference)
    eligible = (expected < 15) & ~np.eye(len(positions), dtype=bool)
    first, second = np.nonzero(np.triu(eligible, 1))
    errors = abs(observed - expected)
    hits = sum((errors < cutoff) & eligible for cutoff in (0.5, 1, 2, 4))
    pairs = sorted(result.pairs, key=lambda pair: (pair.first, pair.second))
    for pair, i, j in zip(pairs, first, second, strict=True):
        if (pair.first, pair.second, pair.hits, pair.unit) != (
            i,
            j,
            hits[i, j],
            "angstrom",
        ):
            raise ValueError("Incorrect pair association or threshold count")
    for values, source in (
        ([p.model_distance for p in pairs], observed),
        ([p.reference_distance for p in pairs], expected),
    ):
        np.testing.assert_allclose(values, source[first, second], rtol=0, atol=1e-9)

    def check_score(summary, counts):
        score = 25 * int(counts.sum()) / counts.size if counts.size else None
        if summary.n_pairs != counts.size or summary.score != score:
            raise ValueError(
                f"Incorrect denominator or score for {reference_id}. "
                f"Expected {counts.size} pairs and {score}, got {summary}"
            )

    for row, counts, mask in zip(result.local, hits, eligible, strict=True):
        check_score(row, counts[mask])
    left = np.array(positions) < 128
    within = left[first] == left[second]
    check_score(result.within, hits[first, second][within])
    check_score(result.between, hits[first, second][~within])
    return dict(zip(positions, (s.score for s in result.local), strict=True))


def receive(root):
    """Review one authorized capture and return a small, location-free summary."""
    cif = pin(root / "AF-P52270-F1-model_v6.cif")
    pae = pin(root / "AF-P52270-F1-predicted_aligned_error_v6.json")
    metadata = pin(root / "AF-P52270-F1-prediction-api.json")

    import molsysmt as msm
    import sabueso as sab

    import modelmt.experimental as mmt

    profile = mmt.get_profile(
        "modelmt/alphafold-db@1",
        task="structure_prediction",
        representation="single_chain_structure",
        route="saved_result",
        output="pae",
    )
    crystal = pin(Path(msm.systems["TcTIM"]["1tcd.pdb"]))
    (entry,) = [
        row
        for row in json.loads(metadata["path"].read_bytes())
        if row["entryId"] == "AF-P52270-F1"
    ]
    if (
        profile.reader != "sabueso.get_prediction_confidence"
        or profile.model != entry["toolUsed"]
        or entry["latestVersion"] != 6
        or entry["uniprotAccession"] != "P52270"
        or (entry["sequenceStart"], entry["sequenceEnd"]) != (1, 251)
    ):
        raise ValueError("Unexpected profile or deposited entry")
    tile = sab.get_prediction_confidence(
        {
            "provider": "AlphaFold DB",
            "model_id": entry["entryId"],
            "accession": entry["uniprotAccession"],
            "version": entry["latestVersion"],
            "artifacts": {"coordinates": cif, "pae": pae},
        }
    )
    claims = {
        "entry": entry["globalMetricValue"],
        "modelcif": tile.fields["global_confidence"]["value"]["mean_plddt"],
    }
    if claims != {"entry": 97.31, "modelcif": 97.32}:
        raise ValueError("Unexpected global pLDDT claims")
    (raw,) = json.loads(pae["path"].read_bytes())
    checked = _check_pae(
        tile.pae(pae["path"], ("A", "A")), raw["predicted_aligned_error"], pae["sha256"]
    )
    prediction, observation = (
        msm.convert(
            str(file["path"]), to_form="molsysmt.MolSys", get_missing_bonds=False
        )
        for file in (cif, crystal)
    )
    model_id = f"{entry['entryId']} v{entry['latestVersion']}"
    model = _sites(prediction, "A", 1)
    scores, copies = {}, {}
    for chain, start in (("A", 4), ("B", 3)):
        reference = _sites(observation, chain, start)
        reference_id = "1TCD " + chain
        order = sorted(model, reverse=chain == "B")
        mapping = [
            mmt.SiteMatch(
                str(p), model[p][1], reference[p][1], "left" if p < 128 else "right"
            )
            for p in order
        ]
        result = mmt.assess(
            prediction,
            model_id=model_id,
            reference=observation,
            reference_id=reference_id,
            mapping=mapping,
        )
        scores[chain] = _verify(result, model_id, reference_id, model, reference, order)
        copies[chain] = {
            "reference": result.reference_id,
            "pairs": len(result.pairs),
            "mean_percent": fsum(scores[chain].values()) / len(model),
            "within_pairs": result.within.n_pairs,
            "within_percent": result.within.score,
            "between_pairs": result.between.n_pairs,
            "between_percent": result.between.score,
        }
    return {
        "profile": profile.ref,
        "model": model_id,
        "pipeline": entry["toolUsed"],
        "sha256": {
            item["path"].name: item["sha256"] for item in (cif, pae, metadata, crystal)
        },
        "global_plddt": claims,
        "pae": checked,
        "method": METHOD,
        "sites": len(model),
        "copies": copies,
        "difference_over_five_points": [
            p for p in model if abs(scores["A"][p] - scores["B"][p]) > 5
        ],
    }


if __name__ == "__main__":
    attempts = watch_offline(ALL_ENGINES)
    if not os.environ.get("MODELMT_SAMPLE"):
        raise SystemExit("Set MODELMT_SAMPLE to the pinned Sabueso capture.")
    import pyunitwizard as puw

    with puw.context(standard_units=["picometer", "fs"]):
        report = receive(Path(os.environ["MODELMT_SAMPLE"]))
    if attempts:
        raise SystemExit(f"Blocked offline attempts: {attempts}")
    print(json.dumps(report, allow_nan=False, sort_keys=True))
