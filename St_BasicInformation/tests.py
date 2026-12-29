from typing import Any, cast

from django.contrib import admin
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import (
    BasicInsuranceStatus,
    EducationField,
    EducationGroup,
    EducationInstitution,
    EducationInstitutionType,
    EducationLevel,
    EmploymentStatus,
    EmploymentType,
    FamilyRelationship,
    Gender,
    GeographicDivision,
    GeographicDivisionType,
    GraduationStatus,
    Job,
    LifeAndAccidentInsuranceStatus,
    PersonnelCategory,
    Position,
    SupplementaryInsuranceStatus,
    WorkPlaces,
    WorkShift,
)


class GeographicDivisionModelTests(TestCase):
    def test_depth_for_root(self):
        root = GeographicDivision.objects.create(
            Title="Root",
        )

        self.assertEqual(root.depth, 0)

    def test_depth_for_child(self):
        root = GeographicDivision.objects.create(
            Title="Root",
        )
        child = GeographicDivision.objects.create(
            Title="Child",
            Parent=root,
        )

        self.assertEqual(child.depth, 1)

    def test_depth_for_multiple_levels(self):
        root = GeographicDivision.objects.create(
            Title="Root",
        )
        child = GeographicDivision.objects.create(
            Title="Child",
            Parent=root,
        )
        grandchild = GeographicDivision.objects.create(
            Title="Grandchild",
            Parent=child,
        )

        self.assertEqual(root.depth, 0)
        self.assertEqual(child.depth, 1)
        self.assertEqual(grandchild.depth, 2)

    def test_depth_handles_a_circular_parent_reference(self):
        division = GeographicDivision.objects.create(
            Title="Circular",
        )
        division.Parent = division
        division.save(update_fields=("Parent",))

        division.refresh_from_db()

        self.assertEqual(division.depth, 0)


class WorkPlacesModelTests(TestCase):
    def test_depth_without_parent(self):
        workplace = WorkPlaces()

        self.assertEqual(workplace.depth, 0)

    def test_depth_with_one_parent(self):
        parent = WorkPlaces.objects.create(Title="Parent")
        child = WorkPlaces.objects.create(Title="Child", Parent=parent)

        self.assertEqual(child.depth, 1)

    def test_depth_with_multiple_ancestors(self):
        root = WorkPlaces.objects.create(Title="Root")
        child = WorkPlaces.objects.create(Title="Child", Parent=root)
        grandchild = WorkPlaces.objects.create(Title="Grandchild", Parent=child)

        self.assertEqual(root.depth, 0)
        self.assertEqual(child.depth, 1)
        self.assertEqual(grandchild.depth, 2)

    def test_depth_handles_circular_parent_reference(self):
        workplace = WorkPlaces.objects.create(Title="Circular")
        workplace.Parent = workplace
        workplace.save(update_fields=("Parent",))
        workplace.refresh_from_db()

        self.assertEqual(workplace.depth, 0)


class RelatedModelTests(TestCase):
    def test_education_field_group_relationship(self):
        group = EducationGroup.objects.create(
            Title="Engineering",
        )
        field = EducationField.objects.create(
            Title="Computer Engineering",
            Group=group,
        )

        self.assertEqual(field.Group.pk, group.pk)
        self.assertEqual(field.Group.Title, "Engineering")

    def test_education_institution_type_relationship(self):
        institution_type = EducationInstitutionType.objects.create(
            Title="University",
        )
        institution = EducationInstitution.objects.create(
            Title="Test University",
            InstitutionType=institution_type,
        )

        self.assertEqual(
            institution.InstitutionType.pk,
            institution_type.pk,
        )
        self.assertEqual(
            institution.InstitutionType.Title,
            "University",
        )


class BasicInformationAdminTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        user_model = get_user_model()
        user_manager = cast(Any, user_model.objects)

        cls.admin_user = user_manager.create_superuser(
            username="testadmin",
            password="test-password",
        )

    def setUp(self):
        self.client.force_login(self.admin_user)

    def test_expected_models_are_registered(self):
        registered_models = (
            GeographicDivision,
            EmploymentStatus,
            EmploymentType,
            Job,
            Position,
            PersonnelCategory,
            WorkShift,
            BasicInsuranceStatus,
            SupplementaryInsuranceStatus,
            LifeAndAccidentInsuranceStatus,
            WorkPlaces,
            FamilyRelationship,
            EducationLevel,
            EducationGroup,
            EducationField,
            EducationInstitutionType,
            EducationInstitution,
            GraduationStatus,
        )

        for model in registered_models:
            with self.subTest(model=model.__name__):
                self.assertIn(model, admin.site._registry)

    def test_geographic_division_admin_page(self):
        url = reverse(
            f"admin:{GeographicDivision._meta.app_label}_"
            f"{GeographicDivision._meta.model_name}_changelist"
        )

        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)

    def test_workplaces_admin_page(self):
        url = reverse(
            f"admin:{WorkPlaces._meta.app_label}_"
            f"{WorkPlaces._meta.model_name}_changelist"
        )

        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)

    def test_education_field_admin_page(self):
        url = reverse(
            f"admin:{EducationField._meta.app_label}_"
            f"{EducationField._meta.model_name}_changelist"
        )

        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)

    def test_education_institution_admin_page(self):
        url = reverse(
            f"admin:{EducationInstitution._meta.app_label}_"
            f"{EducationInstitution._meta.model_name}_changelist"
        )

        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)

    def test_related_fields_use_select_related(self):
        geographic_admin = admin.site._registry[GeographicDivision]
        education_field_admin = admin.site._registry[EducationField]
        institution_admin = admin.site._registry[EducationInstitution]

        geographic_related = geographic_admin.list_select_related
        education_related = education_field_admin.list_select_related
        institution_related = institution_admin.list_select_related

        if isinstance(geographic_related, (list, tuple)):
            self.assertIn("Type", geographic_related)
        else:
            self.fail("geographic_admin.list_select_related must be a list or tuple.")

        if isinstance(education_related, (list, tuple)):
            self.assertIn("Group", education_related)
        else:
            self.fail(
                "education_field_admin.list_select_related must be a list or tuple."
            )

        if isinstance(institution_related, (list, tuple)):
            self.assertIn("InstitutionType", institution_related)
        else:
            self.fail("institution_admin.list_select_related must be a list or tuple.")
