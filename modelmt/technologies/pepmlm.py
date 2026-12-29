"""Read and explain ModelMT reviews labelled PepMLM."""

from ._base import ReportGuide, Technology

_entry = Technology(
    guide=ReportGuide(
        "PepMLM",
        "model",
        ("score",),
        "Each score belongs to one proposal. Check which component reported it.",
        "fe8841d5c3afd852744a22091e151adc21b675f2b36937c9b4624b5d4f54f9c3",
    ),
)

info = _entry.info
capabilities = _entry.capabilities
example = _entry.example
open_report = _entry.open_report
explain = _entry.explain

__all__ = ["info", "capabilities", "example", "open_report", "explain"]
