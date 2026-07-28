# Family Tree Coding Challenge — King Arthur of Lengaburu

A small console application that models King Arthur's family tree and
supports two operations:

- **`AddChild`** — add a child to the tree through their mother.
- **`GetRelationship`** — given a name and a relationship keyword, list
  everyone in that relationship to them, in the order they were added
  to the tree.

## Requirements

- Python 3.10+ (uses only the standard library — no `pip install` needed)

## Project layout

```
family_tree_challenge/
├── src/
│   ├── models.py         # Person, Gender — plain domain data
│   ├── relationships.py  # Strategy pattern: one resolver class per relationship
│   ├── family_tree.py    # FamilyTree aggregate: AddChild / GetRelationship, statuses
│   ├── seed_data.py      # Builds the initial King Arthur tree from the challenge diagram
│   └── main.py           # CLI entry point
├── tests/
│   ├── test_add_child.py
│   └── test_get_relationship.py
├── sample_input.txt       # Every example scenario from the challenge deck
├── requirements.txt
└── README.md
```

## Run the Program code------>

From the project root:

```bash
python3 -m src.main sample_input.txt
```

This builds the King Arthur tree exactly as drawn in the challenge deck,
then executes each `ADD_CHILD` / `GET_RELATIONSHIP` line in
`sample_input.txt` and prints one line of output per command.

To run against your own input file:

```bash
python3 -m src.main /path/to/your/commands.txt
```

### Input file format

One command per line (blank lines and `#`-comments are ignored):

```
ADD_CHILD Mother's-Name Child's-Name Gender
GET_RELATIONSHIP Name Relationship
```

Names with spaces can optionally be quoted (`"Mother's Name"`); the
parser uses `shlex.split`, so both quoted and unquoted single-word names
work.

## Running the tests

```bash
python3 -m unittest discover -s tests -v
```

22 tests, all passing — they cover both operations plus every worked
example from the challenge deck (Minerva/Remus, Luna, Ted/Bella, Lily's
sisters-in-law), so you can diff the CLI output against the deck's
sample outputs directly (see below).

## Verifying against the challenge's own sample scenarios

`sample_input.txt` contains every scenario from the deck's "Sample
Input/Output" slides, run back to back against the same tree instance
(so the "Minerva" addition from the first example is still present for
later ones, matching how the deck presents it). Running it produces:

```
CHILD_ADDED
Dominique Minerva
Victoire Dominique Louis
PERSON_NOT_FOUND
PERSON_NOT_FOUND
CHILD_ADDITION_FAILED
NONE
Darcy Alice
```

This matches the deck's expected outputs line for line.

## Design decisions

**Domain model.** `Person` is a plain data object (name, gender,
mother, father, spouse, children, and an `order_added` counter). All the
"intelligence" — validation, relationship logic — lives outside it, in
`FamilyTree` and the relationship resolvers. This keeps `Person` trivial
to reason about and test.

**`order_added` as the ordering key.** The spec requires results "in the
order in which they are added to the family tree." Rather than relying
on insertion order of Python lists (fragile once you start merging
results from multiple sources, e.g. Sister-In-Law), every `Person` gets
a monotonically increasing `order_added` index at creation time, and
`FamilyTree.get_relationship` always sorts (and de-duplicates) its
result by that index before returning it. This is the single source of
truth for ordering, used everywhere.

**Relationships as a Strategy pattern.** Each relationship (`Siblings`,
`Son`, `Paternal-Uncle`, `Sister-In-Law`, ...) is its own small
`RelationshipResolver` subclass with one `resolve(person)` method,
registered in a dictionary (`default_relationship_registry`). This was
the main design decision, driven directly by the brief's requirement
that the solution "ensure your design is extensible enough to add more
relationships in the future":

- Adding a brand-new relationship (e.g. `Nephew`) means writing one new
  class and adding one line to the registry — no existing, already-
  tested code changes.
- Each resolver is unit-testable in isolation.
- `FamilyTree` doesn't need to know *how* a relationship is computed,
  only that it can look one up (Dependency Inversion) — this also lets
  tests inject a custom registry if they want to test `FamilyTree` with
  fake relationships.
- Shared logic (finding someone's siblings, e.g.) is factored into a
  small private helper (`_siblings_of`) reused by `Siblings`, all four
  aunt/uncle resolvers, and both in-law resolvers, rather than
  duplicated.

**Two distinct "not found" outcomes for `AddChild`.** The deck's own
examples distinguish between:
- the named mother not existing in the tree at all → `PERSON_NOT_FOUND`
  (see the deck's Sample 1, `ADD_CHILD Luna Lola Female`), vs.
- the named mother existing but being invalid (e.g. male) →
  `CHILD_ADDITION_FAILED` (see Sample 2, `ADD_CHILD Ted Bella Female`).

`AddChildStatus` models this explicitly as three states (`SUCCESS`,
`FAILED`, `MOTHER_NOT_FOUND`) rather than a boolean, so the CLI can
report the right message in each case.

**Three distinct outcomes for `GetRelationship`.** Modelled as
`RelationshipStatus` (`SUCCESS`, `PERSON_NOT_FOUND`,
`UNSUPPORTED_RELATIONSHIP`) plus a list of matched people. This lets the
CLI tell apart "that person doesn't exist," "we don't know that
relationship keyword," and "we know both, but nobody matches" (which
prints as `NONE`) — three genuinely different situations that a single
`Optional[List[Person]]` return type can't express cleanly.

## Assumptions

The brief deliberately underspecifies error handling, so the following
judgment calls were made:

1. A child can only be added **through the mother**; if she has a
   spouse, that spouse is automatically recorded as the father. There's
   no `ADD_CHILD` variant that takes a father's name.
2. Only a person whose gender is `Female` can be a valid "mother" for
   `ADD_CHILD`. If the named mother exists but isn't female, the
   addition fails (`CHILD_ADDITION_FAILED`); if she doesn't exist at
   all, we report `PERSON_NOT_FOUND` — mirroring the two different
   failure examples in the challenge deck.
3. Names are unique identifiers in the tree. Adding a child whose name
   already exists is rejected rather than silently overwritten or
   merged, since nothing in the input format can disambiguate two
   people sharing a name.
4. Gender parsing is case-insensitive (`female`, `Female`, `FEMALE` all
   work); anything that isn't `Male`/`Female` fails the addition.
5. `Paternal-Aunt` / `Maternal-Aunt` / `Paternal-Uncle` / `Maternal-Uncle`
   are blood relations only (a parent's siblings), matching the
   definitions table in the deck exactly — they don't include a
   sibling's spouse (that's what `Sister-In-Law`/`Brother-In-Law`
   cover, from the *person's own* perspective).
6. `Sister-In-Law` / `Brother-In-Law` are computed both ways, per the
   deck's definition ("spouse's sisters, wives of siblings"): a
   person's spouse's same-gender... opposite-gender siblings, plus the
   spouses of the person's own siblings. Verified against the deck's
   own example (`Lily`'s sisters-in-law are `Darcy` and `Alice`, the
   wives of her brothers James and Albus — Lily has no spouse of her
   own in the tree).
7. Results are de-duplicated (relevant mainly for in-law relationships,
   where the same person could theoretically be reached two ways).

## Things deliberately out of scope (per the brief)

- Persistence (no database) — the tree lives in memory for the
  lifetime of one CLI run.
- Authentication/authorisation, logging/observability, concurrency.

## Extending the solution

To add a new relationship (say, `Nephew`):

1. Write a new class in `relationships.py` implementing
   `RelationshipResolver.resolve(person)`.
2. Add one line to `default_relationship_registry()`.
3. Add a test in `tests/test_get_relationship.py`.

No changes are needed anywhere else — `FamilyTree.get_relationship`
already looks up resolvers generically by name.
