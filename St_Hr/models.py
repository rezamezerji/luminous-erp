# --- St_Hr\models.py

from __future__ import annotations

import logging
import uuid
from typing import Final
from urllib.parse import urljoin

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models, router, transaction
from django.db.models import Q
from django.db.models.signals import post_delete, post_save, pre_save
from django.dispatch import receiver
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from App_Settings.functions import is_valid_national_code
from App_Settings.models import BaseEntityMixin, UserProxy
from St_BasicInformation.models import (
    BasicInsuranceStatus,
    EducationField,
    EducationInstitution,
    EducationLevel,
    EmploymentStatus,
    EmploymentType,
    FamilyRelationship,
    Gender,
    GeographicDivision,
    GraduationStatus,
    Job,
    LifeAndAccidentInsuranceStatus,
    PersonnelCategory,
    Position,
    SupplementaryInsuranceStatus,
    WorkPlaces,
    WorkShift,
)

logger = logging.getLogger(__name__)
# ------------------------------------------------------------------------------------------


_PERSIAN_DIGITS_TRANS: Final = str.maketrans(
    "۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩",
    "01234567890123456789",
)

_LIMIT_ACTIVE: Final[dict] = {"Status": True, "IsDeleted": False}
_LIMIT_ACTIVE_CITY: Final[dict] = {
    **_LIMIT_ACTIVE,
    "Type__Code": 4,
    "Code__startswith": "1",
}

_DEFAULT_PERSONNEL_IMAGE: Final[str] = "img.png"

_PERSONNEL_NORMALIZED_FIELDS: Final[tuple[str, ...]] = (
    "NationalCode",
    "IdNumber",
    "PersonnelCode",
    "HomePostalCode",
    "MobilePhone",
    "HomePhone",
    "EmergencyPhone",
    "BankAccountNumber",
    "BankCardNumber",
)

# ------------------------------------------------------------------------------------------


def _to_ascii_digits(value: str | None) -> str | None:
    """Convert Persian and Arabic-Indic digits to ASCII and strip whitespace."""
    if not value:
        return value
    return value.strip().translate(_PERSIAN_DIGITS_TRANS)


def _normalize_personnel_values(instance: Personnel) -> None:
    """Normalize digit-based Personnel fields and the IBAN representation."""
    for field_name in _PERSONNEL_NORMALIZED_FIELDS:
        setattr(
            instance,
            field_name,
            _to_ascii_digits(getattr(instance, field_name)),
        )

    if instance.BankShebaNumber:
        instance.BankShebaNumber = instance.BankShebaNumber.strip().upper()


def _raise_national_code_error(message: str) -> None:
    raise ValidationError({"NationalCode": message})


def _validate_national_code(value: str, message: str) -> None:
    if (
        len(value) != 10
        or not value.isascii()
        or not value.isdecimal()
        or not is_valid_national_code(value)
    ):
        _raise_national_code_error(message)


def _validate_numeric(
    value: str | None,
    field_name: str,
    message: str = "مقدار مجاز: فقط عدد.",
) -> None:
    if value and not value.isdecimal():
        raise ValidationError({field_name: message})


def _validate_mobile(value: str | None, field_name: str) -> None:
    if value and not (
        len(value) == 11 and value.isdecimal() and value.startswith("09")
    ):
        raise ValidationError(
            {field_name: "شماره موبایل باید با ۰۹ شروع شده و ۱۱ رقم باشد."}
        )


def _validate_postal_code(
    value: str | None,
    field_name: str = "HomePostalCode",
) -> None:
    if value and not (len(value) == 10 and value.isdecimal()):
        raise ValidationError({field_name: "کدپستی باید ۱۰ رقم باشد."})


def _validate_sheba(
    value: str | None,
    field_name: str = "BankShebaNumber",
) -> None:
    if value:
        normalized = value.strip().upper()
        if not (
            normalized.startswith("IR")
            and len(normalized) == 26
            and normalized[2:].isascii()
            and normalized[2:].isdecimal()
        ):
            raise ValidationError(
                {field_name: "شماره شبا معتبر نیست: شروع با IR و 24 رقم"}
            )


def _validate_not_in_future(value, field_name: str) -> None:
    if value and value > timezone.localdate():
        raise ValidationError({field_name: "تاریخ وارد شده نمی‌تواند در آینده باشد."})


def _fields_to_normalize(update_fields) -> set[str] | None:
    """
    Return fields that may safely be normalized for this save.

    None means all fields are being saved. An empty set means none of the
    normalized fields are included in update_fields.
    """
    if update_fields is None:
        return set(_PERSONNEL_NORMALIZED_FIELDS) | {"BankShebaNumber"}

    return set(update_fields).intersection(
        set(_PERSONNEL_NORMALIZED_FIELDS) | {"BankShebaNumber"}
    )


# ------------------------------------------------------------------------------------------
# ------------------------------------------------------------------------------------------


class Personnel(BaseEntityMixin, models.Model):

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    _old_personnel_image_name: str | None = None
    _old_personnel_sign_image_name: str | None = None

    Name = models.CharField(
        max_length=30,
        null=True,
        blank=True,
        verbose_name="نام",
    )

    LastName = models.CharField(
        max_length=50,
        null=True,
        blank=True,
        db_index=True,
        verbose_name="نام خانوادگی",
    )

    FatherName = models.CharField(
        max_length=30,
        null=True,
        blank=True,
        verbose_name="نام پدر",
    )

    Gender = models.ForeignKey(
        Gender,
        on_delete=models.PROTECT,
        limit_choices_to=_LIMIT_ACTIVE,
        null=True,
        blank=True,
        verbose_name="جنسیت",
        related_name="%(class)s_Gender",
    )

    BirthDate = models.DateField(
        null=True,
        blank=True,
        verbose_name="تاریخ تولد",
    )

    BirthCity = models.ForeignKey(
        GeographicDivision,
        on_delete=models.PROTECT,
        limit_choices_to=_LIMIT_ACTIVE_CITY,
        null=True,
        blank=True,
        verbose_name="شهر تولد",
        related_name="%(class)s_BirthCity",
    )

    NationalCode = models.CharField(
        max_length=10,
        null=True,
        blank=True,
        db_index=True,
        verbose_name="کد ملی",
    )

    IdNumber = models.CharField(
        max_length=10,
        null=True,
        blank=True,
        verbose_name="شماره شناسنامه",
    )

    EmploymentStatus = models.ForeignKey(
        EmploymentStatus,
        on_delete=models.PROTECT,
        limit_choices_to=_LIMIT_ACTIVE,
        null=True,
        blank=True,
        verbose_name="وضعیت اشتغال",
        related_name="%(class)s_EmploymentStatus",
    )

    EmploymentType = models.ForeignKey(
        EmploymentType,
        on_delete=models.PROTECT,
        limit_choices_to=_LIMIT_ACTIVE,
        null=True,
        blank=True,
        verbose_name="نوع استخدام",
        related_name="%(class)s_EmploymentType",
    )

    EmploymentDate = models.DateField(
        null=True,
        blank=True,
        verbose_name="تاریخ استخدام",
    )

    TerminationDate = models.DateField(
        null=True,
        blank=True,
        verbose_name="تاریخ قطع همکاری",
    )

    Workplace = models.ForeignKey(
        WorkPlaces,
        on_delete=models.PROTECT,
        limit_choices_to=_LIMIT_ACTIVE,
        null=True,
        blank=True,
        verbose_name="محل کار",
        related_name="%(class)s_Workplace",
    )

    Job = models.ForeignKey(
        Job,
        on_delete=models.PROTECT,
        limit_choices_to=_LIMIT_ACTIVE,
        null=True,
        blank=True,
        verbose_name="شغل",
        related_name="%(class)s_Job",
    )

    Position = models.ForeignKey(
        Position,
        on_delete=models.PROTECT,
        limit_choices_to=_LIMIT_ACTIVE,
        null=True,
        blank=True,
        verbose_name="سمت",
        related_name="%(class)s_Position",
    )

    PersonnelCategory = models.ForeignKey(
        PersonnelCategory,
        on_delete=models.PROTECT,
        limit_choices_to=_LIMIT_ACTIVE,
        null=True,
        blank=True,
        verbose_name="دسته بندی پرسنل",
        related_name="%(class)s_PersonnelCategory",
    )

    WorkShift = models.ForeignKey(
        WorkShift,
        on_delete=models.PROTECT,
        limit_choices_to=_LIMIT_ACTIVE,
        null=True,
        blank=True,
        verbose_name="شیفت",
        related_name="%(class)s_WorkShift",
    )

    PersonnelCode = models.CharField(
        max_length=10,
        null=True,
        blank=True,
        db_index=True,
        verbose_name="کد پرسنلی",
    )

    HomeCity = models.ForeignKey(
        GeographicDivision,
        on_delete=models.PROTECT,
        limit_choices_to=_LIMIT_ACTIVE_CITY,
        null=True,
        blank=True,
        verbose_name="شهر سکونت",
        related_name="%(class)s_HomeCity",
    )

    HomeAddress = models.TextField(
        null=True,
        blank=True,
        verbose_name="نشانی منزل",
    )

    HomePostalCode = models.CharField(
        max_length=10,
        null=True,
        blank=True,
        verbose_name="کدپستی",
    )

    MobilePhone = models.CharField(
        max_length=11,
        null=True,
        blank=True,
        db_index=True,
        verbose_name="تلفن همراه",
    )

    HomePhone = models.CharField(
        max_length=11,
        null=True,
        blank=True,
        verbose_name="تلفن ثابت",
    )

    EmergencyPhone = models.CharField(
        max_length=11,
        null=True,
        blank=True,
        verbose_name="تلفن ضروری",
    )

    Email = models.EmailField(
        null=True,
        blank=True,
        verbose_name="ایمیل",
    )

    BankAccountNumber = models.CharField(
        max_length=26,
        null=True,
        blank=True,
        verbose_name="شماره حساب",
    )

    BankCardNumber = models.CharField(
        max_length=16,
        null=True,
        blank=True,
        verbose_name="شماره کارت",
    )

    BankShebaNumber = models.CharField(
        max_length=26,
        null=True,
        blank=True,
        verbose_name="شماره شبا",
    )

    BasicInsuranceStatus = models.ForeignKey(
        BasicInsuranceStatus,
        on_delete=models.PROTECT,
        limit_choices_to=_LIMIT_ACTIVE,
        null=True,
        blank=True,
        verbose_name="وضعیت بیمه پایه",
        related_name="%(class)s_BasicInsuranceStatus",
    )

    SupplementaryInsuranceStatus = models.ForeignKey(
        SupplementaryInsuranceStatus,
        on_delete=models.PROTECT,
        limit_choices_to=_LIMIT_ACTIVE,
        null=True,
        blank=True,
        verbose_name="وضعیت بیمه تکمیلی",
        related_name="%(class)s_SupplementaryInsuranceStatus",
    )

    LifeAndAccidentInsuranceStatus = models.ForeignKey(
        LifeAndAccidentInsuranceStatus,
        on_delete=models.PROTECT,
        limit_choices_to=_LIMIT_ACTIVE,
        null=True,
        blank=True,
        verbose_name="وضعیت بیمه عمر و حوادث",
        related_name="%(class)s_LifeAndAccidentInsuranceStatus",
    )

    BasicInsuranceNumber = models.CharField(
        max_length=20,
        null=True,
        blank=True,
        verbose_name="شماره بیمه پایه",
    )

    SupplementaryInsuranceNumber = models.CharField(
        max_length=20,
        null=True,
        blank=True,
        verbose_name="شماره بیمه تکمیلی",
    )

    LifeAndAccidentInsuranceNumber = models.CharField(
        max_length=20,
        null=True,
        blank=True,
        verbose_name="شماره بیمه عمر و حوادث",
    )

    PersonnelImage = models.ImageField(
        upload_to="Attachments/St_Hr/Personnel/Image/",
        null=True,
        blank=True,
        verbose_name="تصویر پرسنل",
    )

    PersonnelSignImage = models.ImageField(
        upload_to="Attachments/St_Hr/Personnel/Sign/",
        null=True,
        blank=True,
        verbose_name="تصویر امضا",
    )

    User = models.ForeignKey(
        UserProxy,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="حساب کاربری",
        related_name="%(class)s_User",
    )

    class Meta(BaseEntityMixin.Meta):
        ordering = ("LastName", "Name")
        verbose_name = "پرونده پرسنلی"
        verbose_name_plural = "پرونده پرسنلی"
        indexes = [
            models.Index(fields=("IsDeleted", "LastName")),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=("NationalCode",),
                condition=Q(IsDeleted=False, NationalCode__gt=""),
                name="unique_active_personnel_national_code",
            ),
        ]

    def __str__(self) -> str:
        parts: list[str] = []

        if self.Name:
            parts.append(self.Name)

        if self.LastName:
            parts.append(self.LastName)

        if getattr(self, "Workplace_id", None):
            try:
                parts.append(f"({self.Workplace})")
            except WorkPlaces.DoesNotExist:
                pass

        return " ".join(parts) or f"Personnel {self.pk}"

    @property
    def ImageUrl(self) -> str:
        if self.PersonnelImage and self.PersonnelImage.name:
            return self.PersonnelImage.url
        return urljoin(settings.MEDIA_URL, _DEFAULT_PERSONNEL_IMAGE)

    def save(self, *args, **kwargs) -> None:
        """
        Normalize values without modifying fields excluded by update_fields.
        """
        update_fields = kwargs.get("update_fields")
        fields_to_normalize = _fields_to_normalize(update_fields)

        if fields_to_normalize is None:
            _normalize_personnel_values(self)
        elif fields_to_normalize:
            for field_name in fields_to_normalize:
                if field_name == "BankShebaNumber":
                    value = self.BankShebaNumber
                    if value:
                        self.BankShebaNumber = value.strip().upper()
                else:
                    setattr(
                        self,
                        field_name,
                        _to_ascii_digits(getattr(self, field_name)),
                    )

        super().save(*args, **kwargs)

    def clean(self) -> None:
        super().clean()

        _normalize_personnel_values(self)

        if self.NationalCode:
            _validate_national_code(
                self.NationalCode,
                "کد ملی وارد شده معتبر نیست!",
            )

            if not self.IsDeleted:
                duplicate = Personnel.objects.filter(
                    NationalCode=self.NationalCode,
                    IsDeleted=False,
                ).exclude(pk=self.pk)

                if duplicate.exists():
                    _raise_national_code_error("این کد ملی قبلاً ثبت شده است!")

        _validate_numeric(self.PersonnelCode, "PersonnelCode")
        _validate_numeric(self.IdNumber, "IdNumber")

        _validate_mobile(self.MobilePhone, "MobilePhone")
        _validate_postal_code(self.HomePostalCode)
        _validate_sheba(self.BankShebaNumber)

        _validate_not_in_future(self.BirthDate, "BirthDate")
        _validate_not_in_future(self.EmploymentDate, "EmploymentDate")
        _validate_not_in_future(self.TerminationDate, "TerminationDate")

        if (
            self.EmploymentDate
            and self.TerminationDate
            and self.TerminationDate < self.EmploymentDate
        ):
            raise ValidationError(
                {
                    "TerminationDate": (
                        "تاریخ قطع همکاری نمی‌تواند قبل از تاریخ استخدام باشد."
                    )
                }
            )


def _personnel_file_is_referenced(
    sender,
    file_name: str,
    using: str,
) -> bool:
    """
    Check both image fields on every Personnel row before deleting a file.

    Do not exclude the current Personnel row: the same file may be assigned
    to both image fields on that row.
    """
    if not file_name:
        return False

    return (
        sender.objects.using(using)
        .filter(Q(PersonnelImage=file_name) | Q(PersonnelSignImage=file_name))
        .exists()
    )


def _delete_personnel_file_after_commit(
    sender,
    file_field,
    file_name: str | None,
    using: str,
) -> None:
    """Delete an unreferenced file only after the database transaction commits."""
    if not file_name:
        return

    storage = file_field.storage

    def delete_if_unused() -> None:
        if _personnel_file_is_referenced(
            sender=sender,
            file_name=file_name,
            using=using,
        ):
            return

        try:
            storage.delete(file_name)
        except Exception:
            logger.exception("Failed to delete an unused Personnel attachment.")

    transaction.on_commit(
        delete_if_unused,
        using=using,
        robust=True,
    )


@receiver(pre_save, sender=Personnel)
def _personnel_pre_save_cache_old_files(
    sender,
    instance: Personnel,
    using,
    update_fields=None,
    **kwargs,
) -> None:
    """Cache old image names only when an image field may be changed."""
    instance._old_personnel_image_name = None
    instance._old_personnel_sign_image_name = None

    if instance._state.adding:
        return

    if update_fields is not None:
        image_fields = {"PersonnelImage", "PersonnelSignImage"}
        if not image_fields.intersection(update_fields):
            return

    old = (
        sender.objects.using(using)
        .filter(pk=instance.pk)
        .values("PersonnelImage", "PersonnelSignImage")
        .first()
    )

    if old is None:
        return

    instance._old_personnel_image_name = old["PersonnelImage"]
    instance._old_personnel_sign_image_name = old["PersonnelSignImage"]


@receiver(post_save, sender=Personnel)
def _personnel_post_save_delete_replaced_files(
    sender,
    instance: Personnel,
    using,
    **kwargs,
) -> None:
    """Schedule cleanup of replaced images after a successful transaction."""
    old_new_pairs = (
        (
            getattr(instance, "_old_personnel_image_name", None),
            instance.PersonnelImage,
        ),
        (
            getattr(instance, "_old_personnel_sign_image_name", None),
            instance.PersonnelSignImage,
        ),
    )

    for old_name, new_field in old_new_pairs:
        new_name = getattr(new_field, "name", None)

        if old_name and old_name != new_name:
            field_file = sender._meta.get_field(
                "PersonnelImage"
                if old_name == getattr(instance, "_old_personnel_image_name", None)
                else "PersonnelSignImage"
            )
            _delete_personnel_file_after_commit(
                sender=sender,
                file_field=field_file,
                file_name=old_name,
                using=using,
            )


@receiver(post_delete, sender=Personnel)
def _personnel_post_delete_files(
    sender,
    instance: Personnel,
    using,
    **kwargs,
) -> None:
    """Schedule image cleanup after the Personnel deletion commits."""
    for field_name in ("PersonnelImage", "PersonnelSignImage"):
        field_file = getattr(instance, field_name)
        file_name = getattr(field_file, "name", None)

        if file_name:
            _delete_personnel_file_after_commit(
                sender=sender,
                file_field=field_file.field,
                file_name=file_name,
                using=using,
            )


# ------------------------------------------------------------------------------------------
# ------------------------------------------------------------------------------------------


class FamilyMember(BaseEntityMixin, models.Model):

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    Personnel = models.ForeignKey(
        Personnel,
        on_delete=models.CASCADE,
        related_name="%(class)s_Personnel",
        related_query_name="%(class)s_Personnel",
        verbose_name="سرپرست",
    )

    FirstName = models.CharField(max_length=30, verbose_name="نام")
    LastName = models.CharField(max_length=30, verbose_name="نام خانوادگی")

    NationalCode = models.CharField(
        max_length=10,
        db_index=True,
        verbose_name="کد ملی",
    )

    BirthDate = models.DateField(
        null=True,
        blank=True,
        verbose_name="تاریخ تولد",
    )

    BirthCity = models.ForeignKey(
        GeographicDivision,
        on_delete=models.PROTECT,
        limit_choices_to=_LIMIT_ACTIVE_CITY,
        null=True,
        blank=True,
        related_name="%(class)s_BirthCity",
        related_query_name="%(class)s_BirthCity",
        verbose_name="شهر تولد",
    )

    FatherName = models.CharField(
        max_length=30,
        blank=True,
        verbose_name="نام پدر",
    )

    Relationship = models.ForeignKey(
        FamilyRelationship,
        on_delete=models.PROTECT,
        limit_choices_to=_LIMIT_ACTIVE,
        related_name="%(class)s_Relationship",
        related_query_name="%(class)s_Relationship",
        verbose_name="نسبت",
    )

    Gender = models.ForeignKey(
        Gender,
        on_delete=models.PROTECT,
        limit_choices_to=_LIMIT_ACTIVE,
        related_name="%(class)s_Gender",
        related_query_name="%(class)s_Gender",
        verbose_name="جنسیت",
    )

    SupplementaryInsuranceStatus = models.ForeignKey(
        SupplementaryInsuranceStatus,
        on_delete=models.PROTECT,
        limit_choices_to=_LIMIT_ACTIVE,
        null=True,
        blank=True,
        related_name="%(class)s_SupplementaryInsuranceStatus",
        related_query_name="%(class)s_SupplementaryInsuranceStatus",
        verbose_name="وضعیت بیمه تکمیلی",
    )

    class Meta(BaseEntityMixin.Meta):
        verbose_name = "عضو خانواده"
        verbose_name_plural = "اعضای خانواده"
        ordering = ("LastName", "FirstName")
        constraints = [
            models.UniqueConstraint(
                fields=("NationalCode",),
                condition=Q(IsDeleted=False, NationalCode__gt=""),
                name="unique_active_family_member_national_code",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.FirstName} {self.LastName}".strip()

    def save(self, *args, **kwargs) -> None:
        update_fields = kwargs.get("update_fields")
        if update_fields is None or "NationalCode" in update_fields:
            self.NationalCode = _to_ascii_digits(self.NationalCode)
        super().save(*args, **kwargs)

    def clean(self) -> None:
        super().clean()

        self.NationalCode = _to_ascii_digits(self.NationalCode)

        if not self.NationalCode:
            return

        _validate_national_code(
            self.NationalCode,
            "کد ملی وارد شده معتبر نیست.",
        )

        if self.IsDeleted:
            return

        if Personnel.objects.filter(
            NationalCode=self.NationalCode,
            IsDeleted=False,
        ).exists():
            _raise_national_code_error("این کد ملی متعلق به یکی از پرسنل است.")

        duplicate = FamilyMember.objects.filter(
            NationalCode=self.NationalCode,
            IsDeleted=False,
        ).exclude(pk=self.pk)

        if duplicate.exists():
            _raise_national_code_error("این کد ملی قبلاً برای عضو دیگری ثبت شده است.")


# ------------------------------------------------------------------------------------------
# ------------------------------------------------------------------------------------------


class EducationHistory(BaseEntityMixin, models.Model):

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    Personnel = models.ForeignKey(
        Personnel,
        on_delete=models.CASCADE,
        related_name="%(class)s_Personnel",
        related_query_name="%(class)s_Personnel",
        verbose_name="پرونده پرسنلی",
    )

    EducationLevel = models.ForeignKey(
        EducationLevel,
        on_delete=models.PROTECT,
        limit_choices_to=_LIMIT_ACTIVE,
        related_name="%(class)s_EducationLevel",
        related_query_name="%(class)s_EducationLevel",
        verbose_name="مقطع تحصیلی",
    )

    EducationField = models.ForeignKey(
        EducationField,
        on_delete=models.PROTECT,
        limit_choices_to=_LIMIT_ACTIVE,
        related_name="%(class)s_EducationField",
        related_query_name="%(class)s_EducationField",
        verbose_name="رشته گرایش تحصیلی",
    )

    EducationInstitution = models.ForeignKey(
        EducationInstitution,
        on_delete=models.PROTECT,
        limit_choices_to=_LIMIT_ACTIVE,
        related_name="%(class)s_EducationInstitution",
        related_query_name="%(class)s_EducationInstitution",
        verbose_name="محل تحصیل",
    )

    GradePointAverage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[
            MinValueValidator(0),
            MaxValueValidator(20),
        ],
        verbose_name="معدل",
    )

    EducationStartDate = models.DateField(
        null=True,
        blank=True,
        verbose_name="تاریخ شروع تحصیل",
    )

    EducationEndDate = models.DateField(
        null=True,
        blank=True,
        verbose_name="تاریخ پایان تحصیل",
    )

    ThesisTitle = models.CharField(
        max_length=500,
        blank=True,
        verbose_name="عنوان رساله / پایان نامه / پروژه",
    )

    GraduationStatus = models.ForeignKey(
        GraduationStatus,
        on_delete=models.PROTECT,
        limit_choices_to=_LIMIT_ACTIVE,
        related_name="%(class)s_GraduationStatus",
        related_query_name="%(class)s_GraduationStatus",
        verbose_name="وضعیت فارغ التحصیلی",
    )

    class Meta(BaseEntityMixin.Meta):
        verbose_name = "سوابق تحصیلی"
        verbose_name_plural = "سوابق تحصیلی"
        ordering = ("-EducationStartDate",)

    def __str__(self) -> str:
        return (
            " - ".join(
                str(value)
                for value in (
                    self.EducationLevel,
                    self.EducationField,
                    self.EducationInstitution,
                )
                if value
            )
            or f"سوابق تحصیلی"
        )

    def clean(self) -> None:
        super().clean()

        if (
            self.EducationStartDate
            and self.EducationEndDate
            and self.EducationEndDate < self.EducationStartDate
        ):
            raise ValidationError(
                {
                    "EducationEndDate": (
                        "تاریخ پایان تحصیل نمی‌تواند قبل از تاریخ شروع باشد."
                    )
                }
            )


# ------------------------------------------------------------------------------------------
# ------------------------------------------------------------------------------------------


class EmploymentHistory(BaseEntityMixin, models.Model):

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    Personnel = models.ForeignKey(
        Personnel,
        on_delete=models.CASCADE,
        related_name="%(class)s_Personnel",
        related_query_name="%(class)s_Personnel",
        verbose_name="پرونده پرسنلی",
    )

    EmploymentStatus = models.ForeignKey(
        EmploymentStatus,
        on_delete=models.PROTECT,
        limit_choices_to=_LIMIT_ACTIVE,
        related_name="%(class)s_EmploymentStatus",
        related_query_name="%(class)s_EmploymentStatus",
        verbose_name="وضعیت اشتغال",
    )

    EmploymentType = models.ForeignKey(
        EmploymentType,
        on_delete=models.PROTECT,
        limit_choices_to=_LIMIT_ACTIVE,
        related_name="%(class)s_EmploymentType",
        related_query_name="%(class)s_EmploymentType",
        verbose_name="نوع استخدام",
    )

    Job = models.ForeignKey(
        Job,
        on_delete=models.PROTECT,
        limit_choices_to=_LIMIT_ACTIVE,
        null=True,
        blank=True,
        related_name="%(class)s_Job",
        related_query_name="%(class)s_Job",
        verbose_name="عنوان شغل",
    )

    Workplace = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        verbose_name="محل کار",
    )

    BasicInsuranceStatus = models.ForeignKey(
        BasicInsuranceStatus,
        on_delete=models.PROTECT,
        limit_choices_to=_LIMIT_ACTIVE,
        null=True,
        blank=True,
        related_name="%(class)s_BasicInsuranceStatus",
        related_query_name="%(class)s_BasicInsuranceStatus",
        verbose_name="وضعیت بیمه پایه",
    )

    EmploymentStartDate = models.DateField(
        null=True,
        blank=True,
        verbose_name="تاریخ استخدام",
    )

    EmploymentEndDate = models.DateField(
        null=True,
        blank=True,
        verbose_name="تاریخ قطع همکاری",
    )

    class Meta(BaseEntityMixin.Meta):
        verbose_name = "سوابق شغلی"
        verbose_name_plural = "سوابق شغلی"
        ordering = ("-EmploymentStartDate",)

    def __str__(self) -> str:
        return (
            " - ".join(str(value) for value in (self.Workplace, self.Job) if value)
            or f"سوابق شغلی"
        )

    def clean(self) -> None:
        super().clean()

        if (
            self.EmploymentStartDate
            and self.EmploymentEndDate
            and self.EmploymentEndDate < self.EmploymentStartDate
        ):
            raise ValidationError(
                {
                    "EmploymentEndDate": (
                        "تاریخ پایان همکاری نمی‌تواند قبل از تاریخ شروع باشد."
                    )
                }
            )


# ------------------------------------------------------------------------------------------
# ------------------------------------------------------------------------------------------
