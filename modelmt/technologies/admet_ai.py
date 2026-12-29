"""Describe the ADMET-AI evidence read by ViableMT."""

from ._base import EVIDENCE, ModelProfile, Technology

_entry = Technology(
    profiles=(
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
            source=EVIDENCE + "model_cases.md#reading-outputs-without-coordinates",
            limitations=(
                "Eight stored profiles from two executions share four native IDs.",
                "ViableMT interprets the findings. Predictive validity remains untested.",
            ),
        ),
    )
)

info = _entry.info
capabilities = _entry.capabilities

__all__ = ["info", "capabilities"]
