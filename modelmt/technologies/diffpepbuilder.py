"""Read and explain ModelMT reviews labelled DiffPepBuilder."""

from ._base import ReportGuide, Technology

_entry = Technology(
    guide=ReportGuide(
        "DiffPepBuilder",
        "method",
        ("structure",),
        "Several structures can describe one proposal. The report only identifies "
        "the structures and their mappings. It does not verify coordinates.",
        "f049bb1aa7eaa706f00023021b6353eef320a79100d2091cc0eb1c9f115fc76c",
    ),
)

info = _entry.info
capabilities = _entry.capabilities
example = _entry.example
open_report = _entry.open_report
explain = _entry.explain

__all__ = ["info", "capabilities", "example", "open_report", "explain"]
