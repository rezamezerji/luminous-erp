# --- St_BasicInformation\admin.py

from django.contrib import admin
from django.utils.html import format_html

from App_Settings.admin import admin_ForeignKeyEntityMixin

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


# ------------------------------------------------------------------------------------------
@admin.register(GeographicDivision)
class admin_GeographicDivision(admin_ForeignKeyEntityMixin):
    list_per_page = 20

    list_display = (
        "tree_title",
        "Type",
        "Code",
        "Order",
        "Status",
    )

    list_display_links = ("tree_title",)

    list_select_related = ("Type", "Parent")

    ordering = ("Code",)

    list_filter = ("Parent",)

    fieldsets = (
        (
            "-",
            {
                "classes": ("admin-all-columns",),
                "fields": (
                    "Title",
                    "Parent",
                    "Type",
                    "Code",
                    "Order",
                    "Status",
                ),
            },
        ),
    )

    @admin.display(description="عنوان")
    def tree_title(self, obj):
        return format_html(
            "{}{}",
            "\u00a0" * (obj.depth * 8),
            obj.Title,
        )


# ------------------------------------------------------------------------------------------
@admin.register(EmploymentStatus)
class admin_EmploymentStatus(admin_ForeignKeyEntityMixin):
    pass


@admin.register(EmploymentType)
class admin_EmploymentType(admin_ForeignKeyEntityMixin):
    pass


@admin.register(Job)
class admin_Job(admin_ForeignKeyEntityMixin):
    pass


@admin.register(Position)
class admin_Position(admin_ForeignKeyEntityMixin):
    pass


@admin.register(PersonnelCategory)
class admin_PersonnelCategory(admin_ForeignKeyEntityMixin):
    pass


@admin.register(WorkShift)
class admin_WorkShift(admin_ForeignKeyEntityMixin):
    pass


# ------------------------------------------------------------------------------------------
@admin.register(BasicInsuranceStatus)
class admin_BasicInsuranceStatus(admin_ForeignKeyEntityMixin):
    pass


@admin.register(SupplementaryInsuranceStatus)
class admin_SupplementaryInsuranceStatus(admin_ForeignKeyEntityMixin):
    pass


@admin.register(LifeAndAccidentInsuranceStatus)
class admin_LifeAndAccidentInsuranceStatus(admin_ForeignKeyEntityMixin):
    pass


# ------------------------------------------------------------------------------------------
@admin.register(WorkPlaces)
class admin_WorkPlaces(admin_ForeignKeyEntityMixin):
    list_per_page = 20

    list_display = (
        "tree_title",
        "Code",
        "Order",
        "Status",
    )

    list_display_links = ("tree_title",)

    ordering = ("Code",)

    list_filter = ()

    fieldsets = (
        (
            "-",
            {
                "classes": ("admin-all-columns",),
                "fields": (
                    "Title",
                    "Parent",
                    "Code",
                    "Order",
                    "Status",
                ),
            },
        ),
    )

    @admin.display(description="عنوان")
    def tree_title(self, obj):
        return format_html(
            "{}{}",
            "\u00a0" * (obj.depth * 8),
            obj.Title,
        )


# ------------------------------------------------------------------------------------------
@admin.register(FamilyRelationship)
class admin_FamilyRelationship(admin_ForeignKeyEntityMixin):
    pass


# ------------------------------------------------------------------------------------------
@admin.register(EducationLevel)
class admin_EducationLevel(admin_ForeignKeyEntityMixin):
    pass


@admin.register(EducationGroup)
class admin_EducationGroup(admin_ForeignKeyEntityMixin):
    pass


@admin.register(EducationField)
class admin_EducationField(admin_ForeignKeyEntityMixin):
    list_display = (
        "Title",
        "Group",
        "Code",
        "Order",
        "Status",
    )

    list_select_related = ("Group",)

    fieldsets = (
        (
            "-",
            {
                "classes": ("admin-all-columns", "admin-two-columns"),
                "fields": (
                    "Title",
                    "Group",
                    "Code",
                    "Order",
                    "Status",
                ),
            },
        ),
    )


@admin.register(EducationInstitutionType)
class admin_EducationInstitutionType(admin_ForeignKeyEntityMixin):
    pass


@admin.register(EducationInstitution)
class admin_EducationInstitution(admin_ForeignKeyEntityMixin):
    list_display = (
        "Title",
        "InstitutionType",
        "Code",
        "Order",
        "Status",
    )

    list_select_related = ("InstitutionType",)

    fieldsets = (
        (
            "-",
            {
                "classes": ("admin-all-columns", "admin-two-columns"),
                "fields": (
                    "Title",
                    "InstitutionType",
                    "Code",
                    "Order",
                    "Status",
                ),
            },
        ),
    )


@admin.register(GraduationStatus)
class admin_GraduationStatus(admin_ForeignKeyEntityMixin):
    pass


# ------------------------------------------------------------------------------------------
