"""Read and explain ModelMT reviews labelled PepPrCLIP."""

from ._base import ReportGuide, Technology

_entry = Technology(
    guide=ReportGuide(
        "PepPrCLIP",
        "workflow",
        ("rank",),
        "A position only has meaning within the named collection and revision. "
        "It gives no probability of success.",
        "30399b02b4cf3ef31051c919d2682cdd16d55e83e8d1f9f1f652f4bf0063a860",
    ),
)

info = _entry.info
capabilities = _entry.capabilities
example = _entry.example
open_report = _entry.open_report
explain = _entry.explain

__all__ = ["info", "capabilities", "example", "open_report", "explain"]
