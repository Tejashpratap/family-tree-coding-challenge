import unittest

from src.family_tree import AddChildStatus
from src.seed_data import build_king_arthur_family_tree


class TestAddChild(unittest.TestCase):
    def setUp(self):
        self.tree = build_king_arthur_family_tree()

    def test_add_child_through_existing_mother_succeeds(self):
        status = self.tree.add_child("Flora", "Minerva", "Female")
        self.assertEqual(status, AddChildStatus.SUCCESS)
        minerva = self.tree.get_person("Minerva")
        self.assertIsNotNone(minerva)
        self.assertEqual(minerva.mother.name, "Flora")
        # Father should be auto-filled from mother's spouse
        self.assertEqual(minerva.father.name, "Bill")

    def test_child_appears_in_mothers_children_list_in_order(self):
        self.tree.add_child("Flora", "Minerva", "Female")
        self.tree.add_child("Flora", "Newt", "Male")
        names = [c.name for c in self.tree.get_person("Flora").children]
        self.assertEqual(names, ["Victoire", "Dominique", "Louis", "Minerva", "Newt"])

    def test_add_child_through_nonexistent_mother_reports_not_found(self):
        status = self.tree.add_child("Luna", "Lola", "Female")
        self.assertEqual(status, AddChildStatus.MOTHER_NOT_FOUND)
        self.assertIsNone(self.tree.get_person("Lola"))

    def test_add_child_through_male_fails(self):
        # Ted is male; adding a child "through" him should fail per spec
        status = self.tree.add_child("Ted", "Bella", "Female")
        self.assertEqual(status, AddChildStatus.FAILED)
        self.assertIsNone(self.tree.get_person("Bella"))

    def test_add_child_with_duplicate_name_fails(self):
        status = self.tree.add_child("Flora", "Remus", "Male")  # Remus already exists
        self.assertEqual(status, AddChildStatus.FAILED)

    def test_add_child_with_invalid_gender_fails(self):
        status = self.tree.add_child("Flora", "Robin", "Unknown")
        self.assertEqual(status, AddChildStatus.FAILED)
        self.assertIsNone(self.tree.get_person("Robin"))

    def test_gender_is_case_insensitive(self):
        status = self.tree.add_child("Flora", "Casey", "female")
        self.assertEqual(status, AddChildStatus.SUCCESS)


if __name__ == "__main__":
    unittest.main()
