"""
FamilyTree: the aggregate root that owns all Person objects and exposes
the two operations the spec asks for: add_child and get_relationship.

Design notes / assumptions (deliberately explicit, since the brief says
error handling was underspecified on purpose):

1. A child can only be added "through the mother" (per spec). If the
   mother has a spouse, that spouse becomes the father automatically.
2. Only females can be a "mother" for ADD_CHILD purposes. Two distinct
   failure cases are surfaced, matching the challenge's own worked
   examples: if the named mother doesn't exist in the tree at all, we
   report PERSON_NOT_FOUND; if she exists but isn't a valid mother
   (e.g. she's male), we report CHILD_ADDITION_FAILED.
3. Names are treated as unique identifiers within the tree. Adding a
   child whose name already exists is treated as a failure rather than
   silently overwriting someone, since the input format has no other
   way to disambiguate two "Harry"s.
4. GetRelationship distinguishes three outcomes:
     - the named person doesn't exist                -> PERSON_NOT_FOUND
     - the relationship keyword isn't one we support  -> UNSUPPORTED_RELATIONSHIP
     - the person exists and the relationship is known, but nobody
       matches                                        -> success, empty list (printed as NONE)
5. Results are always de-duplicated and sorted by the order people were
   added to the tree, per the spec ("in the order in which they are
   added to the family tree").
"""
from __future__ import annotations

from enum import Enum
from typing import Dict, List, Optional

from src.models import Gender, Person
from src.relationships import default_relationship_registry


class AddChildStatus(Enum):
    SUCCESS = "CHILD_ADDED"
    FAILED = "CHILD_ADDITION_FAILED"
    MOTHER_NOT_FOUND = "PERSON_NOT_FOUND"


class RelationshipStatus(Enum):
    SUCCESS = "SUCCESS"
    PERSON_NOT_FOUND = "PERSON_NOT_FOUND"
    UNSUPPORTED_RELATIONSHIP = "UNSUPPORTED_RELATIONSHIP"


class RelationshipResult:
    def __init__(self, status: RelationshipStatus, people: Optional[List[Person]] = None):
        self.status = status
        self.people = people or []


class FamilyTree:
    def __init__(self, relationship_registry: Optional[dict] = None):
        self._people: Dict[str, Person] = {}
        self._next_order = 0
        # Injected for testability / extensibility (Dependency Inversion) --
        # callers can supply their own registry of relationship resolvers.
        self._relationship_registry = relationship_registry or default_relationship_registry()

    # -- construction helpers -------------------------------------------------

    def _allocate_order(self) -> int:
        self._next_order += 1
        return self._next_order

    def add_person(
        self,
        name: str,
        gender: Gender,
        mother: Optional[Person] = None,
        father: Optional[Person] = None,
        spouse: Optional[Person] = None,
    ) -> Person:
        """
        Low-level constructor used both for seeding the initial tree and,
        internally, by add_child. Raises ValueError on a duplicate name --
        callers doing free-form input (add_child) should pre-check
        `person_exists` and turn that into a friendly status instead of
        letting the exception propagate.
        """
        if name in self._people:
            raise ValueError(f"Person '{name}' already exists in the tree")

        person = Person(name=name, gender=gender, order_added=self._allocate_order())
        person.mother = mother
        person.father = father

        if mother is not None:
            mother.children.append(person)
        if father is not None:
            father.children.append(person)

        if spouse is not None:
            person.spouse = spouse
            spouse.spouse = person

        self._people[name] = person
        return person

    def person_exists(self, name: str) -> bool:
        return name in self._people

    def get_person(self, name: str) -> Optional[Person]:
        return self._people.get(name)

    # -- required operation 1: AddChild --------------------------------------

    def add_child(self, mother_name: str, child_name: str, gender_str: str) -> AddChildStatus:
        mother = self.get_person(mother_name)
        if mother is None:
            # The named "mother" isn't in the tree at all -- distinct from
            # her existing but being an invalid mother (e.g. male), per
            # the challenge's own worked examples (Sample 1 vs Sample 2).
            return AddChildStatus.MOTHER_NOT_FOUND

        if mother.gender != Gender.FEMALE:
            return AddChildStatus.FAILED

        if self.person_exists(child_name):
            return AddChildStatus.FAILED

        try:
            gender = Gender.from_string(gender_str)
        except ValueError:
            return AddChildStatus.FAILED

        self.add_person(child_name, gender, mother=mother, father=mother.spouse)
        return AddChildStatus.SUCCESS

    # -- required operation 2: GetRelationship -------------------------------

    def get_relationship(self, name: str, relationship: str) -> RelationshipResult:
        person = self.get_person(name)
        if person is None:
            return RelationshipResult(RelationshipStatus.PERSON_NOT_FOUND)

        resolver = self._relationship_registry.get(relationship)
        if resolver is None:
            return RelationshipResult(RelationshipStatus.UNSUPPORTED_RELATIONSHIP)

        matches = resolver.resolve(person)
        # de-duplicate (e.g. a spouse's sibling who is also, some other
        # way, related) while preserving "order added to the tree"
        unique_sorted = sorted(set(matches), key=lambda p: p.order_added)
        return RelationshipResult(RelationshipStatus.SUCCESS, unique_sorted)
