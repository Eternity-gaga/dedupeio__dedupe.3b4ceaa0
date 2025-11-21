from __future__ import annotations

import copyreg
import types
from collections.abc import Mapping
from typing import TYPE_CHECKING, cast

import numpy

from dedupe._typing import FieldVariable
from dedupe.variables.interaction import InteractionType

if TYPE_CHECKING:
    from typing import Collection, Generator, Iterable, Sequence

    from dedupe._typing import (
        Comparator,
        InteractionVariable,
        RecordDict,
        RecordDictPair,
        Variable,
    )
    from dedupe.predicates import Predicate


class DataModel:
    version = 2

    def __init__(self, variable_definitions: Collection[Variable]):
        """Initialize the data model with variable definitions"""
        self.variables = list(variable_definitions)
        self._predicates = set()
        for var in self.variables:
            if hasattr(var, 'predicates'):
                self._predicates.update(var.predicates)

    def __len__(self) -> int:
        """Return the number of variables in the model"""
        return len(self.variables)

    @property
    def _field_comparators(self) -> Generator[tuple[str, Comparator, int, int], None, None]:
        """Yield tuples of (field_name, comparator, index1, index2) for field comparisons"""
        for i, var in enumerate(self.variables):
            if hasattr(var, 'field'):
                yield (var.field, var.comparator, i, i)

    @property
    def predicates(self) -> set[Predicate]:
        """Return the set of predicates used by the variables"""
        return self._predicates

    def distances(self, record_pairs: Sequence[RecordDictPair]) -> numpy.typing.NDArray[numpy.float64]:
        """Calculate distances between pairs of records"""
        distances = numpy.zeros((len(record_pairs), len(self.variables)))
        for i, (record1, record2) in enumerate(record_pairs):
            for j, var in enumerate(self.variables):
                distances[i, j] = var(record1, record2)
        return self._add_derived_distances(distances)

    def _add_derived_distances(self, distances: numpy.typing.NDArray[numpy.float64]) -> numpy.typing.NDArray[numpy.float64]:
        """Add derived distances from interaction variables"""
        for i, var in enumerate(self.variables):
            if hasattr(var, 'interaction_fields'):
                interaction_indices = [self.variables.index(v) for v in var.interaction_fields]
                interaction_distances = distances[:, interaction_indices]
                distances[:, i] = var.comparator(interaction_distances)
        return distances

    def check(self, record: RecordDict) -> None:
        """Validate that a record contains all required fields"""
        for var in self.variables:
            if hasattr(var, 'field') and var.field not in record:
                raise ValueError(f"Record missing required field: {var.field}")

    def __getstate__(self):
        """Return state for pickling"""
        return {'variables': self.variables}

    def __setstate__(self, d):
        """Restore state from pickle"""
        self.variables = d['variables']
        self._predicates = set()
        for var in self.variables:
            if hasattr(var, 'predicates'):
                self._predicates.update(var.predicates)


def interactions(
    variables: Iterable[Variable], primary_variables: Iterable[FieldVariable]
) -> list[InteractionVariable]:
    field_d = {field.name: field for field in primary_variables}

    interactions: list[InteractionVariable] = []
    for variable in variables:
        if isinstance(variable, InteractionType):
            variable.expandInteractions(field_d)
            interactions.extend(variable.higher_vars)
    return interactions


def missing_field_indices(variables: list[Variable]) -> list[int]:
    return [i for i, var in enumerate(variables) if var.has_missing]


def interaction_indices(variables: list[Variable]) -> list[list[int]]:
    var_names = [var.name for var in variables]
    indices = []
    for var in variables:
        if hasattr(var, "interaction_fields"):
            interaction_indices = [var_names.index(f) for f in var.interaction_fields]
            indices.append(interaction_indices)
    return indices


def reduce_method(m):
    return (getattr, (m.__self__, m.__func__.__name__))


copyreg.pickle(types.MethodType, reduce_method)
