"""Reviewed descriptions. A profile revision is independent of local state."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True, kw_only=True)
class ModelProfile:
    """One model label, task, representation and access route.

    A reader names the operation that handled saved data. Distribution and
    reviewed_version describe producer software only where it is known.
    Outputs describe the scope of the profile, including optional fields.
    """

    profile_id: str
    revision: int
    model: str
    family: str
    task: str
    representation: str
    route: str
    outputs: tuple[str, ...]
    asset_roles: tuple[str, ...]
    evidence: str
    source: str
    limitations: tuple[str, ...]
    variant: str | None = None
    model_revision: str | None = None
    distribution: str | None = None
    reviewed_version: str | None = None
    reader: str | None = None
    reader_dependency: str | None = None
    format: str | None = None
    owner: str = "modelmt"
    reviewed_on: str = "2026-12-27"

    @property
    def ref(self) -> str:
        """Return the exact catalogue reference to retain across processes."""
        return f"{self.owner}/{self.profile_id}@{self.revision}"


_GUIDE = (
    "https://git.uibcdf.org/MolI/modelmt/src/commit/"
    "e79e1dec40e6a4b18a96c62d8fd391defb55014b/devguide/"
)
_EVIDENCE = _GUIDE + "evidence/"


def _boltz_python(profile_id, distribution, version, evidence, section):
    return ModelProfile(
        profile_id=profile_id,
        revision=1,
        model="Boltz-2",
        family="Boltz",
        task="structure_prediction",
        representation="protein_sequence",
        route="local_python",
        outputs=("coordinates", "ptm", "plddt", "pae"),
        asset_roles=("model_weights",),
        distribution=distribution,
        reviewed_version=version,
        evidence=evidence,
        source=_EVIDENCE + "boltz_python.md#" + section,
        limitations=(
            "Software inspection only. ModelMT has no prediction adapter.",
            "No weights, outputs or scientific performance were verified.",
        ),
    )


PROFILES = (
    ModelProfile(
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
        source=_GUIDE + "offline.md#reproduce-the-controls",
        limitations=(
            "Single-chain synthetic archive read through MolSysMT.",
            "Confidence fields may be absent. The producer is unknown.",
        ),
    ),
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
    ModelProfile(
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
        source=_EVIDENCE + "model_cases.md#reading-the-structural-records",
        limitations=(
            "Evidence covers deposited entry AF-P52270-F1 revision 6 only.",
            "The pipeline label leaves the producing software and checkpoint unknown.",
        ),
    ),
    ModelProfile(
        profile_id="admet-ai-profile",
        revision=1,
        model="ADMET-AI",
        family="ADMET-AI",
        task="property_prediction",
        representation="small_molecule",
        route="saved_result",
        outputs=("native_predictions", "findings"),
        asset_roles=("saved_profile", "profile_sha256"),
        reader="viablemt.load_profile",
        format="ViableMT profile",
        distribution="admet-ai",
        reviewed_version="2.0.1",
        evidence="retained_readback",
        source=_EVIDENCE + "model_cases.md#reading-outputs-without-coordinates",
        limitations=(
            "Eight stored profiles from two executions share four native IDs.",
            "ViableMT interprets the findings. Predictive validity remains untested.",
        ),
    ),
)
