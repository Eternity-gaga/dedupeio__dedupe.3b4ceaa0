from __future__ import annotations

import functools
from typing import Any, Iterable, Mapping, Sequence, Tuple

from ._typing import Cover
from .predicates import Predicate

Partial = Tuple[Predicate, ...]


def _reachable(dupe_cover: Mapping[Any, frozenset[int]]) -> int:
    return len(frozenset.union(*dupe_cover.values())) if dupe_cover else 0


def _remove_dominated(coverage: Cover, dominator: Predicate) -> Cover:
    dominant_cover = coverage[dominator]

    return {
        pred: cover
        for pred, cover in coverage.items()
        if not (dominator.cover_count <= pred.cover_count and dominant_cover >= cover)
    }


def _uncovered_by(
    coverage: Mapping[Any, frozenset[int]], covered: frozenset[int]
) -> dict[Any, frozenset[int]]:
    return {
        pred: still_uncovered
        for pred, uncovered in coverage.items()
        if (still_uncovered := uncovered - covered)
    }


def _order_by(
    candidates: Mapping[Predicate, Sequence[Any]], p: Predicate
) -> tuple[int, float]:
    return (len(candidates[p]), -p.cover_count)


def _score(partial: Iterable[Predicate]) -> float:
    return sum(p.cover_count for p in partial)


def search(original_cover: Cover, target: int, calls: int) -> Partial:
    """Find a set of predicates covering at least target items within call limit."""
    if calls <= 0 or not original_cover or target <= 0:
        return tuple()

    # Remove dominated predicates
    cover = _remove_dominated(original_cover, max(original_cover, key=lambda p: p.cover_count))
    if not cover:
        return tuple()

    # Select the best predicate (covers most new items)
    best_pred = max(cover.keys(), key=lambda p: len(cover[p]))
    covered = cover[best_pred]
    remaining_cover = _uncovered_by(cover, covered)

    # Recursively cover remaining items
    remaining_target = target - len(covered)
    partial = search(remaining_cover, remaining_target, calls - 1)

    # Combine results and return
    return (best_pred,) + partial if _reachable(remaining_cover) >= remaining_target else tuple()
