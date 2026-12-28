"""Example consumer of a candidate reference in a MolSysMT archive import."""


def inspect_archived_sample(prediction, reference):
    """Resolve a sender's (result_id, candidate_id) in one verified import."""
    result_id, key = reference
    if prediction.result_id != result_id:
        raise ValueError("Unexpected result")
    candidate = prediction.candidates[key]
    rows = prediction.report["candidates"]
    (row,) = (item for item in rows if item["candidate_id"] == key)
    return {
        "reference": reference,
        "rank": candidate.source_rank,
        "output_index": candidate.output_index,
        "artifacts": row["artifacts"],
        "ptm": prediction.get_confidence(candidate_id=key, metric="ptm"),
        "pae": prediction.get_confidence(candidate_id=key, metric="pae"),
    }
