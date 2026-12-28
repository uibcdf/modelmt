"""Agreement of explicitly matched sites within and between declared regions."""

from dataclasses import dataclass, field
from operator import index

import numpy as np
import pyunitwizard as puw
from argdigest import arg_digest
from depdigest import dep_digest
from smonitor import signal

from .._private.arguments import digest_id
from ..exceptions import EvidenceError

_RADIUS = 15.0
_THRESHOLDS = (0.5, 1.0, 2.0, 4.0)


@dataclass(frozen=True, slots=True)
class SiteMatch:
    """Caller-supplied correspondence. Atom indices start at zero in each MolSys."""

    site_id: str
    model_atom: int
    reference_atom: int
    region: str

    def __post_init__(self):
        digest_id(self.site_id)
        digest_id(self.region)
        for name in ("model_atom", "reference_atom"):
            value = getattr(self, name)
            if (
                not isinstance(value, (int, np.integer))
                or isinstance(value, bool)
                or value < 0
            ):
                raise EvidenceError(rule="atoms")
            object.__setattr__(self, name, index(value))


@dataclass(frozen=True, slots=True)
class Agreement:
    """Percentage of strict threshold tests passed, or None without support."""

    n_pairs: int
    score: float | None


@dataclass(frozen=True, slots=True)
class Pair:
    """One eligible pair, indexed into Assessment.mapping in the caller's order."""

    first: int
    second: int
    model_distance: float
    reference_distance: float
    hits: int
    unit: str = field(default="angstrom", init=False)


@dataclass(frozen=True, slots=True)
class Assessment:
    """Per-site evidence and two pair-weighted summaries on the supplied support."""

    model_id: str
    reference_id: str
    mapping: tuple[SiteMatch, ...]
    pairs: tuple[Pair, ...] = field(repr=False)
    local: tuple[Agreement, ...]
    within: Agreement
    between: Agreement
    method: str = field(default="modelmt.mapped-distance-agreement@1", init=False)
    unit: str = field(default="angstrom", init=False)
    radius: float = field(default=_RADIUS, init=False)
    thresholds: tuple[float, ...] = field(default=_THRESHOLDS, init=False)


def _distances(msm, system, indices):
    if msm.get(system, n_structures=True) != 1:
        raise EvidenceError(rule="system")
    if max(indices) >= msm.get(system, n_atoms=True):
        raise EvidenceError(rule="atoms")
    # Give the reader a sorted selection, then restore the caller's axis.
    order = np.argsort(indices)
    distances = msm.structure.get_distances(
        system, selection=np.asarray(indices)[order], structure_indices=0, pbc=False
    )
    values = puw.get_value(distances, to_unit="angstrom")
    if (
        values.shape != (1, len(indices), len(indices))
        or not np.isfinite(values).all()
        or (values < 0).any()
        or not np.array_equal(values[0], values[0].T)
        or values[0].diagonal().any()
    ):
        raise EvidenceError(rule="distances")
    positions = np.argsort(order)
    return values[0][np.ix_(positions, positions)]


def _score(hits):
    count = len(hits)
    return Agreement(
        count, 100.0 * sum(hits) / (len(_THRESHOLDS) * count) if count else None
    )


def _compare(model_id, reference_id, mapping, observed, expected):
    local = [[] for _ in mapping]
    within, between, pairs = [], [], []
    for i, j in zip(*np.nonzero(np.triu(expected < _RADIUS, 1)), strict=True):
        i, j = int(i), int(j)
        a, b = float(observed[i, j]), float(expected[i, j])
        error = abs(a - b)
        hits = sum(error < threshold for threshold in _THRESHOLDS)
        pairs.append(Pair(i, j, a, b, hits))
        local[i].append(hits)
        local[j].append(hits)
        group = within if mapping[i].region == mapping[j].region else between
        group.append(hits)
    return Assessment(
        model_id,
        reference_id,
        mapping,
        tuple(pairs),
        tuple(map(_score, local)),
        _score(within),
        _score(between),
    )


@signal(tags=["modelmt", "assessment"])
@arg_digest()
@dep_digest("molsysmt")
def assess(
    model,
    *,
    reference,
    model_id,
    reference_id,
    mapping,
    max_pairs=100_000,
    skip_digestion=False,
):
    """Compare two single-structure MolSys objects on a sequence of SiteMatch.

    The caller owns the correspondence and the identifiers of the actual
    geometries. Use nonperiodic distances and distinct reference pairs below
    15 angstroms. Count absolute errors strictly below 0.5, 1, 2 and 4
    angstroms. Each eligible pair enters both endpoint profiles and one
    region summary. The budget applies before computing either dense matrix.
    """
    import molsysmt as msm
    from molsysmt.native import MolSys

    if not isinstance(model, MolSys) or not isinstance(reference, MolSys):
        raise EvidenceError(rule="system")
    n = len(mapping)
    if not n or not all(isinstance(site, SiteMatch) for site in mapping):
        raise EvidenceError(rule="mapping")
    if n * (n - 1) // 2 > max_pairs:
        raise EvidenceError(rule="budget")
    model_atoms = [site.model_atom for site in mapping]
    reference_atoms = [site.reference_atom for site in mapping]
    if (
        len({site.site_id for site in mapping}) != n
        or len(set(model_atoms)) != n
        or len(set(reference_atoms)) != n
    ):
        raise EvidenceError(rule="mapping")
    return _compare(
        model_id,
        reference_id,
        tuple(mapping),
        _distances(msm, model, model_atoms),
        _distances(msm, reference, reference_atoms),
    )
