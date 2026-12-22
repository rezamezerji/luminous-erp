# --- St_BasicInformation\models.py

from django.db import models

from App_Settings.models import ForeignKeyEntityMixin
from St_Infrastructure.models import AshkhasHoghoghi


# ------------------------------------------------------------------------------------------
class GeographicDivisionType(ForeignKeyEntityMixin, models.Model):
    class Meta(ForeignKeyEntityMixin.Meta):
        verbose_name = "نوع تقسیمات جغرافیایی"
        verbose_name_plural = "نوع تقسیمات جغرافیایی"


class GeographicDivision(ForeignKeyEntityMixin, models.Model):
    Type = models.ForeignKey(
        GeographicDivisionType,
        on_delete=models.DO_NOTHING,
        limit_choices_to={
            "Status": True,
            "IsDeleted": False,
        },
        null=True,
        blank=True,
        related_name="%(class)s_Type",
        related_query_name="%(class)s_Type",
        verbose_name="نوع",
    )

    Parent = models.ForeignKey(
        "self",
        on_delete=models.DO_NOTHING,
        limit_choices_to={
            "Status": True,
            "IsDeleted": False,
        },
        null=True,
        blank=True,
        related_name="%(class)s_Parent",
        related_query_name="%(class)s_Parent",
        verbose_name="پدر سلسله مراتبی",
    )

    @property
    def depth(self) -> int:
        """
        Return the number of ancestors of this geographic division.

        A visited set prevents an invalid circular parent relationship
        from causing an infinite loop.
        """
        level = 0
        current = self

        seen: set[int] = set()

        if current.pk is not None:
            seen.add(current.pk)

        while True:
            parent = current.Parent

            if parent is None:
                break

            parent_id = parent.pk

            if parent_id is None or parent_id in seen:
                break

            seen.add(parent_id)
            level += 1
            current = parent

        return level

    class Meta(ForeignKeyEntityMixin.Meta):
        verbose_name = "تقسیمات جغرافیایی"
        verbose_name_plural = "تقسیمات جغرافیایی"
        ordering = ("Title",)


# ------------------------------------------------------------------------------------------
class EmploymentStatus(ForeignKeyEntityMixin, models.Model):
    class Meta(ForeignKeyEntityMixin.Meta):
        verbose_name = "وضعیت استخدام"
        verbose_name_plural = "وضعیت استخدام"


class EmploymentType(ForeignKeyEntityMixin, models.Model):
    class Meta(ForeignKeyEntityMixin.Meta):
        verbose_name = "نوع استخدام"
        verbose_name_plural = "نوع استخدام"


class Gender(ForeignKeyEntityMixin, models.Model):
    class Meta(ForeignKeyEntityMixin.Meta):
        verbose_name = "جنسیت"
        verbose_name_plural = "جنسیت"


class Job(ForeignKeyEntityMixin, models.Model):
    class Meta(ForeignKeyEntityMixin.Meta):
        verbose_name = "شغل"
        verbose_name_plural = "شغل"


class Position(ForeignKeyEntityMixin, models.Model):
    class Meta(ForeignKeyEntityMixin.Meta):
        verbose_name = "سمت"
        verbose_name_plural = "سمت"


class PersonnelCategory(ForeignKeyEntityMixin, models.Model):
    class Meta(ForeignKeyEntityMixin.Meta):
        verbose_name = "دسته بندی پرسنل"
        verbose_name_plural = "دسته بندی پرسنل"


class WorkShift(ForeignKeyEntityMixin, models.Model):
    class Meta(ForeignKeyEntityMixin.Meta):
        verbose_name = "شیفت"
        verbose_name_plural = "شیفت"


# ------------------------------------------------------------------------------------------
class BasicInsuranceStatus(ForeignKeyEntityMixin, models.Model):
    class Meta(ForeignKeyEntityMixin.Meta):
        verbose_name = "وضعیت بیمه پایه"
        verbose_name_plural = "وضعیت بیمه پایه"


class SupplementaryInsuranceStatus(ForeignKeyEntityMixin, models.Model):
    class Meta(ForeignKeyEntityMixin.Meta):
        verbose_name = "وضعیت بیمه تکمیلی"
        verbose_name_plural = "وضعیت بیمه تکمیلی"


class LifeAndAccidentInsuranceStatus(ForeignKeyEntityMixin, models.Model):
    class Meta(ForeignKeyEntityMixin.Meta):
        verbose_name = "وضعیت بیمه عمر و حوادث"
        verbose_name_plural = "وضعیت بیمه عمر و حوادث"


# ------------------------------------------------------------------------------------------
class WorkPlaces(AshkhasHoghoghi):
    class Meta(AshkhasHoghoghi.Meta):
        proxy = True
        verbose_name = "محل کار"
        verbose_name_plural = "محل کار"


# ------------------------------------------------------------------------------------------
class FamilyRelationship(ForeignKeyEntityMixin, models.Model):
    class Meta(ForeignKeyEntityMixin.Meta):
        verbose_name = "نسبت اعضای خانواده"
        verbose_name_plural = "نسبت اعضای خانواده"


# ------------------------------------------------------------------------------------------
class EducationLevel(ForeignKeyEntityMixin, models.Model):
    class Meta(ForeignKeyEntityMixin.Meta):
        verbose_name = "مقطع تحصیلی"
        verbose_name_plural = "مقطع تحصیلی"


class EducationGroup(ForeignKeyEntityMixin, models.Model):
    class Meta(ForeignKeyEntityMixin.Meta):
        verbose_name = "گروه تحصیلی"
        verbose_name_plural = "گروه تحصیلی"


class EducationField(ForeignKeyEntityMixin, models.Model):
    Group = models.ForeignKey(
        EducationGroup,
        on_delete=models.DO_NOTHING,
        limit_choices_to={
            "Status": True,
            "IsDeleted": False,
        },
        verbose_name="گروه تحصیلی",
        related_name="EducationFields",
    )

    class Meta(ForeignKeyEntityMixin.Meta):
        verbose_name = "رشته گرایش تحصیلی"
        verbose_name_plural = "رشته گرایش تحصیلی"


class EducationInstitutionType(ForeignKeyEntityMixin, models.Model):
    class Meta(ForeignKeyEntityMixin.Meta):
        verbose_name = "نوع محل تحصیل"
        verbose_name_plural = "نوع محل تحصیل"


class EducationInstitution(ForeignKeyEntityMixin, models.Model):
    InstitutionType = models.ForeignKey(
        EducationInstitutionType,
        on_delete=models.DO_NOTHING,
        limit_choices_to={
            "Status": True,
            "IsDeleted": False,
        },
        verbose_name="نوع محل تحصیل",
        related_name="EducationInstitutions",
    )

    class Meta(ForeignKeyEntityMixin.Meta):
        verbose_name = "محل تحصیل"
        verbose_name_plural = "محل تحصیل"


class GraduationStatus(ForeignKeyEntityMixin, models.Model):
    class Meta(ForeignKeyEntityMixin.Meta):
        verbose_name = "وضعیت فارغ التحصیلی"
        verbose_name_plural = "وضعیت فارغ التحصیلی"
# ------------------------------------------------------------------------------------------
