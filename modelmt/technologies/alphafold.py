"""Reopen the reviewed AlphaFold DB deposit through Sabueso."""

from ._base import EVIDENCE, ModelProfile, Technology

_DEPOSIT = ModelProfile(
    profile_id="alphafold-db",
    revision=1,
    model="AlphaFold Monomer v2.0 pipeline",
    family="AlphaFold",
    variant="Monomer",
    task="structure_prediction",
    representation="single_chain_structure",
    route="saved_result",
    outputs=("global_confidence", "pae"),
    asset_roles=("modelcif", "pae_json", "entry_metadata"),
    reader="sabueso.get_prediction_confidence",
    format="AlphaFold DB",
    evidence="deposited_readback",
    source=EVIDENCE + "model_cases.md#reading-the-structural-records",
    limitations=(
        "Evidence covers deposited entry AF-P52270-F1 revision 6 only.",
        "The pipeline label leaves the producing software and checkpoint unknown.",
    ),
)

_entry = Technology(
    profiles=(_DEPOSIT,),
    saved_operation="open_alphafold_deposit",
)

info = _entry.info
capabilities = _entry.capabilities


def open_deposit(root, *, skip_digestion=False):
    """Verify the three local originals for AF-P52270-F1 v6 and explain their evidence."""
    from ..experimental import open_alphafold_deposit

    return open_alphafold_deposit(root, skip_digestion=skip_digestion)


__all__ = ["info", "capabilities", "open_deposit"]
