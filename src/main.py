"""
Console entry point.

Usage:
    python -m src.main <path-to-input-file>

Reads ADD_CHILD / GET_RELATIONSHIP commands from the given text file,
one per line, and prints one line of output per command, per the
challenge's sample input/output format.
"""
from __future__ import annotations

import shlex
import sys
from typing import List

from src.family_tree import AddChildStatus, FamilyTree, RelationshipStatus
from src.seed_data import build_king_arthur_family_tree


class UnknownCommandError(Exception):
    pass


def format_relationship_output(result) -> str:
    if result.status == RelationshipStatus.PERSON_NOT_FOUND:
        return "PERSON_NOT_FOUND"
    if result.status == RelationshipStatus.UNSUPPORTED_RELATIONSHIP:
        return "UNSUPPORTED_RELATIONSHIP"
    if not result.people:
        return "NONE"
    return " ".join(person.name for person in result.people)


def process_line(tree: FamilyTree, line: str) -> str:
    tokens = shlex.split(line)  # handles both `Name` and `"Name"` forms
    command = tokens[0].upper()

    if command == "ADD_CHILD":
        if len(tokens) != 4:
            raise UnknownCommandError(f"ADD_CHILD expects 3 arguments, got: {line}")
        _, mother_name, child_name, gender = tokens
        status = tree.add_child(mother_name, child_name, gender)
        return status.value

    if command == "GET_RELATIONSHIP":
        if len(tokens) != 3:
            raise UnknownCommandError(f"GET_RELATIONSHIP expects 2 arguments, got: {line}")
        _, name, relationship = tokens
        result = tree.get_relationship(name, relationship)
        return format_relationship_output(result)

    raise UnknownCommandError(f"Unrecognised command: {command}")


def process_file(path: str) -> List[str]:
    tree = build_king_arthur_family_tree()
    output_lines: List[str] = []

    with open(path, "r", encoding="utf-8") as handle:
        for raw_line in handle:
            line = raw_line.strip()
            if not line or line.startswith("#"):
                continue
            try:
                output_lines.append(process_line(tree, line))
            except UnknownCommandError as exc:
                output_lines.append(f"ERROR: {exc}")

    return output_lines


def main() -> None:
    if len(sys.argv) != 2:
        print("Usage: python -m src.main <path-to-input-file>")
        sys.exit(1)

    for output_line in process_file(sys.argv[1]):
        print(output_line)


if __name__ == "__main__":
    main()
