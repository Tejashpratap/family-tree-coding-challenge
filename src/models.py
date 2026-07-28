"""
Core domain models for the family tree.

Kept deliberately small and dumb: Person is a data holder, all the
"intelligence" of the domain (adding children, resolving relationships)
lives in FamilyTree / RelationshipResolver so each class has one reason
to change (Single Responsibility Principle).
"""
from __future__ import annotations

from enum import Enum
from typing import List, Optional


class Gender(Enum):
    MALE = "Male"
    FEMALE = "Female"

    @classmethod
    def from_string(cls, value: str) -> "Gender":
        """Case-insensitive parsing; raises ValueError on anything else."""
        normalized = value.strip().capitalize()
        for member in cls:
            if member.value == normalized:
                return member
        raise ValueError(f"Unknown gender: {value!r}")


class Person:
    """
    A single member of the family tree.

    `order_added` is the monotonically increasing index assigned by
    FamilyTree when the person is created. It is the single source of
    truth for "the order in which they were added to the family tree",
    which the spec requires GetRelationship results to be sorted by.
    """

    def __init__(self, name: str, gender: Gender, order_added: int):
        self.name = name
        self.gender = gender
        self.order_added = order_added

        self.mother: Optional[Person] = None
        self.father: Optional[Person] = None
        self.spouse: Optional[Person] = None
        self.children: List[Person] = []

    def __repr__(self) -> str:  # pragma: no cover - debugging aid only
        return f"Person(name={self.name!r}, gender={self.gender.value})"

    def __eq__(self, other):
        return isinstance(other, Person) and self.name == other.name

    def __hash__(self):
        return hash(self.name)
