import logging
from urllib.parse import urljoin

from django.conf import settings
from django.contrib.auth.models import Group, User
from django.core.cache import cache
from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
from django.db import DEFAULT_DB_ALIAS, models, transaction
from django.db.models import Q
from django.db.models.signals import post_delete, post_save, pre_save
from django.dispatch import receiver
from django.utils.deconstruct import deconstructible
from django_jalali.db import models as jmodels

# ------------------------------------------------------------------------------------------

logger = logging.getLogger(__name__)

_STATICSTRINGS_IMAGE_FIELDS = (
    "CompanyLogo_Image",
    "LetterHeader_Image",
    "ManagerSign_Image",
)

# ------------------------------------------------------------------------------------------


@deconstructible
class FileSizeValidator:
    """Validate an uploaded file's maximum size in megabytes."""

    def __init__(self, max_size_mb):
        self.max_size_mb = max_size_mb

    def __call__(self, value):
        if value.size > self.max_size_mb * 1024 * 1024:
            raise ValidationError(
                f"حداکثر حجم مجاز برای فایل پیوست: {self.max_size_mb} MB"
            )

    def __eq__(self, other):
        return (
            isinstance(other, FileSizeValidator)
            and self.max_size_mb == other.max_size_mb
        )


class MainEntityMixin(models.Model):
    """Common fields for main lookup/configuration entities."""

    Title = models.CharField(
        max_length=200,
        db_index=True,
        verbose_name="عنوان",
    )
    Code = models.CharField(
        max_length=20,
        null=True,
        blank=True,
        verbose_name="کد",
    )
    Order = models.IntegerField(
        null=True,
        blank=True,
        verbose_name="ترتیب",
    )
    Status = models.BooleanField(
        default=True,
        blank=True,
        verbose_name="وضعیت",
    )
    IsDeleted = models.BooleanField(
        default=False,
        null=True,
        blank=True,
        verbose_name="حذف منطقی",
    )

    CreationTime = jmodels.jDateTimeField(
        null=True,
        blank=True,
        verbose_name="زمان ایجاد",
    )
    LastModifiedTime = jmodels.jDateTimeField(
        null=True,
        blank=True,
        verbose_name="زمان آخرین ویرایش",
    )
    CreatorUser = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        related_name="%(class)s_CreatorUser",
        related_query_name="%(class)s_CreatorUser",
        null=True,
        blank=True,
        verbose_name="کاربر ایجاد کننده",
    )
    LastModifierUser = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        related_name="%(class)s_LastModifierUser",
        related_query_name="%(class)s_LastModifierUser",
        null=True,
        blank=True,
        verbose_name="آخرین کاربر ویرایش کننده",
    )

    class Meta:
        abstract = True
        ordering = ("Order",)

    def __str__(self):
        return self.Title


class ForeignKeyEntityMixin(models.Model):
    """Common fields for foreign-key lookup entities."""

    Title = models.CharField(
        max_length=200,
        db_index=True,
        verbose_name="عنوان",
    )
    Code = models.CharField(
        max_length=20,
        null=True,
        blank=True,
        verbose_name="کد",
    )
    Order = models.IntegerField(
        null=True,
        blank=True,
        verbose_name="ترتیب",
    )
    Status = models.BooleanField(
        default=True,
        blank=True,
        verbose_name="وضعیت",
    )
    IsDeleted = models.BooleanField(
        default=False,
        null=True,
        blank=True,
        verbose_name="حذف منطقی",
    )

    class Meta:
        abstract = True
        ordering = ("Order",)

    def __str__(self):
        return self.Title


class BaseEntityMixin(models.Model):
    """Common audit and validation fields for base entities."""

    numeric_validator = RegexValidator(
        regex=r"^\d+$",
        message="لطفا فقط عدد وارد کنید.",
        code="invalid_number",
    )
    numeric_len_10_validator = RegexValidator(
        regex=r"^\d{10}$",
        message="لطفا ده رقم عدد وارد کنید.",
        code="invalid_number",
    )

    IsDeleted = models.BooleanField(
        default=False,
        null=True,
        blank=True,
        verbose_name="حذف منطقی",
    )

    CreationTime = jmodels.jDateTimeField(
        null=True,
        blank=True,
        verbose_name="زمان ایجاد",
    )
    LastModifiedTime = jmodels.jDateTimeField(
        null=True,
        blank=True,
        verbose_name="زمان آخرین ویرایش",
    )
    CreatorUser = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        related_name="%(class)s_CreatorUser",
        related_query_name="%(class)s_CreatorUser",
        null=True,
        blank=True,
        verbose_name="کاربر ایجاد کننده",
    )
    LastModifierUser = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        related_name="%(class)s_LastModifierUser",
        related_query_name="%(class)s_LastModifierUser",
        null=True,
        blank=True,
        verbose_name="آخرین کاربر ویرایش کننده",
    )

    class Meta:
        abstract = True


# ------------------------------------------------------------------------------------------
class QuoteOfDay(MainEntityMixin, models.Model):
    Title = models.TextField(
        unique=True,
        max_length=2000,
        db_index=True,
        verbose_name="عنوان",
    )

    class Meta(MainEntityMixin.Meta):
        verbose_name = "سخن روز"
        verbose_name_plural = "سخن روز"


# ------------------------------------------------------------------------------------------
class StaticStrings(ForeignKeyEntityMixin, models.Model):
    # --------------------------------------
    SystemTitle = models.CharField(
        max_length=200,
        null=True,
        blank=True,
        verbose_name="عنوان سامانه",
    )
    # --------------------------------------
    CompanyTitle = models.CharField(
        max_length=200,
        null=True,
        blank=True,
        verbose_name="عنوان شرکت",
    )
    CompanyTitle_Line1 = models.CharField(
        max_length=100,
        null=True,
        blank=True,
        verbose_name="عنوان شرکت - خط اول",
    )
    CompanyTitle_Line2 = models.CharField(
        max_length=100,
        null=True,
        blank=True,
        verbose_name="عنوان شرکت - خط دوم",
    )
    CompanyTitle_Line3 = models.CharField(
        max_length=100,
        null=True,
        blank=True,
        verbose_name="عنوان شرکت - خط سوم",
    )
    CompanyLogo_Image = models.ImageField(
        null=True,
        blank=True,
        upload_to="Attachments/App_Settings/StaticStrings/CompanyLogo_Image/",
        verbose_name="لوگو شرکت",
    )
    # --------------------------------------
    LoginPageMessages = models.TextField(
        max_length=2000,
        null=True,
        blank=True,
        verbose_name="پیام های صفحه ورود",
    )
    # --------------------------------------
    LetterHeader_Image = models.ImageField(
        null=True,
        blank=True,
        upload_to="Attachments/App_Settings/StaticStrings/LetterHeader_Image/",
        verbose_name="تصویر هدر نامه",
    )
    LetterHeader_Text = models.TextField(
        max_length=200,
        null=True,
        blank=True,
        verbose_name="متن هدر نامه",
    )
    LetterFooter_Text = models.TextField(
        max_length=200,
        null=True,
        blank=True,
        verbose_name="متن فوتر نامه",
    )
    LetterStaticNumber = models.CharField(
        max_length=10,
        null=True,
        blank=True,
        verbose_name="شماره ثابت نامه",
    )
    LetterStaticString = models.CharField(
        max_length=5,
        null=True,
        blank=True,
        verbose_name="حروف ثابت نامه",
    )

    # --------------------------------------
    ManagerName = models.CharField(
        max_length=100,
        null=True,
        blank=True,
        verbose_name="نام مدیر",
    )
    ManagerTitle = models.CharField(
        max_length=100,
        null=True,
        blank=True,
        verbose_name="عنوان مدیر",
    )
    ManagerSign_Image = models.ImageField(
        null=True,
        blank=True,
        upload_to="Attachments/App_Settings/StaticStrings/ManagerSign_Image/",
        verbose_name="امضا مدیر",
    )
    # --------------------------------------

    class Meta(ForeignKeyEntityMixin.Meta):
        verbose_name = "عناوین ثابت"
        verbose_name_plural = "عناوین ثابت"

    @property
    def CompanyLogo_Image_Url(self):
        """Return the company logo URL or the configured media fallback."""
        if self.CompanyLogo_Image and self.CompanyLogo_Image.name:
            return getattr(self.CompanyLogo_Image, "url", "")

        media_url = settings.MEDIA_URL or "/media/"
        return urljoin(f"{media_url.rstrip('/')}/", "img.png")


def _get_file_name(value):
    """Return a FieldFile's stored name without requiring a local filesystem."""
    return getattr(value, "name", None) or None


def _schedule_staticstrings_file_delete(
    *,
    sender,
    field_name,
    file_name,
    using,
):
    """Delete an old file only after commit and only if it is no longer used.

    Storage APIs are used instead of ``os.remove``/``FieldFile.path`` so this
    also works with non-local storage backends.
    """
    if not file_name:
        return

    storage = sender._meta.get_field(field_name).storage

    def delete_if_unreferenced():
        try:
            references = Q()
            for image_field_name in _STATICSTRINGS_IMAGE_FIELDS:
                references |= Q(**{image_field_name: file_name})

            still_referenced = (
                sender._base_manager.using(using).filter(references).exists()
            )
            if not still_referenced:
                storage.delete(file_name)

        except Exception:

            logger.exception(
                "StaticStrings file cleanup failed: field=%s",
                field_name,
            )

    transaction.on_commit(
        delete_if_unreferenced,
        using=using,
        robust=True,
    )


@receiver(pre_save, sender=StaticStrings)
def StaticStrings_cache_old_files(
    sender, instance, using=None, update_fields=None, **kwargs
):
    """Capture previous image names only for image fields being saved."""
    instance._old_staticstrings_files = {}

    if not instance.pk:
        return

    using = using or DEFAULT_DB_ALIAS
    fields_to_check = (
        set(_STATICSTRINGS_IMAGE_FIELDS)
        if update_fields is None
        else set(update_fields).intersection(_STATICSTRINGS_IMAGE_FIELDS)
    )

    if not fields_to_check:
        return

    old_values = (
        sender._base_manager.using(using)
        .filter(pk=instance.pk)
        .values(*fields_to_check)
        .first()
    )
    if old_values is None:
        return

    instance._old_staticstrings_files = {
        field_name: old_values.get(field_name) for field_name in fields_to_check
    }


@receiver(post_save, sender=StaticStrings)
def StaticStrings_delete_replaced_files(sender, instance, using=None, **kwargs):
    """Schedule replaced images for safe deletion after transaction commit."""
    using = using or DEFAULT_DB_ALIAS
    old_files = getattr(instance, "_old_staticstrings_files", {})
    instance._old_staticstrings_files = {}

    scheduled = set()
    for field_name, old_file_name in old_files.items():
        new_file_name = _get_file_name(getattr(instance, field_name, None))

        if not old_file_name or old_file_name == new_file_name:
            continue

        storage = sender._meta.get_field(field_name).storage
        key = (id(storage), old_file_name)
        if key in scheduled:
            continue

        scheduled.add(key)
        _schedule_staticstrings_file_delete(
            sender=sender,
            field_name=field_name,
            file_name=old_file_name,
            using=using,
        )


@receiver(post_delete, sender=StaticStrings)
def StaticStrings_delete_files_on_delete(sender, instance, using=None, **kwargs):
    """Schedule images for deletion after the row deletion is committed."""
    using = using or DEFAULT_DB_ALIAS
    scheduled = set()

    for field_name in _STATICSTRINGS_IMAGE_FIELDS:
        file_name = _get_file_name(getattr(instance, field_name, None))
        if not file_name:
            continue

        storage = sender._meta.get_field(field_name).storage
        key = (id(storage), file_name)
        if key in scheduled:
            continue

        scheduled.add(key)
        _schedule_staticstrings_file_delete(
            sender=sender,
            field_name=field_name,
            file_name=file_name,
            using=using,
        )


@receiver(post_save, sender=StaticStrings)
def _static_strings_invalidate_cache_on_save(sender, **kwargs):
    cache.delete("app_settings:static_strings")
    cache.delete("app_settings:staticstrings_api")


@receiver(post_delete, sender=StaticStrings)
def _static_strings_invalidate_cache_on_delete(sender, **kwargs):
    cache.delete("app_settings:static_strings")
    cache.delete("app_settings:staticstrings_api")


# ------------------------------------------------------------------------------------------
class UserProxy(User):
    class Meta:
        proxy = True
        app_label = "App_Settings"
        verbose_name = "کاربران"
        verbose_name_plural = "کاربران"

    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.username})"


# ------------------------------------------------------------------------------------------
class GroupProxy(Group):
    class Meta:
        proxy = True
        app_label = "App_Settings"
        verbose_name = "دسترسی ها"
        verbose_name_plural = "دسترسی ها"


# ------------------------------------------------------------------------------------------
