"""
Relationship resolution, implemented as a Strategy pattern.

Why a strategy per relationship rather than one big if/elif chain?
- Open/Closed Principle: adding a new relationship (e.g. "Nephew") means
  adding one new class + one registry entry, with zero changes to
  existing, already-tested resolvers.
- Each resolver is independently unit-testable.
- The registry (a dict) makes "is this relationship supported?" a simple
  lookup, which FamilyTree needs to distinguish a genuinely unsupported
  relationship from one that simply returns no matches.

Every resolver receives the Person the query is *about* and returns the
list of matching Person objects, in ANY order -- FamilyTree is
responsible for sorting the final result by `order_added` and removing
duplicates, so resolvers don't need to worry about either.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import List

from src.models import Gender, Person


class RelationshipResolver(ABC):
    """Base strategy: given a person, find everyone in relationship X to them."""

    @abstractmethod
    def resolve(self, person: Person) -> List[Person]:
        raise NotImplementedError


def _siblings_of(person: Person) -> List[Person]:
    """Full (or half-, via either shared parent) siblings, excluding self."""
    parent = person.mother or person.father
    if parent is None:
        return []
    return [child for child in parent.children if child != person]


class SiblingsResolver(RelationshipResolver):
    def resolve(self, person: Person) -> List[Person]:
        return _siblings_of(person)


class SonResolver(RelationshipResolver):
    def resolve(self, person: Person) -> List[Person]:
        return [c for c in person.children if c.gender == Gender.MALE]


class DaughterResolver(RelationshipResolver):
    def resolve(self, person: Person) -> List[Person]:
        return [c for c in person.children if c.gender == Gender.FEMALE]


class _ParentSiblingResolver(RelationshipResolver):
    """
    Shared logic for Paternal/Maternal Uncle/Aunt:
    the given gender-filtered siblings of person.father / person.mother.
    """

    def __init__(self, parent_attr: str, sibling_gender: Gender):
        self._parent_attr = parent_attr  # "father" or "mother"
        self._sibling_gender = sibling_gender

    def resolve(self, person: Person) -> List[Person]:
        parent = getattr(person, self._parent_attr)
        if parent is None:
            return []
        return [
            sib
            for sib in _siblings_of(parent)
            if sib.gender == self._sibling_gender
        ]


class PaternalUncleResolver(_ParentSiblingResolver):
    def __init__(self):
        super().__init__("father", Gender.MALE)


class PaternalAuntResolver(_ParentSiblingResolver):
    def __init__(self):
        super().__init__("father", Gender.FEMALE)


class MaternalUncleResolver(_ParentSiblingResolver):
    def __init__(self):
        super().__init__("mother", Gender.MALE)


class MaternalAuntResolver(_ParentSiblingResolver):
    def __init__(self):
        super().__init__("mother", Gender.FEMALE)


class _InLawResolver(RelationshipResolver):
    """
    Shared logic for Sister-In-Law / Brother-In-Law:
      - the given-gender siblings of the person's own spouse, PLUS
      - the spouses (of the given gender) of the person's own siblings.
    """

    def __init__(self, target_gender: Gender):
        self._target_gender = target_gender

    def resolve(self, person: Person) -> List[Person]:
        results: List[Person] = []

        if person.spouse is not None:
            results.extend(
                sib
                for sib in _siblings_of(person.spouse)
                if sib.gender == self._target_gender
            )

        for sibling in _siblings_of(person):
            if sibling.spouse is not None and sibling.spouse.gender == self._target_gender:
                results.append(sibling.spouse)

        return results


class SisterInLawResolver(_InLawResolver):
    def __init__(self):
        super().__init__(Gender.FEMALE)


class BrotherInLawResolver(_InLawResolver):
    def __init__(self):
        super().__init__(Gender.MALE)


def default_relationship_registry() -> dict:
    """
    The canonical set of supported relationships (see the challenge's
    "Relationships to Handle" table). Extending the system with a new
    relationship = write a resolver + add one line here.
    """
    return {
        "Siblings": SiblingsResolver(),
        "Son": SonResolver(),
        "Daughter": DaughterResolver(),
        "Paternal-Uncle": PaternalUncleResolver(),
        "Paternal-Aunt": PaternalAuntResolver(),
        "Maternal-Uncle": MaternalUncleResolver(),
        "Maternal-Aunt": MaternalAuntResolver(),
        "Sister-In-Law": SisterInLawResolver(),
        "Brother-In-Law": BrotherInLawResolver(),
    }
