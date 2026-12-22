
import tempfile
from pathlib import Path
from unittest.mock import patch

from django.contrib import admin
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import transaction
from django.test import RequestFactory, TestCase, override_settings
from django.urls import reverse

from .models import (
    BaseEntityMixin,
    FileSizeValidator,
    QuoteOfDay,
    StaticStrings,
    UserProxy,
)
from .admin import admin_QuoteOfDay, admin_StaticStrings


User = get_user_model()


class AppSettingsModelTests(TestCase):

    def test_quote_string(self):
        quote = QuoteOfDay.objects.create(Title="Test quote")
        self.assertEqual(str(quote), "Test quote")

    def test_staticstrings_string(self):
        item = StaticStrings.objects.create(Title="Test config")
        self.assertEqual(str(item), "Test config")

    def test_company_logo_fallback_url(self):
        item = StaticStrings(Title="Test config")

        with override_settings(MEDIA_URL="/test-media/"):
            self.assertEqual(
                item.CompanyLogo_Image_Url,
                "/test-media/img.png",
            )

    def test_ten_digit_validator(self):
        validator = BaseEntityMixin.numeric_len_10_validator

        validator("1234567890")

        for value in (
            "123456789",
            "12345678901",
            "12345abcde",
            "",
        ):
            with self.subTest(value=value):
                with self.assertRaises(ValidationError):
                    validator(value)

    def test_file_size_validator(self):
        validator = FileSizeValidator(max_size_mb=1)

        validator(type("File", (), {"size": 1024})())

        with self.assertRaises(ValidationError):
            validator(
                type(
                    "File",
                    (),
                    {"size": 1024 * 1024 + 1},
                )()
            )

    def test_models_are_registered_in_admin(self):
        self.assertIn(QuoteOfDay, admin.site._registry)
        self.assertIn(StaticStrings, admin.site._registry)
        self.assertIn(UserProxy, admin.site._registry)


class StaticStringsFileTests(TestCase):

    def setUp(self):
        super().setUp()

        self.temp_media = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_media.cleanup)

        self.media_override = override_settings(
            MEDIA_ROOT=Path(self.temp_media.name)
        )
        self.media_override.enable()
        self.addCleanup(self.media_override.disable)

    @staticmethod
    def make_file(name):
        return SimpleUploadedFile(
            name,
            b"test-image-content",
            content_type="image/png",
        )

    def create_item(self):
        item = StaticStrings(
            Title="Test configuration",
            CompanyLogo_Image=self.make_file("logo.png"),
        )
        item.save()
        return item

    def test_replace_logo_deletes_old_file_after_commit(self):
        item = self.create_item()

        old_path = Path(item.CompanyLogo_Image.path)
        self.assertTrue(old_path.exists())

        with self.captureOnCommitCallbacks(execute=True):
            item.CompanyLogo_Image = self.make_file("new-logo.png")
            item.save(update_fields=["CompanyLogo_Image"])

        self.assertFalse(old_path.exists())
        self.assertTrue(
            Path(item.CompanyLogo_Image.path).exists()
        )

    def test_clear_logo_deletes_old_file_after_commit(self):
        item = self.create_item()
        old_path = Path(item.CompanyLogo_Image.path)

        with self.captureOnCommitCallbacks(execute=True):
            item.CompanyLogo_Image = None
            item.save(update_fields=["CompanyLogo_Image"])

        item.refresh_from_db()

        self.assertFalse(item.CompanyLogo_Image)
        self.assertFalse(old_path.exists())

    def test_delete_record_deletes_its_image(self):
        item = self.create_item()
        image_path = Path(item.CompanyLogo_Image.path)

        with self.captureOnCommitCallbacks(execute=True):
            item.delete()

        self.assertFalse(image_path.exists())

    def test_shared_image_is_not_deleted_while_referenced(self):
        first = self.create_item()
        shared_name = first.CompanyLogo_Image.name
        shared_path = Path(first.CompanyLogo_Image.path)

        second = StaticStrings(
            Title="Second configuration",
            CompanyLogo_Image=shared_name,
        )
        second.save()

        with self.captureOnCommitCallbacks(execute=True):
            first.delete()

        self.assertTrue(shared_path.exists())

        with self.captureOnCommitCallbacks(execute=True):
            second.delete()

        self.assertFalse(shared_path.exists())

    def test_rollback_does_not_delete_old_image(self):
        item = self.create_item()
        old_name = item.CompanyLogo_Image.name
        old_path = Path(item.CompanyLogo_Image.path)

        with self.assertRaises(RuntimeError):
            with transaction.atomic():
                item.CompanyLogo_Image = self.make_file(
                    "replacement.png"
                )
                item.save(update_fields=["CompanyLogo_Image"])

                raise RuntimeError("Simulated rollback")

        item.refresh_from_db()

        self.assertEqual(item.CompanyLogo_Image.name, old_name)
        self.assertTrue(old_path.exists())


class AppSettingsAdminTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_superuser(
            username="test_admin",
            email="admin@example.test",
            password="Test-password-12345",
        )

        self.factory = RequestFactory()
        self.request = self.factory.get("/admin/")
        self.request.user = self.user

    def test_admin_registration(self):
        self.assertIsInstance(
            admin.site._registry[QuoteOfDay],
            admin_QuoteOfDay,
        )
        self.assertIsInstance(
            admin.site._registry[StaticStrings],
            admin_StaticStrings,
        )

    def test_quote_admin_hides_deleted_records(self):
        active = QuoteOfDay.objects.create(
            Title="Active quote"
        )
        deleted = QuoteOfDay.objects.create(
            Title="Deleted quote",
            IsDeleted=True,
        )

        model_admin = admin.site._registry[QuoteOfDay]

        ids = set(
            model_admin.get_queryset(
                self.request
            ).values_list("pk", flat=True)
        )

        self.assertIn(active.pk, ids)
        self.assertNotIn(deleted.pk, ids)

    def test_staticstrings_admin_hides_deleted_records(self):
        active = StaticStrings.objects.create(
            Title="Active configuration"
        )
        deleted = StaticStrings.objects.create(
            Title="Deleted configuration",
            IsDeleted=True,
        )

        model_admin = admin.site._registry[StaticStrings]

        ids = set(
            model_admin.get_queryset(
                self.request
            ).values_list("pk", flat=True)
        )

        self.assertIn(active.pk, ids)
        self.assertNotIn(deleted.pk, ids)

    def test_admin_save_sets_audit_fields(self):
        quote = QuoteOfDay(Title="Audit test")

        model_admin = admin_QuoteOfDay(
            QuoteOfDay,
            admin.site,
        )

        model_admin.save_model(
            self.request,
            quote,
            form=None,
            change=False,
        )

        quote.refresh_from_db()

        self.assertEqual(
            quote.CreatorUser_id,
            self.user.pk,
        )
        self.assertEqual(
            quote.LastModifierUser_id,
            self.user.pk,
        )
        self.assertIsNotNone(quote.CreationTime)
        self.assertIsNotNone(quote.LastModifiedTime)

    def test_bulk_soft_delete(self):
        quote = QuoteOfDay.objects.create(
            Title="Bulk delete test"
        )

        model_admin = admin_QuoteOfDay(
            QuoteOfDay,
            admin.site,
        )

        model_admin.delete_queryset(
            self.request,
            QuoteOfDay.objects.filter(pk=quote.pk),
        )

        quote.refresh_from_db()

        self.assertTrue(quote.IsDeleted)
        self.assertEqual(
            quote.LastModifierUser_id,
            self.user.pk,
        )

    def test_enable_disable_actions(self):
        quote = QuoteOfDay.objects.create(
            Title="Status test",
            Status=True,
        )

        model_admin = admin_QuoteOfDay(
            QuoteOfDay,
            admin.site,
        )

        queryset = QuoteOfDay.objects.filter(pk=quote.pk)

        with patch.object(model_admin, "message_user"):
            model_admin.disable_selected(
                self.request,
                queryset,
            )

        quote.refresh_from_db()
        self.assertFalse(quote.Status)

        with patch.object(model_admin, "message_user"):
            model_admin.enable_selected(
                self.request,
                queryset,
            )

        quote.refresh_from_db()
        self.assertTrue(quote.Status)

    def test_staticstrings_add_delete_permissions(self):
        model_admin = admin.site._registry[StaticStrings]

        self.assertFalse(
            model_admin.has_add_permission(self.request)
        )
        self.assertFalse(
            model_admin.has_delete_permission(self.request)
        )


class AppSettingsAdminPageTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_superuser(
            username="http_test_admin",
            email="http@example.test",
            password="Test-password-12345",
        )
        self.client.force_login(self.user)

    def test_quote_admin_page(self):
        url = reverse(
            f"admin:{QuoteOfDay._meta.app_label}_"
            f"{QuoteOfDay._meta.model_name}_changelist"
        )

        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

    def test_staticstrings_admin_page(self):
        url = reverse(
            f"admin:{StaticStrings._meta.app_label}_"
            f"{StaticStrings._meta.model_name}_changelist"
        )

        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
