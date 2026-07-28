"""
Builds the initial "Family Tree" exactly as drawn in the challenge deck:
King Arthur & Queen Margaret, their five children, spouses marrying in,
and grandchildren -- all added in left-to-right / top-to-bottom order,
which becomes each person's `order_added`.
"""
from src.family_tree import FamilyTree
from src.models import Gender

MALE = Gender.MALE
FEMALE = Gender.FEMALE


def build_king_arthur_family_tree() -> FamilyTree:
    tree = FamilyTree()

    # Generation 1
    arthur = tree.add_person("Arthur", MALE)
    margaret = tree.add_person("Margaret", FEMALE, spouse=arthur)

    # Generation 2 -- children of Arthur & Margaret, then spouses marrying in
    bill = tree.add_person("Bill", MALE, mother=margaret, father=arthur)
    flora = tree.add_person("Flora", FEMALE, spouse=bill)

    tree.add_person("Charlie", MALE, mother=margaret, father=arthur)

    percy = tree.add_person("Percy", MALE, mother=margaret, father=arthur)
    audrey = tree.add_person("Audrey", FEMALE, spouse=percy)

    ronald = tree.add_person("Ronald", MALE, mother=margaret, father=arthur)
    helen = tree.add_person("Helen", FEMALE, spouse=ronald)

    ginerva = tree.add_person("Ginerva", FEMALE, mother=margaret, father=arthur)
    harry = tree.add_person("Harry", MALE, spouse=ginerva)

    # Generation 3 -- Bill & Flora's children, then Victoire's husband Ted
    victoire = tree.add_person("Victoire", FEMALE, mother=flora, father=bill)
    ted = tree.add_person("Ted", MALE, spouse=victoire)
    tree.add_person("Dominique", FEMALE, mother=flora, father=bill)
    tree.add_person("Louis", MALE, mother=flora, father=bill)

    # Percy & Audrey's children
    tree.add_person("Molly", FEMALE, mother=audrey, father=percy)
    tree.add_person("Lucy", FEMALE, mother=audrey, father=percy)

    # Ronald & Helen's children, then Rose's husband Malfoy
    rose = tree.add_person("Rose", FEMALE, mother=helen, father=ronald)
    malfoy = tree.add_person("Malfoy", MALE, spouse=rose)
    tree.add_person("Hugo", MALE, mother=helen, father=ronald)

    # Ginerva & Harry's children, then their spouses marrying in
    james = tree.add_person("James", MALE, mother=ginerva, father=harry)
    darcy = tree.add_person("Darcy", FEMALE, spouse=james)
    albus = tree.add_person("Albus", MALE, mother=ginerva, father=harry)
    alice = tree.add_person("Alice", FEMALE, spouse=albus)
    tree.add_person("Lily", FEMALE, mother=ginerva, father=harry)

    # Generation 4
    tree.add_person("Remus", MALE, mother=victoire, father=ted)
    tree.add_person("Draco", MALE, mother=rose, father=malfoy)
    tree.add_person("Aster", FEMALE, mother=rose, father=malfoy)
    tree.add_person("William", MALE, mother=darcy, father=james)
    tree.add_person("Ron", MALE, mother=alice, father=albus)
    tree.add_person("Ginny", FEMALE, mother=alice, father=albus)

    return tree
