
from uuid import uuid4

from django.test import TestCase

from .models import AshkhasHoghoghi


class AshkhasHoghoghiTests(TestCase):

    def create_entity(self, title, parent=None):
        return AshkhasHoghoghi.objects.create(
            Title=title,
            Code=uuid4().hex,
            Order=1,
            Status=True,
            IsDeleted=False,
            Parent=parent,
        )

    def test_root_depth_is_zero(self):
        root = self.create_entity("Company")

        self.assertEqual(root.depth, 0)

    def test_child_depth_is_one(self):
        root = self.create_entity("Company")
        child = self.create_entity("Department", root)

        self.assertEqual(child.depth, 1)

    def test_nested_depth(self):
        root = self.create_entity("Company")
        department = self.create_entity("Department", root)
        unit = self.create_entity("Unit", department)

        self.assertEqual(root.depth, 0)
        self.assertEqual(department.depth, 1)
        self.assertEqual(unit.depth, 2)

    def test_hierarchical_string_representation(self):
        root = self.create_entity("Company")
        department = self.create_entity("Department", root)
        unit = self.create_entity("Unit", department)

        self.assertEqual(str(root), "Company")
        self.assertEqual(
            str(department),
            "Company - Department",
        )
        self.assertEqual(
            str(unit),
            "Company - Department - Unit",
        )

    def test_depth_handles_circular_relationship(self):
        root = self.create_entity("Company")
        child = self.create_entity("Department", root)

        # Deliberately create an invalid circular relationship.
        AshkhasHoghoghi.objects.filter(pk=root.pk).update(
            Parent=child,
        )

        root.refresh_from_db()

        # Traversal must terminate even with a circular relationship.
        self.assertIsInstance(root.depth, int)
        self.assertLessEqual(root.depth, 1)

    def test_string_handles_circular_relationship(self):
        root = self.create_entity("Company")
        child = self.create_entity("Department", root)

        # Deliberately create an invalid circular relationship.
        AshkhasHoghoghi.objects.filter(pk=root.pk).update(
            Parent=child,
        )

        root.refresh_from_db()

        # Must not cause infinite recursion.
        result = str(root)

        self.assertIsInstance(result, str)
        self.assertTrue(result)
