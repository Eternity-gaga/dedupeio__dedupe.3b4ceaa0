from __future__ import annotations

import itertools
from typing import Mapping

from dedupe._typing import FieldVariable, InteractionVariable
from dedupe.variables.base import Variable


class InteractionType(Variable):
    type = 'Interaction'
    higher_vars: list[InteractionVariable]

    def __init__(self, *args: str, **kwargs):
        """Initialize the interaction variable with given arguments"""
        super().__init__(*args, **kwargs)
        self.field_names = args
        self.higher_vars = []

    def expandInteractions(self, field_model: Mapping[str, FieldVariable]
        ) -> None:
        """Expand the interactions between field variables"""
        if len(self.field_names) < 2:
            return

        fields = [field_model[name] for name in self.field_names]
        for field1, field2 in itertools.combinations(fields, 2):
            if field1 != field2:
                interaction = f"{field1} * {field2}"
                self.higher_vars.append(interaction)

    def categorical(self, field_model: Mapping[str, FieldVariable]) -> None:
        """Handle categorical interactions between fields"""
        for field_name in self.field_names:
            field = field_model[field_name]
            if hasattr(field, 'categories'):
                for category in field.categories:
                    interaction = f"{field_name} == {category}"
                    self.higher_vars.append(interaction)

    def atomicInteractions(self, interactions: list[str], field_model:
        Mapping[str, FieldVariable]) -> list[str]:
        """Generate atomic interactions from a list of interaction strings"""
        atomic_interactions = []
        for interaction in interactions:
            if '*' in interaction:
                fields = [f.strip() for f in interaction.split('*')]
                if all(f in field_model for f in fields):
                    atomic_interactions.append(interaction)
            elif '==' in interaction:
                field, value = [part.strip() for part in interaction.split('==')]
                if field in field_model:
                    atomic_interactions.append(interaction)
        return atomic_interactions
