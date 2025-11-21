from __future__ import annotations

from typing import Sequence

from categorical import CategoricalComparator

from dedupe import predicates
from dedupe._typing import PredicateFunction
from dedupe.variables.base import DerivedType, FieldType


class CategoricalType(FieldType):
    type = 'Categorical'
    _predicate_functions: list[PredicateFunction] = [predicates.
        wholeFieldPredicate]

    def __init__(self, field: str, categories: Sequence[str], **kwargs):
        """TODO: Implement this function"""
        super().__init__(field, **kwargs)
        self.categories = tuple(categories)
        self.comparator = CategoricalComparator(self.categories)

    def __len__(self) -> int:
        """TODO: Implement this function"""
        return len(self.categories)
