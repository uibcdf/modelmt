"""Offline operations under review. These signatures may change."""

from .. import technologies
from .alphafold_deposit import AlphaFoldDeposit, open_alphafold_deposit
from .assessment import Assessment, SiteMatch, assess
from .assets import (
    AssetCheck,
    AssetFile,
    AssetFileCheck,
    AssetRegistry,
    ModelAssets,
    open_asset_registry,
)
from .assistance import TechnologyHelp, assist, list_technologies
from .catalogue import (
    ProfileCapabilities,
    get_capabilities,
    get_profile,
    list_profiles,
    verify_assets,
)
from .prediction import Candidate, ConfidenceField, Outcome, Prediction, open_prediction
from .profiles import ModelProfile
from .providers import ProviderInspection, inspect_provider
from .report_guides import ReportGuide, list_report_guides
from .reports import (
    ReportAttempt,
    ReportOutput,
    ReportSummary,
    ReviewReport,
    example_report,
    open_report,
)
from .requests import (
    AssetSelection,
    CheckedRequest,
    ModelRequest,
    RequestResolution,
    check_request,
)

__all__ = [
    "AlphaFoldDeposit",
    "Assessment",
    "AssetCheck",
    "AssetFile",
    "AssetFileCheck",
    "AssetRegistry",
    "AssetSelection",
    "Candidate",
    "CheckedRequest",
    "ConfidenceField",
    "ModelAssets",
    "ModelProfile",
    "ModelRequest",
    "Outcome",
    "Prediction",
    "ProfileCapabilities",
    "ProviderInspection",
    "ReportAttempt",
    "ReportGuide",
    "ReportOutput",
    "ReportSummary",
    "RequestResolution",
    "ReviewReport",
    "SiteMatch",
    "TechnologyHelp",
    "assess",
    "assist",
    "check_request",
    "example_report",
    "get_capabilities",
    "get_profile",
    "inspect_provider",
    "list_profiles",
    "list_report_guides",
    "list_technologies",
    "open_alphafold_deposit",
    "open_asset_registry",
    "open_prediction",
    "open_report",
    "verify_assets",
    *technologies.__all__,
]


def __getattr__(name):
    """Share the same technology modules as the package shortcuts."""
    if name in technologies.__all__:
        return getattr(technologies, name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def __dir__():
    return sorted(set(globals()) | set(__all__))
