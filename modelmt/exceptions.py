"""Diagnostics raised by the experimental operations."""

from smonitor.integrations import CatalogException, context_extra

from ._private.smonitor import CATALOG, META
from ._private.smonitor.catalog import REASONS


class EvidenceError(CatalogException, ValueError):
    """A request or a reader response cannot be interpreted safely."""

    catalog_key = "EvidenceError"

    def __init__(self, message=None, *, rule="reader"):
        self.rule = rule
        super().__init__(
            message,
            catalog=CATALOG,
            meta=META,
            extra=context_extra(
                provider="modelmt",
                operation="validate",
                extra={"rule": rule, "reason": REASONS[rule]},
            ),
        )


class ProfileLookupError(CatalogException, LookupError):
    """An exact catalogue profile could not be selected."""

    catalog_key = "ProfileLookupError"

    def __init__(
        self, message=None, *, rule="unknown_profile", alternatives=(), mismatches=()
    ):
        self.rule = rule
        self.alternatives = tuple(alternatives)
        self.mismatches = tuple(mismatches)
        choices = ""
        if self.alternatives:
            choices = " Choices include " + ", ".join(self.alternatives) + "."
        if self.mismatches:
            choices += " Check " + ", ".join(self.mismatches) + "."
        super().__init__(
            message,
            catalog=CATALOG,
            meta=META,
            extra=context_extra(
                provider="modelmt",
                operation="get_profile",
                extra={"rule": rule, "reason": REASONS[rule], "choices": choices},
            ),
        )


class MissingReaderError(CatalogException, ImportError):
    """The selected operation needs an unavailable optional reader capability."""

    catalog_key = "MissingReaderError"

    def __init__(
        self,
        message=None,
        *,
        library="molsysmt",
        caller=None,
        operation="molecular tools",
    ):
        super().__init__(
            message,
            catalog=CATALOG,
            meta=META,
            extra=context_extra(
                provider="modelmt",
                operation=operation,
                extra={"library": library, "caller": caller},
            ),
        )
