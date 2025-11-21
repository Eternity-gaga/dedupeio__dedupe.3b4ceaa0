from typing import Any

from dedupe import predicates
from dedupe.variables.base import FieldType


class ExactType(FieldType):
    _predicate_functions = [predicates.wholeFieldPredicate]
    type = 'Exact'

    @staticmethod
    def comparator(field_1: Any, field_2: Any) ->int:
        """TODO: Implement this function"""
        return 1 if field_1 == field_2 else 0
