"""Inspect Boltz profiles and read pinned single-chain MolSysMT archives."""

from ._base import EVIDENCE, GUIDE, ModelProfile, Technology

_ARCHIVE = ModelProfile(
    profile_id="boltz-2-archive",
    revision=1,
    model="Boltz-2",
    family="Boltz",
    task="structure_prediction",
    representation="single_chain_structure",
    route="saved_result",
    outputs=("coordinates", "ptm", "plddt", "pae"),
    asset_roles=("manifest", "manifest_sha256", "archive_payloads"),
    reader="modelmt.experimental.open_prediction",
    reader_dependency="molsysmt",
    format="molsysmt.structure_prediction@1",
    evidence="synthetic_readback",
    source=GUIDE + "offline.md#reproduce-the-controls",
    limitations=(
        "Single-chain synthetic archive read through MolSysMT.",
        "Confidence fields may be absent. The producer is unknown.",
    ),
)


def _boltz_python(profile_id, distribution, version, evidence, section):
    return ModelProfile(
        profile_id=profile_id,
        revision=1,
        model=_ARCHIVE.model,
        family=_ARCHIVE.family,
        task="structure_prediction",
        representation="protein_sequence",
        route="local_python",
        outputs=("coordinates", "ptm", "plddt", "pae"),
        asset_roles=("model_weights",),
        distribution=distribution,
        reviewed_version=version,
        evidence=evidence,
        source=EVIDENCE + "boltz_python.md#" + section,
        limitations=(
            "Software inspection only. ModelMT has no prediction adapter.",
            "No weights, outputs or scientific performance were verified.",
        ),
    )


_entry = Technology(
    profiles=(
        _ARCHIVE,
        _boltz_python(
            "boltz-2-original",
            "boltz",
            "2.2.1",
            "wheel_metadata",
            "distribution-inspection",
        ),
        _boltz_python(
            "boltz-2-community",
            "boltz-community",
            "2.16.2",
            "cpu_imports",
            "isolated-cpu-checks",
        ),
    ),
    provider=("boltz", ("__init__.py", "main.py")),
    saved_operation="open_prediction",
)

info = _entry.info
capabilities = _entry.capabilities


def open_prediction(
    manifest, *, manifest_sha256, return_recorda=False, skip_digestion=False
):
    """Use the shared reader for a pinned Boltz-2 archive and its optional record."""
    from ..experimental import open_prediction as read

    return read(
        manifest,
        manifest_sha256=manifest_sha256,
        return_recorda=return_recorda,
        skip_digestion=skip_digestion,
    )


__all__ = ["info", "capabilities", "open_prediction"]
