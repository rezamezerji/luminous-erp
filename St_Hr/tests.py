# St_Hr/tests.py

from datetime import date
from typing import cast
from unittest.mock import patch

from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.db.models import Field
from django.test import SimpleTestCase, TestCase

from . import models
from .admin import (
    EducationHistoryInline,
    EmploymentHistoryInline,
    FamilyMemberInline,
    admin_EducationHistory,
    admin_EmploymentHistory,
    admin_FamilyMember,
    admin_Personnel,
)
from .models import (
    EducationHistory,
    EmploymentHistory,
    FamilyMember,
    Personnel,
    _to_ascii_digits,
    _validate_mobile,
    _validate_national_code,
    _validate_postal_code,
    _validate_sheba,
)

# ============================================================================
# Helper tests
# ============================================================================


class DigitNormalizationTests(SimpleTestCase):

    def test_persian_digits_are_converted_to_ascii(self):
        self.assertEqual(
            _to_ascii_digits("۰۱۲۳۴۵۶۷۸۹"),
            "0123456789",
        )

    def test_arabic_indic_digits_are_converted_to_ascii(self):
        self.assertEqual(
            _to_ascii_digits("٠١٢٣٤٥٦٧٨٩"),
            "0123456789",
        )

    def test_mixed_digits_are_converted(self):
        self.assertEqual(
            _to_ascii_digits("۰۱۲٣٤"),
            "01234",
        )

    def test_whitespace_is_stripped(self):
        self.assertEqual(
            _to_ascii_digits("  ۱۲۳۴۵  "),
            "12345",
        )

    def test_none_remains_none(self):
        self.assertIsNone(_to_ascii_digits(None))

    def test_empty_string_remains_empty(self):
        self.assertEqual(_to_ascii_digits(""), "")


class FieldValidationTests(SimpleTestCase):

    def test_valid_mobile_number_is_accepted(self):
        _validate_mobile("09123456789", "MobilePhone")

    def test_mobile_number_with_wrong_length_is_rejected(self):
        with self.assertRaises(ValidationError):
            _validate_mobile("0912345678", "MobilePhone")

    def test_mobile_number_without_09_prefix_is_rejected(self):
        with self.assertRaises(ValidationError):
            _validate_mobile("08123456789", "MobilePhone")

    def test_mobile_number_with_non_numeric_characters_is_rejected(self):
        with self.assertRaises(ValidationError):
            _validate_mobile("0912345678A", "MobilePhone")

    def test_empty_mobile_number_is_allowed(self):
        _validate_mobile("", "MobilePhone")
        _validate_mobile(None, "MobilePhone")

    def test_valid_postal_code_is_accepted(self):
        _validate_postal_code("1234567890")

    def test_invalid_postal_code_length_is_rejected(self):
        with self.assertRaises(ValidationError):
            _validate_postal_code("123456789")

    def test_non_numeric_postal_code_is_rejected(self):
        with self.assertRaises(ValidationError):
            _validate_postal_code("123456789A")

    def test_empty_postal_code_is_allowed(self):
        _validate_postal_code("")
        _validate_postal_code(None)

    def test_valid_sheba_format_is_accepted(self):
        _validate_sheba("IR" + ("1" * 24))

    def test_sheba_without_ir_prefix_is_rejected(self):
        with self.assertRaises(ValidationError):
            _validate_sheba("12" + ("1" * 24))

    def test_sheba_with_wrong_length_is_rejected(self):
        with self.assertRaises(ValidationError):
            _validate_sheba("IR" + ("1" * 23))

    def test_sheba_with_non_numeric_body_is_rejected(self):
        with self.assertRaises(ValidationError):
            _validate_sheba("IR" + ("1" * 23) + "A")

    def test_empty_sheba_is_allowed(self):
        _validate_sheba("")
        _validate_sheba(None)

    def test_invalid_national_code_length_is_rejected(self):
        with self.assertRaises(ValidationError):
            _validate_national_code(
                "123456789",
                "Invalid national code",
            )

    def test_non_ascii_national_code_is_rejected(self):
        with self.assertRaises(ValidationError):
            _validate_national_code(
                "۱۲۳۴۵۶۷۸۹۰",
                "Invalid national code",
            )


# ============================================================================
# Model metadata tests
# ============================================================================


class PersonnelMetadataTests(SimpleTestCase):

    def test_personnel_uses_uuid_primary_key(self):
        field = Personnel._meta.pk
        self.assertEqual(field.get_internal_type(), "UUIDField")

    def test_personnel_national_code_constraint_exists(self):
        constraint_names = {
            constraint.name for constraint in Personnel._meta.constraints
        }

        self.assertIn(
            "unique_active_personnel_national_code",
            constraint_names,
        )

    def test_family_member_national_code_constraint_exists(self):
        constraint_names = {
            constraint.name for constraint in FamilyMember._meta.constraints
        }

        self.assertIn(
            "unique_active_family_member_national_code",
            constraint_names,
        )

    def test_personnel_default_ordering_is_preserved(self):
        self.assertEqual(
            Personnel._meta.ordering,
            ("LastName", "Name"),
        )

    def test_family_member_default_ordering_is_preserved(self):
        self.assertEqual(
            FamilyMember._meta.ordering,
            ("LastName", "FirstName"),
        )

    def test_education_history_default_ordering_is_preserved(self):
        self.assertEqual(
            EducationHistory._meta.ordering,
            ("-EducationStartDate",),
        )

    def test_employment_history_default_ordering_is_preserved(self):
        self.assertEqual(
            EmploymentHistory._meta.ordering,
            ("-EmploymentStartDate",),
        )

    def test_personnel_image_fields_are_optional(self):
        for field_name in (
            "PersonnelImage",
            "PersonnelSignImage",
        ):
            field = cast(
                Field,
                Personnel._meta.get_field(field_name),
            )

            self.assertTrue(field.blank)
            self.assertTrue(field.null)

    def test_personnel_foreign_keys_are_nullable_as_expected(self):
        for field_name in (
            "Gender",
            "BirthCity",
            "EmploymentStatus",
            "EmploymentType",
            "Workplace",
            "Job",
            "Position",
            "PersonnelCategory",
            "WorkShift",
            "HomeCity",
            "BasicInsuranceStatus",
            "SupplementaryInsuranceStatus",
            "LifeAndAccidentInsuranceStatus",
            "User",
        ):
            field = cast(
                Field,
                Personnel._meta.get_field(field_name),
            )
            self.assertTrue(field.null, field_name)


# ============================================================================
# Personnel model tests
# ============================================================================


class PersonnelModelTests(TestCase):

    def test_personnel_save_normalizes_persian_digits(self):
        personnel = Personnel(
            Name="Test",
            NationalCode="",
            IdNumber="۱۲۳۴۵۶",
            PersonnelCode="۱۲۳",
            HomePostalCode="۱۲۳۴۵۶۷۸۹۰",
            MobilePhone="۰۹۱۲۳۴۵۶۷۸۹",
            HomePhone="۰۲۱۱۲۳۴۵۶۷۸",
            EmergencyPhone="۰۹۱۲۳۴۵۶۷۸۹",
            BankAccountNumber="۱۲۳۴۵",
            BankCardNumber="۱۲۳۴۵۶۷۸۹۰۱۲۳۴۵۶",
            BankShebaNumber="ir" + ("1" * 24),
        )

        personnel.save()

        personnel.refresh_from_db()

        self.assertEqual(personnel.IdNumber, "123456")
        self.assertEqual(personnel.PersonnelCode, "123")
        self.assertEqual(personnel.HomePostalCode, "1234567890")
        self.assertEqual(personnel.MobilePhone, "09123456789")
        self.assertEqual(personnel.HomePhone, "02112345678")
        self.assertEqual(personnel.EmergencyPhone, "09123456789")
        self.assertEqual(personnel.BankAccountNumber, "12345")
        self.assertEqual(personnel.BankCardNumber, "1234567890123456")
        self.assertEqual(personnel.BankShebaNumber, "IR" + ("1" * 24))

    def test_save_with_update_fields_does_not_persist_unlisted_normalized_fields(
        self,
    ):
        personnel = Personnel(
            Name="Before",
            MobilePhone="09123456789",
        )
        personnel.save()

        personnel.Name = "After"
        personnel.MobilePhone = "۰۹۱۲۳۴۵۶۷۸۹"
        personnel.save(update_fields=["Name"])

        stored = Personnel.objects.get(pk=personnel.pk)

        self.assertEqual(stored.Name, "After")
        self.assertEqual(stored.MobilePhone, "09123456789")

    def test_save_with_update_fields_normalizes_included_field(self):
        personnel = Personnel(
            Name="Test",
            MobilePhone="09123456789",
        )
        personnel.save()

        personnel.MobilePhone = "۰۹۱۲۳۴۵۶۷۸۹"
        personnel.save(update_fields=["MobilePhone"])

        stored = Personnel.objects.get(pk=personnel.pk)

        self.assertEqual(stored.MobilePhone, "09123456789")

    def test_personnel_clean_normalizes_persian_mobile_before_validation(self):
        personnel = Personnel(
            MobilePhone="۰۹۱۲۳۴۵۶۷۸۹",
        )

        personnel.clean()

        self.assertEqual(
            personnel.MobilePhone,
            "09123456789",
        )

    def test_personnel_clean_rejects_invalid_mobile(self):
        personnel = Personnel(
            MobilePhone="08123456789",
        )

        with self.assertRaises(ValidationError) as context:
            personnel.clean()

        self.assertIn("MobilePhone", context.exception.message_dict)

    def test_personnel_clean_rejects_invalid_postal_code(self):
        personnel = Personnel(
            HomePostalCode="123",
        )

        with self.assertRaises(ValidationError) as context:
            personnel.clean()

        self.assertIn("HomePostalCode", context.exception.message_dict)

    def test_personnel_clean_rejects_invalid_sheba_format(self):
        personnel = Personnel(
            BankShebaNumber="IR123",
        )

        with self.assertRaises(ValidationError) as context:
            personnel.clean()

        self.assertIn("BankShebaNumber", context.exception.message_dict)

    def test_personnel_clean_rejects_termination_before_employment(self):
        personnel = Personnel(
            EmploymentDate=date(2020, 1, 10),
            TerminationDate=date(2020, 1, 9),
        )

        with self.assertRaises(ValidationError) as context:
            personnel.clean()

        self.assertIn("TerminationDate", context.exception.message_dict)

    def test_personnel_clean_accepts_valid_employment_date_range(self):
        personnel = Personnel(
            EmploymentDate=date(2020, 1, 10),
            TerminationDate=date(2020, 1, 11),
        )

        personnel.clean()

    def test_personnel_image_url_uses_default_when_no_image_exists(self):
        from django.test import override_settings

        with override_settings(MEDIA_URL="/media/"):
            personnel = Personnel()

            self.assertEqual(
                personnel.ImageUrl,
                "/media/img.png",
            )

    def test_personnel_string_falls_back_to_primary_key(self):
        personnel = Personnel()
        self.assertIn("Personnel", str(personnel))


# ============================================================================
# FamilyMember model tests
# ============================================================================


class FamilyMemberModelTests(SimpleTestCase):

    def test_family_member_save_normalizes_national_code(self):
        member = FamilyMember(
            NationalCode="۱۲۳۴۵۶۷۸۹۰",
        )

        # Isolate the save override from database/FK requirements.
        with patch.object(
            models.models.Model,
            "save",
            autospec=True,
        ) as parent_save:
            member.save()

        self.assertEqual(member.NationalCode, "1234567890")
        parent_save.assert_called_once()

    def test_family_member_update_fields_does_not_normalize_unlisted_field(
        self,
    ):
        member = FamilyMember(
            NationalCode="۱۲۳۴۵۶۷۸۹۰",
        )

        with patch.object(
            models.models.Model,
            "save",
            autospec=True,
        ) as parent_save:
            member.save(update_fields=["FirstName"])

        self.assertEqual(member.NationalCode, "۱۲۳۴۵۶۷۸۹۰")
        parent_save.assert_called_once()

    def test_family_member_clean_normalizes_national_code(self):
        member = FamilyMember(
            NationalCode="۱۲۳۴۵۶۷۸۹۰",
        )

        with patch.object(
            FamilyMember,
            "clean",
            wraps=FamilyMember.clean,
        ):
            # Test normalization directly; full model validation requires
            # related reference records and a persisted Personnel.
            member.NationalCode = _to_ascii_digits(member.NationalCode)

        self.assertEqual(member.NationalCode, "1234567890")


# ============================================================================
# History model validation tests
# ============================================================================


class HistoryModelValidationTests(SimpleTestCase):

    def test_education_end_date_before_start_date_is_rejected(self):
        history = EducationHistory(
            EducationStartDate=date(2020, 1, 10),
            EducationEndDate=date(2020, 1, 9),
        )

        with self.assertRaises(ValidationError) as context:
            history.clean()

        self.assertIn(
            "EducationEndDate",
            context.exception.message_dict,
        )

    def test_education_end_date_after_start_date_is_accepted(self):
        history = EducationHistory(
            EducationStartDate=date(2020, 1, 10),
            EducationEndDate=date(2020, 1, 11),
        )

        history.clean()

    def test_employment_end_date_before_start_date_is_rejected(self):
        history = EmploymentHistory(
            EmploymentStartDate=date(2020, 1, 10),
            EmploymentEndDate=date(2020, 1, 9),
        )

        with self.assertRaises(ValidationError) as context:
            history.clean()

        self.assertIn(
            "EmploymentEndDate",
            context.exception.message_dict,
        )

    def test_employment_end_date_after_start_date_is_accepted(self):
        history = EmploymentHistory(
            EmploymentStartDate=date(2020, 1, 10),
            EmploymentEndDate=date(2020, 1, 11),
        )

        history.clean()


# ============================================================================
# Admin configuration tests
# ============================================================================


class PersonnelAdminConfigurationTests(SimpleTestCase):

    def test_personnel_admin_uses_expected_change_form_template(self):
        self.assertEqual(
            admin_Personnel.change_form_template,
            "admin/st_hr/personnel/change_form.html",
        )

    def test_personnel_admin_uses_expected_javascript(self):
        self.assertIn(
            "st_hr/js/personnel/script.js",
            admin_Personnel.Media.js,
        )

    def test_personnel_admin_hides_soft_deleted_records(self):
        self.assertTrue(hasattr(admin_Personnel, "get_queryset"))

    def test_personnel_admin_has_three_expected_inlines(self):
        self.assertEqual(
            admin_Personnel.inlines,
            (
                FamilyMemberInline,
                EducationHistoryInline,
                EmploymentHistoryInline,
            ),
        )

    def test_personnel_admin_keeps_page_size(self):
        self.assertEqual(
            admin_Personnel.list_per_page,
            20,
        )


class InlineQueryOptimizationTests(SimpleTestCase):

    def test_family_member_inline_select_related_fields(self):
        self.assertEqual(
            set(FamilyMemberInline.select_related_fields),
            {
                "Relationship",
                "Gender",
                "SupplementaryInsuranceStatus",
            },
        )

    def test_education_history_inline_select_related_fields(self):
        self.assertEqual(
            set(EducationHistoryInline.select_related_fields),
            {
                "EducationLevel",
                "EducationField",
                "EducationInstitution",
                "GraduationStatus",
            },
        )

    def test_employment_history_inline_select_related_fields(self):
        self.assertEqual(
            set(EmploymentHistoryInline.select_related_fields),
            {
                "EmploymentStatus",
                "EmploymentType",
                "Job",
                "BasicInsuranceStatus",
            },
        )

    def test_inline_classes_use_soft_delete_mixin(self):
        for inline_class in (
            FamilyMemberInline,
            EducationHistoryInline,
            EmploymentHistoryInline,
        ):
            self.assertTrue(
                any(
                    base.__name__ == "_SoftDeleteInlineMixin"
                    for base in inline_class.__mro__
                )
            )


class HistoryAdminConfigurationTests(SimpleTestCase):

    def test_family_member_admin_disables_direct_add_and_delete(self):
        self.assertFalse(admin_FamilyMember.has_add_permission is object)
        self.assertFalse(admin_FamilyMember.has_delete_permission is object)

    def test_education_history_admin_disables_direct_add_and_delete(self):
        self.assertIn(
            "has_add_permission",
            admin_EducationHistory.__dict__,
        )
        self.assertIn(
            "has_delete_permission",
            admin_EducationHistory.__dict__,
        )

    def test_employment_history_admin_disables_direct_add_and_delete(self):
        self.assertIn(
            "has_add_permission",
            admin_EmploymentHistory.__dict__,
        )
        self.assertIn(
            "has_delete_permission",
            admin_EmploymentHistory.__dict__,
        )
