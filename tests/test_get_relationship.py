import unittest

from src.family_tree import RelationshipStatus
from src.seed_data import build_king_arthur_family_tree


def names(result):
    return [p.name for p in result.people]


class TestGetRelationship(unittest.TestCase):
    def setUp(self):
        self.tree = build_king_arthur_family_tree()

    # -- not-found / unsupported ---------------------------------------------

    def test_unknown_person_returns_person_not_found(self):
        result = self.tree.get_relationship("Luna", "Siblings")
        self.assertEqual(result.status, RelationshipStatus.PERSON_NOT_FOUND)

    def test_unsupported_relationship_keyword(self):
        result = self.tree.get_relationship("Remus", "Cousin")
        self.assertEqual(result.status, RelationshipStatus.UNSUPPORTED_RELATIONSHIP)

    # -- Siblings -------------------------------------------------------------

    def test_siblings_returns_empty_for_only_child(self):
        result = self.tree.get_relationship("Remus", "Siblings")
        self.assertEqual(result.status, RelationshipStatus.SUCCESS)
        self.assertEqual(names(result), [])

    def test_siblings_excludes_self_and_preserves_add_order(self):
        result = self.tree.get_relationship("Louis", "Siblings")
        self.assertEqual(names(result), ["Victoire", "Dominique"])

    # -- Son / Daughter ---------------------------------------------------------

    def test_daughter_of_ginerva(self):
        result = self.tree.get_relationship("Ginerva", "Daughter")
        self.assertEqual(names(result), ["Lily"])

    def test_son_of_ginerva(self):
        result = self.tree.get_relationship("Ginerva", "Son")
        self.assertEqual(names(result), ["James", "Albus"])

    # -- Maternal-Aunt (from the challenge's own worked example) --------------

    def test_maternal_aunt_matches_spec_example(self):
        self.tree.add_child("Flora", "Minerva", "Female")
        result = self.tree.get_relationship("Remus", "Maternal-Aunt")
        self.assertEqual(names(result), ["Dominique", "Minerva"])

    def test_siblings_after_addition_matches_spec_example(self):
        self.tree.add_child("Flora", "Minerva", "Female")
        result = self.tree.get_relationship("Minerva", "Siblings")
        self.assertEqual(names(result), ["Victoire", "Dominique", "Louis"])

    # -- Paternal-Uncle / Paternal-Aunt / Maternal-Uncle -----------------------

    def test_paternal_uncle_of_draco(self):
        # Draco's father is Malfoy, who married in with no siblings in the tree
        result = self.tree.get_relationship("Draco", "Paternal-Uncle")
        self.assertEqual(names(result), [])

    def test_maternal_uncle_of_draco(self):
        # Draco's mother is Rose; Rose's brother is Hugo
        result = self.tree.get_relationship("Draco", "Maternal-Uncle")
        self.assertEqual(names(result), ["Hugo"])

    def test_paternal_aunt_of_william(self):
        # William's father is James; James's sister is Lily (Albus is male, excluded)
        result = self.tree.get_relationship("William", "Paternal-Aunt")
        self.assertEqual(names(result), ["Lily"])

    # -- Sister-In-Law / Brother-In-Law (from the challenge's example) --------

    def test_sister_in_law_of_lily_matches_spec_example(self):
        result = self.tree.get_relationship("Lily", "Sister-In-Law")
        self.assertEqual(names(result), ["Darcy", "Alice"])

    def test_brother_in_law_of_rose(self):
        # Rose's spouse Malfoy has no siblings in tree; Rose's own sibling Hugo has no spouse
        result = self.tree.get_relationship("Rose", "Brother-In-Law")
        self.assertEqual(names(result), [])

    def test_brother_in_law_of_flora(self):
        # Flora's spouse is Bill; Bill's siblings: Charlie(M), Percy(M), Ronald(M), Ginerva(F)
        result = self.tree.get_relationship("Flora", "Brother-In-Law")
        self.assertEqual(names(result), ["Charlie", "Percy", "Ronald"])

    def test_sister_in_law_of_harry(self):
        # Harry's spouse is Ginerva; Ginerva's siblings: Bill,Charlie,Percy,Ronald (all male)
        result = self.tree.get_relationship("Harry", "Sister-In-Law")
        self.assertEqual(names(result), [])


if __name__ == "__main__":
    unittest.main()
