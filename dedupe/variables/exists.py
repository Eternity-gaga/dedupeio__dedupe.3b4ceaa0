from __future__ import annotations

from typing import Any

from categorical import CategoricalComparator

from dedupe._typing import PredicateFunction
from dedupe.variables.base import DerivedType
from dedupe.variables.categorical_type import CategoricalType


class ExistsType(CategoricalType):
    type = "Exists"
    _predicate_functions: list[PredicateFunction] = []

    def __init__(self, field: str, **kwargs):
        """TODO: Implement this function"""
        super().__init__(field, **kwargs)
        self.cat_comparator = CategoricalComparator([0, 1])

    def comparator(self, field_1: Any, field_2: Any) -> list[int]:
        if field_1 and field_2:
            return self.cat_comparator(1, 1)
        elif field_1 or field_2:
            return self.cat_comparator(0, 1)
        else:
            return self.cat_comparator(0, 0)

    # This flag tells fieldDistances in dedupe.core to pass
    # missing values (None) into the comparator
    comparator.missing = True  # type: ignore
