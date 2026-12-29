# --- St_Hr\admin.py

import datetime as _dt
from collections.abc import Sequence
from typing import Any, cast

import jdatetime
from django.contrib import admin
from django.contrib.admin.utils import NestedObjects, display_for_value, quote
from django.core.cache import cache
from django.db import router, transaction
from django.db.models import Model, QuerySet
from django.urls import NoReverseMatch, reverse
from django.utils import timezone
from django.utils.html import format_html
from django.utils.safestring import mark_safe
from django.utils.text import capfirst
from jalali_date.admin import ModelAdminJalaliMixin

from App_Settings.admin import *
from App_Settings.widgets import *

from .models import (
    BasicInsuranceStatus,
    EducationHistory,
    EmploymentHistory,
    EmploymentStatus,
    EmploymentType,
    FamilyMember,
    Gender,
    GeographicDivision,
    LifeAndAccidentInsuranceStatus,
    Personnel,
    SupplementaryInsuranceStatus,
)

# ------------------------------------------------------------------------------------------

_DEFAULTS_CACHE_KEY = "st_hr:personnel:add_form_defaults"
_DEFAULTS_CACHE_TTL = 300
# ------------------------------------------------------------------------------------------


def _now_for_audit():
    return timezone.now().astimezone(timezone.get_current_timezone())


def _format_date_jalali(value, fmt: str = "%Y/%m/%d") -> str:
    """Render a DateField value as Jalali text for list_display columns."""
    if value is None or value == "":
        return "-"
    if isinstance(value, jdatetime.datetime):
        return value.strftime(fmt)
    if isinstance(value, jdatetime.date):
        return value.strftime(fmt)
    if isinstance(value, _dt.datetime):
        if value.tzinfo is not None:
            value = value.replace(tzinfo=None)
        return jdatetime.date.fromgregorian(date=value.date()).strftime(fmt)
    if isinstance(value, _dt.date):
        return jdatetime.date.fromgregorian(date=value).strftime(fmt)
    return str(value)


def _maybe_jalali(value):
    if value is None or value == "" or value == "—":
        return value

    if isinstance(value, _dt.time):
        return value.strftime("%H:%M:%S")

    if isinstance(value, jdatetime.datetime):
        return value.strftime("%Y/%m/%d %H:%M:%S")

    if isinstance(value, _dt.datetime):
        dt = value
        has_time = True
    elif isinstance(value, _dt.date):
        dt = _dt.datetime(value.year, value.month, value.day)
        has_time = False
    else:
        return value

    if dt.tzinfo is not None:
        try:
            dt = timezone.make_naive(
                dt,
                timezone.get_current_timezone(),
            )
        except (ValueError, TypeError):
            dt = dt.replace(tzinfo=None)

    fmt = "%Y/%m/%d %H:%M:%S" if has_time else "%Y/%m/%d"

    try:
        return jdatetime.datetime.fromgregorian(datetime=dt).strftime(fmt)
    except (ValueError, TypeError):
        return dt.strftime(fmt)


def _get_code_pk(model, code: str = "1") -> Any:
    return model.objects.filter(Code=code).values_list("pk", flat=True).first()


def _get_add_form_defaults() -> dict[str, Any]:
    defaults = cache.get(_DEFAULTS_CACHE_KEY)

    if defaults is not None:
        return defaults

    default_city = (
        GeographicDivision.objects.filter(Code="11111")
        .values_list("pk", flat=True)
        .first()
    )

    defaults = {
        "Gender": _get_code_pk(Gender),
        "BirthCity": default_city,
        "HomeCity": default_city,
        "EmploymentStatus": _get_code_pk(EmploymentStatus),
        "EmploymentType": _get_code_pk(EmploymentType),
        "BasicInsuranceStatus": _get_code_pk(BasicInsuranceStatus),
        "SupplementaryInsuranceStatus": _get_code_pk(SupplementaryInsuranceStatus),
        "LifeAndAccidentInsuranceStatus": _get_code_pk(LifeAndAccidentInsuranceStatus),
    }

    cache.set(
        _DEFAULTS_CACHE_KEY,
        defaults,
        _DEFAULTS_CACHE_TTL,
    )

    return defaults


def _related_field_display(field, value):
    """
    Resolve an old ForeignKey value to its display label.

    This is used only when constructing an audit/change message,
    not for normal changelist rendering.
    """
    queryset = getattr(field, "queryset", None)
    label_from_instance = getattr(field, "label_from_instance", None)

    if queryset is None or label_from_instance is None or value in (None, "", "—"):
        return value

    try:
        related_obj = queryset.model._default_manager.filter(pk=value).first()

        if related_obj is None:
            return "—"

        return label_from_instance(related_obj)

    except (
        TypeError,
        ValueError,
        queryset.model.DoesNotExist,
    ):
        return "—"


def _field_verbose_name(form, model, field_name):
    field = form.fields.get(field_name)

    if field is not None and field.label:
        return field.label

    try:
        return model._meta.get_field(field_name).verbose_name
    except Exception:
        return field_name


class _SoftDeleteInlineMixin:
    """
    Hide soft-deleted inline records and preload related display fields.
    """

    select_related_fields: tuple[str, ...] = ()

    def get_queryset(self, request):

        inline_admin = cast(admin.TabularInline, self)

        queryset = admin.TabularInline.get_queryset(
            inline_admin,
            request,
        ).filter(IsDeleted=False)

        if self.select_related_fields:
            queryset = queryset.select_related(*self.select_related_fields)

        return queryset


# ------------------------------------------------------------------------------------------
# ------------------------------------------------------------------------------------------


class FamilyMemberInline(
    _SoftDeleteInlineMixin,
    ModelAdminJalaliMixin,
    admin.TabularInline,
):
    model = FamilyMember

    select_related_fields = (
        "Relationship",
        "Gender",
        "SupplementaryInsuranceStatus",
    )

    fields = (
        "FirstName",
        "LastName",
        "NationalCode",
        "BirthDate",
        "Relationship",
        "Gender",
        "SupplementaryInsuranceStatus",
    )

    ordering = ["Relationship", "-BirthDate"]
    autocomplete_fields = ()
    can_delete = True
    show_change_link = False
    collapse = False
    extra = 0
    min_num = 0
    max_num = 5
    verbose_name = "اعضای خانواده"
    verbose_name_plural = "اعضای خانواده"


# ------------------------------------------------------------------------------------------


class EducationHistoryInline(
    _SoftDeleteInlineMixin,
    ModelAdminJalaliMixin,
    admin.TabularInline,
):
    model = EducationHistory

    select_related_fields = (
        "EducationLevel",
        "EducationField",
        "EducationInstitution",
        "GraduationStatus",
    )

    fields = (
        "EducationLevel",
        "EducationField",
        "EducationInstitution",
        "GradePointAverage",
        "EducationStartDate",
        "EducationEndDate",
        "GraduationStatus",
    )

    ordering = ["-EducationStartDate"]
    autocomplete_fields = ()
    can_delete = True
    show_change_link = False
    collapse = True
    extra = 0
    min_num = 0
    max_num = 5
    verbose_name = "سوابق تحصیلی"
    verbose_name_plural = "سوابق تحصیلی"


# ------------------------------------------------------------------------------------------


class EmploymentHistoryInline(
    _SoftDeleteInlineMixin,
    ModelAdminJalaliMixin,
    admin.TabularInline,
):
    model = EmploymentHistory

    select_related_fields = (
        "EmploymentStatus",
        "EmploymentType",
        "Job",
        "BasicInsuranceStatus",
    )

    fields = (
        "EmploymentStatus",
        "EmploymentType",
        "Job",
        "Workplace",
        "BasicInsuranceStatus",
        "EmploymentStartDate",
        "EmploymentEndDate",
    )

    ordering = ["-EmploymentStartDate"]
    autocomplete_fields = ()
    can_delete = True
    show_change_link = False
    collapse = True
    extra = 0
    min_num = 0
    max_num = 5
    verbose_name = "سوابق شغلی"
    verbose_name_plural = "سوابق شغلی"


# ------------------------------------------------------------------------------------------
# ------------------------------------------------------------------------------------------


@admin.register(Personnel)
class admin_Personnel(ModelAdminJalaliMixin, admin_BaseEntityMixin):

    change_form_template = "admin/st_hr/personnel/change_form.html"

    class Media:
        js = ("st_hr/js/personnel/script.js",)
        css = {"all": ("st_hr/css/personnel/style.css",)}

    inlines = (
        FamilyMemberInline,
        EducationHistoryInline,
        EmploymentHistoryInline,
    )

    list_display = (
        "ImageCol",
        "Name",
        "LastName",
        "NationalCode",
        "PersonnelCode",
        "EmploymentStatus_Caption",
        "EmploymentType",
        "Workplace",
        "Job",
        "Position",
    )

    list_display_links = (
        "ImageCol",
        "Name",
        "LastName",
    )

    search_fields = (
        "Name",
        "LastName",
        "FatherName",
        "NationalCode",
        "PersonnelCode",
        "IdNumber",
        "MobilePhone",
        "HomePhone",
        "EmploymentStatus__Title",
        "EmploymentType__Title",
        "Workplace__Title",
        "Job__Title",
        "Position__Title",
        "PersonnelCategory__Title",
        "WorkShift__Title",
    )

    list_filter = (
        "Gender",
        "EmploymentStatus",
        "EmploymentType",
    )

    autocomplete_fields = (
        "BirthCity",
        "HomeCity",
        "EmploymentStatus",
        "EmploymentType",
        "Workplace",
        "Job",
        "Position",
        "PersonnelCategory",
        "WorkShift",
    )

    readonly_fields = (
        "CreationTime_Caption",
        "LastModifiedTime_Caption",
        "CreatorUser_Caption",
        "LastModifierUser_Caption",
        "ImageCol",
    )

    list_select_related = (
        "Gender",
        "EmploymentStatus",
        "EmploymentType",
        "Workplace",
        "Job",
        "Position",
        "CreatorUser",
        "LastModifierUser",
    )

    ordering = ("LastName", "Name")
    list_per_page = 20

    fieldsets = (
        (
            "اطلاعات شناسنامه ای",
            {
                "classes": (
                    "admin-all-columns",
                    "admin-two-columns",
                ),
                "fields": (
                    "Name",
                    "LastName",
                    "Gender",
                    "FatherName",
                    "BirthDate",
                    "BirthCity",
                    "NationalCode",
                    "IdNumber",
                ),
            },
        ),
        (
            "اطلاعات شغلی",
            {
                "classes": (
                    "admin-all-columns",
                    "admin-two-columns",
                ),
                "fields": (
                    "EmploymentStatus",
                    "EmploymentType",
                    "EmploymentDate",
                    "TerminationDate",
                    "Workplace",
                    "Job",
                    "Position",
                    "PersonnelCategory",
                    "WorkShift",
                    "PersonnelCode",
                ),
            },
        ),
        (
            "اطلاعات تماس",
            {
                "classes": (
                    "admin-all-columns",
                    "admin-two-columns",
                ),
                "fields": (
                    "HomeCity",
                    "HomeAddress",
                    "HomePostalCode",
                    "MobilePhone",
                    "HomePhone",
                    "EmergencyPhone",
                    "Email",
                ),
            },
        ),
        (
            "اطلاعات بانکی",
            {
                "classes": (
                    "admin-all-columns",
                    "admin-two-columns",
                ),
                "fields": (
                    "BankAccountNumber",
                    "BankCardNumber",
                    "BankShebaNumber",
                ),
            },
        ),
        (
            "اطلاعات بیمه",
            {
                "classes": (
                    "admin-all-columns",
                    "admin-two-columns",
                ),
                "fields": (
                    "BasicInsuranceStatus",
                    "BasicInsuranceNumber",
                    "SupplementaryInsuranceStatus",
                    "SupplementaryInsuranceNumber",
                    "LifeAndAccidentInsuranceStatus",
                    "LifeAndAccidentInsuranceNumber",
                ),
            },
        ),
        (
            "تصاویر",
            {
                "classes": (
                    "admin-all-columns",
                    "admin-two-columns",
                ),
                "fields": (
                    "PersonnelImage",
                    "PersonnelSignImage",
                ),
            },
        ),
        (
            "فیلد های خودکار",
            {
                "classes": (
                    "admin-all-columns",
                    "admin-two-columns",
                    "collapse",
                ),
                "fields": (
                    "CreationTime_Caption",
                    "LastModifiedTime_Caption",
                    "CreatorUser_Caption",
                    "LastModifierUser_Caption",
                ),
            },
        ),
    )

    @admin.display(description="تصویر")
    def ImageCol(self, obj):
        return format_html(
            '<img src="{}" width="60" height="75" alt="" loading="lazy" />',
            obj.ImageUrl,
        )

    @admin.display(description="وضعیت اشتغال", ordering="EmploymentStatus__Title")
    def EmploymentStatus_Caption(self, obj):
        if obj.EmploymentStatus is None:
            return "-"
        return format_html(
            '<span class="status-badge" data-employment-code="{}">{}</span>',
            obj.EmploymentStatus.Code or "",
            obj.EmploymentStatus.Title,
        )

    def save_formset(self, request, form, formset, change):
        instances = formset.save(commit=False)
        now_gd = _now_for_audit()

        for instance in instances:
            if instance.CreationTime is None:
                instance.CreationTime = now_gd

            instance.LastModifiedTime = now_gd

            if instance.CreatorUser is None:
                instance.CreatorUser = request.user

            instance.LastModifierUser = request.user
            instance.save()

        for obj in formset.deleted_objects:
            obj.IsDeleted = True
            obj.LastModifiedTime = now_gd
            obj.LastModifierUser = request.user

            obj.save(
                update_fields=(
                    "IsDeleted",
                    "LastModifiedTime",
                    "LastModifierUser",
                )
            )

        formset.deleted_objects = []
        formset.save_m2m()

    def get_queryset(self, request):
        return super().get_queryset(request).filter(IsDeleted=False)

    def delete_model(self, request, obj):
        now_gd = _now_for_audit()

        with transaction.atomic():
            obj.IsDeleted = True
            obj.LastModifiedTime = now_gd
            obj.LastModifierUser = request.user

            obj.save(
                update_fields=(
                    "IsDeleted",
                    "LastModifiedTime",
                    "LastModifierUser",
                )
            )

            for related_accessor in (
                "familymember_Personnel",
                "educationhistory_Personnel",
                "employmenthistory_Personnel",
            ):
                getattr(obj, related_accessor).filter(IsDeleted=False).update(
                    IsDeleted=True,
                    LastModifiedTime=now_gd,
                    LastModifierUser=request.user,
                )

    def delete_queryset(self, request, queryset):
        now_gd = _now_for_audit()

        with transaction.atomic():
            pks = list(queryset.values_list("pk", flat=True))

            if not pks:
                return

            queryset.update(
                IsDeleted=True,
                LastModifiedTime=now_gd,
                LastModifierUser=request.user,
            )

            for child_model in (
                FamilyMember,
                EducationHistory,
                EmploymentHistory,
            ):
                child_model.objects.filter(
                    Personnel_id__in=pks,
                    IsDeleted=False,
                ).update(
                    IsDeleted=True,
                    LastModifiedTime=now_gd,
                    LastModifierUser=request.user,
                )

    def get_changeform_initial_data(
        self,
        request,
    ) -> dict[str, Any]:
        defaults = _get_add_form_defaults()

        initial: dict[str, Any] = {
            key: str(value) for key, value in defaults.items() if value is not None
        }

        initial["EmploymentDate"] = timezone.localdate()
        initial["HomeAddress"] = "تهران، "

        return initial

    def construct_change_message(  # type: ignore[override]
        self,
        request,
        form,
        formsets=None,
        add=False,
    ) -> str:

        sections: list[Any] = []
        changed_fields = form.changed_data

        if changed_fields:
            rows: list[Any] = []

            for field_name in changed_fields:
                field = form.fields.get(field_name)

                verbose_name = _field_verbose_name(
                    form,
                    self.model,
                    field_name,
                )

                old_value = form.initial.get(field_name, "—") or "—"
                new_value = form.cleaned_data.get(field_name, "—") or "—"

                old_value = _related_field_display(
                    field,
                    old_value,
                )

                old_value = _maybe_jalali(old_value)
                new_value = _maybe_jalali(new_value)

                rows.append(
                    format_html(
                        "<tr>"
                        "<td><strong>{}</strong></td>"
                        "<td>{}</td>"
                        "<td></td>"
                        "<td>{}</td>"
                        "</tr>",
                        verbose_name,
                        old_value,
                        new_value,
                    )
                )

            rows_html = mark_safe("".join(str(row) for row in rows))

            sections.append(
                format_html(
                    '<table style="width:100%; border-collapse:collapse;">'
                    "<thead>"
                    "<tr>"
                    "<th>فیلد</th>"
                    "<th>مقدار قبلی</th>"
                    "<th></th>"
                    "<th>مقدار جدید</th>"
                    "</tr>"
                    "</thead>"
                    "<tbody>{}</tbody>"
                    "</table>",
                    rows_html,
                )
            )

        else:
            sections.append(mark_safe("<p></p>"))

        if formsets:
            for formset in formsets:
                inline_model = getattr(formset, "model", None)

                if inline_model is None:
                    continue

                inline_title = inline_model._meta.verbose_name_plural
                inline_rows: list[Any] = []

                deleted_forms = getattr(
                    formset,
                    "deleted_forms",
                    [],
                )

                for deleted_form in deleted_forms:
                    inline_rows.append(
                        format_html(
                            "<tr>"
                            '<td colspan="4" style="color:red;">حذف: {}</td>'
                            "</tr>",
                            str(deleted_form.instance),
                        )
                    )

                for inline_form in formset.forms:
                    if inline_form in deleted_forms:
                        continue

                    if not inline_form.has_changed():
                        continue

                    for field_name in inline_form.changed_data:
                        field = inline_form.fields.get(field_name)

                        verbose_name = _field_verbose_name(
                            inline_form,
                            inline_model,
                            field_name,
                        )

                        if inline_form.instance._state.adding:
                            old_value = "—"
                            obj_repr = "جدید"
                        else:
                            old_value = inline_form.initial.get(
                                field_name,
                                "—",
                            )
                            obj_repr = str(inline_form.instance)

                        new_value = inline_form.cleaned_data.get(
                            field_name,
                            "—",
                        )

                        if old_value is None:
                            old_value = "—"

                        if new_value is None:
                            new_value = "—"

                        old_value = _related_field_display(
                            field,
                            old_value,
                        )

                        old_value = _maybe_jalali(old_value)
                        new_value = _maybe_jalali(new_value)

                        inline_rows.append(
                            format_html(
                                "<tr>"
                                "<td>{}</td>"
                                "<td><strong>{}</strong></td>"
                                "<td>{}</td>"
                                "<td>{}</td>"
                                "</tr>",
                                obj_repr,
                                verbose_name,
                                old_value,
                                new_value,
                            )
                        )

                if inline_rows:
                    inline_rows_html = mark_safe(
                        "".join(str(row) for row in inline_rows)
                    )

                    sections.append(
                        format_html(
                            "<h3 style='margin-top:20px;'>"
                            "تغییرات در {}</h3>"
                            '<table style="width:100%; border-collapse:collapse; '
                            'margin-top:10px;">'
                            "<thead>"
                            "<tr>"
                            "<th>ردیف</th>"
                            "<th>فیلد</th>"
                            "<th>مقدار قبلی</th>"
                            "<th>مقدار جدید</th>"
                            "</tr>"
                            "</thead>"
                            "<tbody>{}</tbody>"
                            "</table>",
                            inline_title,
                            inline_rows_html,
                        )
                    )

        return mark_safe(
            "<hr style='margin:20px 0;'>".join(str(section) for section in sections)
        )

    def get_deleted_objects(
        self,
        objs: Sequence[Model] | QuerySet,
        request,
    ):
        objects: list[Model] = list(objs)

        if not objects:
            return [], {}, set(), []

        using = router.db_for_write(objects[0]._meta.model)

        # NestedObjects.origin expects a Model or QuerySet,
        # not a list of models.
        collector = NestedObjects(
            using=using,
            origin=cast(Any, objects),
        )

        collector.collect(cast(Any, objects))

        root_ids = {(obj._meta.model, obj.pk) for obj in objects}

        perms_needed = set()

        def format_callback(obj: Model) -> str:
            model = obj.__class__
            opts = model._meta

            no_edit_link = "{}: {}".format(
                capfirst(opts.verbose_name),
                obj,
            )

            if not self.admin_site.is_registered(model):
                return no_edit_link

            if (model, obj.pk) in root_ids:
                model_admin = self.admin_site._registry.get(model)

                if model_admin is not None and not model_admin.has_delete_permission(
                    request, obj
                ):
                    perms_needed.add(opts.verbose_name)

            try:
                admin_url = reverse(
                    "{}:{}_{}_change".format(
                        self.admin_site.name,
                        opts.app_label,
                        opts.model_name,
                    ),
                    None,
                    (quote(obj.pk),),
                )
            except NoReverseMatch:
                return no_edit_link

            obj_display = display_for_value(
                str(obj),
                self.admin_site.empty_value_display,
            )

            return format_html(
                '{}: <a href="{}">{}</a>',
                capfirst(opts.verbose_name),
                admin_url,
                obj_display,
            )

        def build_filtered_tree(
            current_obj: Model,
            seen: set[tuple[type[Model], Any]],
        ) -> list[Any]:

            key = (
                current_obj._meta.model,
                current_obj.pk,
            )

            if key in seen:
                return []

            seen.add(key)

            if key not in root_ids and getattr(current_obj, "IsDeleted", False) is True:
                return []

            children: list[Any] = []

            for child in collector.edges.get(current_obj, ()):
                children.extend(build_filtered_tree(child, seen))

            result: list[Any] = [format_callback(current_obj)]

            if children:
                result.append(children)

            return result

        # NestedObjects uses None as the root node.
        # Cast is necessary because Django's type stubs
        # do not fully describe this internal structure.
        edges = cast(
            dict[Model | None, list[Model]],
            collector.edges,
        )

        deleted_objects: list[Any] = []

        for root in edges.get(None, ()):
            deleted_objects.extend(build_filtered_tree(root, set()))

        model_count = {}

        # Explicitly describe NestedObjects.model_objs
        # to prevent incorrect Pylance type inference.
        model_objects = cast(
            dict[type[Model], set[Model]],
            collector.model_objs,
        )

        for model, instances in model_objects.items():

            active_count = sum(
                1 for obj in instances if getattr(obj, "IsDeleted", False) is not True
            )

            if active_count:
                model_count[model._meta.verbose_name_plural] = active_count

        protected = [format_callback(obj) for obj in collector.protected]

        return (
            deleted_objects,
            model_count,
            perms_needed,
            protected,
        )


# ------------------------------------------------------------------------------------------
# ------------------------------------------------------------------------------------------


@admin.register(FamilyMember)
class admin_FamilyMember(
    ModelAdminJalaliMixin,
    admin_BaseEntityMixin,
):
    list_display = (
        "Personnel_Caption",
        "Relationship",
        "Gender",
        "FirstName",
        "LastName",
        "NationalCode",
        "BirthDate_Jalali",
        "SupplementaryInsuranceStatus",
    )

    list_display_links = (
        "Personnel_Caption",
        "Relationship",
        "Gender",
        "FirstName",
        "LastName",
        "NationalCode",
    )

    search_fields = (
        "Personnel__LastName",
        "FirstName",
        "LastName",
        "NationalCode",
        "BirthDate",
        "Relationship__Title",
        "Gender__Title",
        "SupplementaryInsuranceStatus__Title",
    )

    list_filter = (
        "Relationship",
        "Gender",
        "SupplementaryInsuranceStatus",
    )

    autocomplete_fields = (
        "Personnel",
        "Relationship",
        "SupplementaryInsuranceStatus",
    )

    readonly_fields = (
        "Personnel_Caption",
        "CreationTime_Caption",
        "LastModifiedTime_Caption",
        "CreatorUser_Caption",
        "LastModifierUser_Caption",
    )

    list_select_related = (
        "Personnel__Workplace",
        "Relationship",
        "Gender",
        "SupplementaryInsuranceStatus",
    )

    ordering = (
        "Personnel",
        "Relationship",
        "Gender",
        "FirstName",
    )

    list_per_page = 20
    actions = []

    fieldsets = (
        (
            "-",
            {
                "classes": (
                    "admin-all-columns",
                    "admin-one-columns",
                ),
                "fields": ("Personnel_Caption",),
            },
        ),
        (
            "-",
            {
                "classes": (
                    "admin-all-columns",
                    "admin-two-columns",
                ),
                "fields": (
                    "Relationship",
                    "Gender",
                ),
            },
        ),
        (
            "-",
            {
                "classes": (
                    "admin-all-columns",
                    "admin-two-columns",
                ),
                "fields": (
                    "FirstName",
                    "LastName",
                    "NationalCode",
                    "BirthDate",
                    "SupplementaryInsuranceStatus",
                ),
            },
        ),
        (
            "فیلد های خودکار",
            {
                "classes": (
                    "admin-all-columns",
                    "admin-two-columns",
                    "collapse",
                ),
                "fields": (
                    "CreationTime_Caption",
                    "LastModifiedTime_Caption",
                    "CreatorUser_Caption",
                    "LastModifierUser_Caption",
                ),
            },
        ),
    )

    @admin.display(description="تاریخ تولد", ordering="BirthDate")
    def BirthDate_Jalali(self, obj):
        return _format_date_jalali(obj.BirthDate)

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    @admin.display(description="سرپرست")
    def Personnel_Caption(self, obj):
        return str(obj.Personnel)


# ------------------------------------------------------------------------------------------


@admin.register(EducationHistory)
class admin_EducationHistory(
    ModelAdminJalaliMixin,
    admin_BaseEntityMixin,
):
    list_display = (
        "Personnel_Caption",
        "EducationLevel",
        "EducationField",
        "EducationInstitution",
        "GraduationStatus",
    )

    list_display_links = (
        "Personnel_Caption",
        "EducationLevel",
        "EducationField",
        "EducationInstitution",
    )

    search_fields = (
        "Personnel__LastName",
        "EducationLevel__Title",
        "EducationField__Title",
        "EducationInstitution__Title",
        "GraduationStatus__Title",
    )

    list_filter = (
        "EducationLevel",
        "GraduationStatus",
    )

    autocomplete_fields = (
        "Personnel",
        "EducationLevel",
        "EducationField",
        "EducationInstitution",
        "GraduationStatus",
    )

    readonly_fields = (
        "Personnel_Caption",
        "CreationTime_Caption",
        "LastModifiedTime_Caption",
        "CreatorUser_Caption",
        "LastModifierUser_Caption",
    )

    list_select_related = (
        "Personnel__Workplace",
        "EducationLevel",
        "EducationField",
        "EducationInstitution",
        "GraduationStatus",
    )

    ordering = (
        "Personnel",
        "-EducationStartDate",
    )

    list_per_page = 20
    actions = []

    fieldsets = (
        (
            "-",
            {
                "classes": (
                    "admin-all-columns",
                    "admin-one-columns",
                ),
                "fields": ("Personnel_Caption",),
            },
        ),
        (
            "-",
            {
                "classes": (
                    "admin-all-columns",
                    "admin-two-columns",
                ),
                "fields": (
                    "EducationLevel",
                    "EducationField",
                    "EducationInstitution",
                    "GradePointAverage",
                    "EducationStartDate",
                    "EducationEndDate",
                    "GraduationStatus",
                ),
            },
        ),
        (
            "فیلد های خودکار",
            {
                "classes": (
                    "admin-all-columns",
                    "admin-two-columns",
                    "collapse",
                ),
                "fields": (
                    "CreationTime_Caption",
                    "LastModifiedTime_Caption",
                    "CreatorUser_Caption",
                    "LastModifierUser_Caption",
                ),
            },
        ),
    )

    @admin.display(description="تاریخ شروع تحصیل", ordering="EducationStartDate")
    def EducationStartDate_Jalali(self, obj):
        return _format_date_jalali(obj.EducationStartDate)

    @admin.display(description="تاریخ پایان تحصیل", ordering="EducationEndDate")
    def EducationEndDate_Jalali(self, obj):
        return _format_date_jalali(obj.EducationEndDate)

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    @admin.display(description="پرونده پرسنلی")
    def Personnel_Caption(self, obj):
        return str(obj.Personnel)


# ------------------------------------------------------------------------------------------


@admin.register(EmploymentHistory)
class admin_EmploymentHistory(
    ModelAdminJalaliMixin,
    admin_BaseEntityMixin,
):
    list_display = (
        "Personnel_Caption",
        "EmploymentStatus",
        "EmploymentType",
        "Job",
        "Workplace",
        "EmploymentStartDate_Jalali",
        "EmploymentEndDate_Jalali",
    )

    list_display_links = (
        "Personnel_Caption",
        "EmploymentStatus",
        "EmploymentType",
        "Job",
        "Workplace",
    )

    search_fields = (
        "Personnel__LastName",
        "EmploymentStatus__Title",
        "EmploymentType__Title",
        "Job__Title",
        "Workplace",
        "BasicInsuranceStatus__Title",
    )

    list_filter = (
        "EmploymentStatus",
        "EmploymentType",
    )

    autocomplete_fields = (
        "Personnel",
        "EmploymentStatus",
        "EmploymentType",
        "Job",
        "BasicInsuranceStatus",
    )

    readonly_fields = (
        "Personnel_Caption",
        "CreationTime_Caption",
        "LastModifiedTime_Caption",
        "CreatorUser_Caption",
        "LastModifierUser_Caption",
    )

    list_select_related = (
        "Personnel__Workplace",
        "EmploymentStatus",
        "EmploymentType",
        "Job",
        "BasicInsuranceStatus",
    )

    ordering = (
        "Personnel",
        "-EmploymentStartDate",
    )

    list_per_page = 20
    actions = []

    fieldsets = (
        (
            "-",
            {
                "classes": (
                    "admin-all-columns",
                    "admin-one-columns",
                ),
                "fields": ("Personnel_Caption",),
            },
        ),
        (
            "-",
            {
                "classes": (
                    "admin-all-columns",
                    "admin-two-columns",
                ),
                "fields": (
                    "EmploymentStatus",
                    "EmploymentType",
                    "Job",
                    "Workplace",
                    "EmploymentStartDate",
                    "EmploymentEndDate",
                    "BasicInsuranceStatus",
                ),
            },
        ),
        (
            "فیلد های خودکار",
            {
                "classes": (
                    "admin-all-columns",
                    "admin-two-columns",
                    "collapse",
                ),
                "fields": (
                    "CreationTime_Caption",
                    "LastModifiedTime_Caption",
                    "CreatorUser_Caption",
                    "LastModifierUser_Caption",
                ),
            },
        ),
    )

    @admin.display(description="تاریخ استخدام", ordering="EmploymentStartDate")
    def EmploymentStartDate_Jalali(self, obj):
        return _format_date_jalali(obj.EmploymentStartDate)

    @admin.display(description="تاریخ قطع همکاری", ordering="EmploymentEndDate")
    def EmploymentEndDate_Jalali(self, obj):
        return _format_date_jalali(obj.EmploymentEndDate)

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    @admin.display(description="پرونده پرسنلی")
    def Personnel_Caption(self, obj):
        return str(obj.Personnel)


# ------------------------------------------------------------------------------------------
# ------------------------------------------------------------------------------------------
