"""Read and explain ModelMT reviews labelled BindCraft."""

from ._base import ReportGuide, Technology

_entry = Technology(
    guide=ReportGuide(
        "BindCraft",
        "workflow",
        ("structure", "score"),
        "Each output has its own source. A shared proposal does not establish "
        "which structure a score describes.",
        "ed32e2957bb9a136e98c3cac7ce90eeea45a1bf42563269f67f2a146371e5561",
    ),
)

info = _entry.info
capabilities = _entry.capabilities
example = _entry.example
open_report = _entry.open_report
explain = _entry.explain

__all__ = ["info", "capabilities", "example", "open_report", "explain"]
