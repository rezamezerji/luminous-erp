import json
import logging
from datetime import datetime
from typing import Any

from django import forms
from django.contrib import admin, messages
from django.contrib.admin.models import CHANGE, LogEntry
from django.contrib.auth import get_user_model
from django.contrib.auth.admin import GroupAdmin as DefaultGroupAdmin
from django.contrib.auth.admin import UserAdmin as DefaultUserAdmin
from django.contrib.auth.models import Group, User
from django.contrib.contenttypes.models import ContentType
from django.contrib.sites.models import Site
from django.core.exceptions import FieldDoesNotExist
from django.db import models, transaction
from django.shortcuts import render
from django.utils import timezone
from django.utils.html import format_html

from .forms import GroupSelectionForm
from .models import GroupProxy, QuoteOfDay, StaticStrings, UserProxy
from .widgets import BooleanRadioSelect, BooleanSelect_IsDeleted

logger = logging.getLogger(__name__)
User = get_user_model()

# ----------------------------------------------------------------------

# ----------------------------------------------------------------------


def _now_for_audit() -> datetime:
    """Return the current aware datetime in the active project timezone."""
    return timezone.now().astimezone(timezone.get_current_timezone())


def _has_model_field(obj: Any, field_name: str) -> bool:
    """Return whether a concrete or reverse model field exists."""
    try:
        obj._meta.get_field(field_name)
    except FieldDoesNotExist:
        return False
    return True


def _model_field_names(model: type[models.Model]) -> set[str]:
    """Return concrete field names for a model."""
    return {field.name for field in model._meta.concrete_fields}


def _apply_audit_fields(
    obj: models.Model,
    user: Any,
    *,
    now: datetime | None = None,
) -> list[str]:
    """Populate available audit fields and return their names."""
    now = now or _now_for_audit()
    update_fields: list[str] = []

    if _has_model_field(obj, "CreatorUser"):
        if getattr(obj, "CreatorUser_id", None) is None:
            setattr(obj, "CreatorUser", user)
            update_fields.append("CreatorUser")

    if _has_model_field(obj, "LastModifierUser"):
        setattr(obj, "LastModifierUser", user)
        update_fields.append("LastModifierUser")

    if _has_model_field(obj, "CreationTime"):
        if getattr(obj, "CreationTime", None) is None:
            setattr(obj, "CreationTime", now)
            update_fields.append("CreationTime")

    if _has_model_field(obj, "LastModifiedTime"):
        setattr(obj, "LastModifiedTime", now)
        update_fields.append("LastModifiedTime")

    return update_fields


def _soft_delete_children(
    parent_queryset: models.QuerySet,
    user: Any,
    now: datetime,
) -> int:
    """
    Soft-delete reverse-FK children in one UPDATE when the expected
    SampleChild_Parent relation exists.

    QuerySet.update() intentionally bypasses model save() methods and
    signals. Verify child-model behavior before relying on this operation.
    """
    model = parent_queryset.model

    try:
        relation = model._meta.get_field("SampleChild_Parent")
    except FieldDoesNotExist:
        logger.warning(
            "Master-detail child relation not found: model=%s relation=%s",
            model.__name__,
            "SampleChild_Parent",
        )
        return 0

    if not relation.one_to_many:
        logger.warning(
            "Master-detail relation is not a reverse ForeignKey: model=%s",
            model.__name__,
        )
        return 0

    child_model = relation.related_model
    parent_field_name = relation.field.name

    child_queryset = child_model._default_manager.filter(
        **{f"{parent_field_name}__in": parent_queryset.values("pk")}
    )

    child_field_names = _model_field_names(child_model)

    update_values: dict[str, Any] = {}

    if "IsDeleted" in child_field_names:
        update_values["IsDeleted"] = True

    if "LastModifiedTime" in child_field_names:
        update_values["LastModifiedTime"] = now

    if "LastModifierUser" in child_field_names:
        update_values["LastModifierUser"] = user

    if not update_values:
        logger.warning(
            "Master-detail child model has no supported soft-delete "
            "or audit fields: model=%s",
            child_model.__name__,
        )
        return 0

    if "IsDeleted" in child_field_names:
        child_queryset = child_queryset.filter(IsDeleted=False)

    return child_queryset.update(**update_values)


class _AuditAdminMixin(admin.ModelAdmin):
    """Shared audit captions and parent-model audit handling."""

    @admin.display(description="زمان ایجاد")
    def CreationTime_Caption(self, obj):
        value = getattr(obj, "CreationTime", None)
        return value.strftime("%Y/%m/%d - %H:%M:%S") if value else "-"

    @admin.display(description="زمان آخرین ویرایش")
    def LastModifiedTime_Caption(self, obj):
        value = getattr(obj, "LastModifiedTime", None)
        return value.strftime("%Y/%m/%d - %H:%M:%S") if value else "-"

    @admin.display(description="کاربر ایجاد کننده")
    def CreatorUser_Caption(self, obj):
        user = getattr(obj, "CreatorUser", None)

        if not user:
            return "-"

        return f"{user.first_name} {user.last_name}".strip() or user.get_username()

    @admin.display(description="آخرین کاربر ویرایش کننده")
    def LastModifierUser_Caption(self, obj):
        user = getattr(obj, "LastModifierUser", None)

        if not user:
            return "-"

        return f"{user.first_name} {user.last_name}".strip() or user.get_username()

    def save_model(self, request, obj, form, change) -> None:
        try:
            _apply_audit_fields(obj, request.user)

            super().save_model(request, obj, form, change)

            # --- logger.debug(
            # ---     "Admin save completed: model=%s pk=%s change=%s user_id=%s",
            # ---     obj.__class__.__name__,
            # ---     obj.pk,
            # ---     change,
            # ---     request.user.pk,
            # --- )

        except Exception:
            logger.exception(
                "Admin save failed: model=%s pk=%s change=%s user_id=%s",
                obj.__class__.__name__,
                obj.pk,
                change,
                getattr(request.user, "pk", None),
            )
            raise

    def get_queryset(self, request):
        queryset = super().get_queryset(request)

        select_related_fields = [
            field_name
            for field_name in ("CreatorUser", "LastModifierUser")
            if _has_model_field(queryset.model, field_name)
        ]

        if select_related_fields:
            queryset = queryset.select_related(*select_related_fields)

        if _has_model_field(queryset.model, "IsDeleted"):
            queryset = queryset.filter(IsDeleted=False)

        return queryset


class _MainEntityAdminOptions:
    """Common admin presentation for MainEntityMixin-based models."""

    list_display = ("Title", "Code", "Order", "Status")
    list_display_links = ("Title", "Code", "Order", "Status")
    list_per_page = 20
    ordering = ("Order",)
    search_fields = ("Title", "Code")
    list_filter = ("Status",)

    readonly_fields = (
        "CreationTime_Caption",
        "LastModifiedTime_Caption",
        "CreatorUser_Caption",
        "LastModifierUser_Caption",
    )

    exclude = ()
    prepopulated_fields = {}
    filter_horizontal = ()
    list_select_related = True
    inlines = []
    formfield_overrides = {}

    fieldsets = (
        (
            "فیلد های اصلی",
            {
                "classes": ("admin-all-columns",),
                "fields": ("Title", "Code", "Order", "Status"),
            },
        ),
        (
            "فیلد های خودکار",
            {
                "classes": (
                    "admin-two-columns",
                    "admin-all-columns",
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

    class Media:
        js = ()


class _SoftDeleteAdminMixin(admin.ModelAdmin):
    """Shared soft-delete and activation actions."""

    actions = (
        "delete_selected",
        "disable_selected",
        "enable_selected",
    )

    def delete_model(self, request, obj):
        """Soft-delete one object and update available audit fields."""
        now = _now_for_audit()

        obj.IsDeleted = True
        update_fields = ["IsDeleted"]

        if _has_model_field(obj, "LastModifiedTime"):
            obj.LastModifiedTime = now
            update_fields.append("LastModifiedTime")

        if _has_model_field(obj, "LastModifierUser"):
            obj.LastModifierUser = request.user
            update_fields.append("LastModifierUser")

        obj.save(update_fields=update_fields)

        # --- logger.info(
        # ---     "Admin soft-delete completed: model=%s pk=%s user_id=%s",
        # ---     obj.__class__.__name__,
        # ---     obj.pk,
        # ---     request.user.pk,
        # --- )

    def delete_queryset(self, request, queryset):
        """Bulk soft-delete selected objects."""
        now = _now_for_audit()

        field_names = _model_field_names(queryset.model)

        update_values: dict[str, Any] = {
            "IsDeleted": True,
        }

        if "LastModifiedTime" in field_names:
            update_values["LastModifiedTime"] = now

        if "LastModifierUser" in field_names:
            update_values["LastModifierUser"] = request.user

        try:
            with transaction.atomic():
                updated = queryset.update(**update_values)

            # --- logger.info(
            # ---     "Admin bulk soft-delete completed: model=%s " "updated=%s user_id=%s",
            # ---     queryset.model.__name__,
            # ---     updated,
            # ---     request.user.pk,
            # --- )

        except Exception:
            logger.exception(
                "Admin bulk soft-delete failed: model=%s user_id=%s",
                queryset.model.__name__,
                request.user.pk,
            )
            raise

    @admin.action(description="غیر فعال")
    def disable_selected(self, request, queryset):
        updated = queryset.update(Status=False)

        # --- logger.info(
        # ---     "Admin disable action: model=%s updated=%s user_id=%s",
        # ---     queryset.model.__name__,
        # ---     updated,
        # ---     request.user.pk,
        # --- )

        self.message_user(
            request,
            "ردیف های مورد نظر، غیر فعال شدند!",
        )

    @admin.action(description="فعال")
    def enable_selected(self, request, queryset):
        updated = queryset.update(Status=True)

        # --- logger.info(
        # ---     "Admin enable action: model=%s updated=%s user_id=%s",
        # ---     queryset.model.__name__,
        # ---     updated,
        # ---     request.user.pk,
        # --- )

        self.message_user(
            request,
            "ردیف های مورد نظر، فعال شدند!",
        )

    def formfield_for_dbfield(self, db_field, request, **kwargs):
        if isinstance(db_field, models.BooleanField):
            if db_field.name == "Status":
                kwargs["widget"] = BooleanRadioSelect()

            elif db_field.name == "IsDeleted":
                kwargs["widget"] = BooleanSelect_IsDeleted()

        return super().formfield_for_dbfield(
            db_field,
            request,
            **kwargs,
        )


# ----------------------------------------------------------------------

# ----------------------------------------------------------------------


class admin_MainEntityMixin(
    _MainEntityAdminOptions,
    _AuditAdminMixin,
    _SoftDeleteAdminMixin,
    admin.ModelAdmin,
):
    pass


class admin_MainEntityMixin_MasterDetail(
    _MainEntityAdminOptions,
    _AuditAdminMixin,
    _SoftDeleteAdminMixin,
    admin.ModelAdmin,
):
    """Admin mixin for parent records with soft-deleted inline children."""

    def save_formset(self, request, form, formset, change):
        """Save inline additions/changes and soft-delete removed rows."""
        try:
            instances = formset.save(commit=False)
            now = _now_for_audit()

            for obj in formset.deleted_objects:
                if _has_model_field(obj, "IsDeleted"):
                    obj.IsDeleted = True
                    update_fields = ["IsDeleted"]

                    if _has_model_field(obj, "LastModifiedTime"):
                        obj.LastModifiedTime = now
                        update_fields.append("LastModifiedTime")

                    if _has_model_field(obj, "LastModifierUser"):
                        obj.LastModifierUser = request.user
                        update_fields.append("LastModifierUser")

                    obj.save(update_fields=update_fields)

                else:
                    logger.warning(
                        "Inline row cannot be soft-deleted; "
                        "IsDeleted field missing: model=%s pk=%s",
                        obj.__class__.__name__,
                        obj.pk,
                    )

            for obj in instances:
                audit_fields = _apply_audit_fields(
                    obj,
                    request.user,
                    now=now,
                )

                obj.save()

                # --- logger.debug(
                # ---     "Inline row saved: model=%s pk=%s audit_fields=%s",
                # ---     obj.__class__.__name__,
                # ---     obj.pk,
                # ---     audit_fields,
                # --- )

            formset.save_m2m()

        except Exception:
            logger.exception(
                "Inline formset save failed: parent_model=%s "
                "parent_pk=%s user_id=%s",
                form.instance.__class__.__name__,
                form.instance.pk,
                request.user.pk,
            )
            raise

    @staticmethod
    def _get_activation_field(queryset):
        """Resolve the supported activation field."""
        field_names = _model_field_names(queryset.model)

        if "BooleanField_RadioButton" in field_names:
            return "BooleanField_RadioButton"

        if "Status" in field_names:
            return "Status"

        raise AttributeError(
            f"{queryset.model.__name__} has no supported activation field "
            "(BooleanField_RadioButton or Status)."
        )

    @admin.action(description="غیر فعال")
    def disable_selected(self, request, queryset):
        field_name = self._get_activation_field(queryset)

        updated = queryset.update(**{field_name: False})

        # --- logger.info(
        # ---     "Master-detail disable action: model=%s field=%s " "updated=%s user_id=%s",
        # ---     queryset.model.__name__,
        # ---     field_name,
        # ---     updated,
        # ---     request.user.pk,
        # --- )

        self.message_user(
            request,
            "ردیف های مورد نظر، غیر فعال شدند!",
        )

    @admin.action(description="فعال")
    def enable_selected(self, request, queryset):
        field_name = self._get_activation_field(queryset)

        updated = queryset.update(**{field_name: True})

        # --- logger.info(
        # ---     "Master-detail enable action: model=%s field=%s " "updated=%s user_id=%s",
        # ---     queryset.model.__name__,
        # ---     field_name,
        # ---     updated,
        # ---     request.user.pk,
        # --- )

        self.message_user(
            request,
            "ردیف های مورد نظر، فعال شدند!",
        )

    def delete_queryset(self, request, queryset):
        """Soft-delete parents and their reverse-FK children."""
        now = _now_for_audit()

        try:
            with transaction.atomic():
                child_count = _soft_delete_children(
                    queryset,
                    request.user,
                    now,
                )

                field_names = _model_field_names(queryset.model)

                update_values: dict[str, Any] = {
                    "IsDeleted": True,
                }

                if "LastModifiedTime" in field_names:
                    update_values["LastModifiedTime"] = now

                if "LastModifierUser" in field_names:
                    update_values["LastModifierUser"] = request.user

                parent_count = queryset.update(**update_values)

            # --- logger.info(
            # ---     "Master-detail bulk soft-delete completed: "
            # ---     "model=%s parents=%s children=%s user_id=%s",
            # ---     queryset.model.__name__,
            # ---     parent_count,
            # ---     child_count,
            # ---     request.user.pk,
            # --- )

        except Exception:
            logger.exception(
                "Master-detail bulk soft-delete failed: model=%s user_id=%s",
                queryset.model.__name__,
                request.user.pk,
            )
            raise


class admin_ForeignKeyEntityMixin(
    _SoftDeleteAdminMixin,
    admin.ModelAdmin,
):
    list_display = ("Title", "Code", "Order", "Status")
    list_display_links = ("Title", "Code", "Order", "Status")
    list_per_page = 20
    ordering = ("Order",)
    search_fields = ("Title", "Code")
    list_filter = ("Status",)

    readonly_fields = ()
    exclude = ()
    prepopulated_fields = {}
    filter_horizontal = ()
    list_select_related = True
    inlines = []
    formfield_overrides = {}

    fieldsets = (
        (
            "-",
            {
                "classes": ("admin-all-columns",),
                "fields": ("Title", "Code", "Order", "Status"),
            },
        ),
    )

    class Media:
        js = ()

    def get_queryset(self, request):
        queryset = super().get_queryset(request)
        return queryset.filter(IsDeleted=False)

    def delete_model(self, request, obj):
        obj.IsDeleted = True
        obj.save(update_fields=["IsDeleted"])

        logger.info(
            "Lookup soft-delete completed: model=%s pk=%s user_id=%s",
            obj.__class__.__name__,
            obj.pk,
            request.user.pk,
        )

    def formfield_for_dbfield(self, db_field, request, **kwargs):
        if isinstance(db_field, models.BooleanField) and db_field.name == "Status":
            kwargs["widget"] = BooleanRadioSelect()

        return super().formfield_for_dbfield(
            db_field,
            request,
            **kwargs,
        )


class admin_BaseEntityMixin(
    _AuditAdminMixin,
    _SoftDeleteAdminMixin,
    admin.ModelAdmin,
):
    list_per_page = 20

    readonly_fields = (
        "CreationTime_Caption",
        "LastModifiedTime_Caption",
        "CreatorUser_Caption",
        "LastModifierUser_Caption",
    )

    list_select_related = True
    actions = ("delete_selected",)

    def formfield_for_dbfield(self, db_field, request, **kwargs):
        if isinstance(db_field, models.BooleanField):
            if db_field.name == "Status":
                kwargs["widget"] = BooleanRadioSelect()

            elif db_field.name == "IsDeleted":
                kwargs["widget"] = BooleanSelect_IsDeleted()

        return super().formfield_for_dbfield(
            db_field,
            request,
            **kwargs,
        )


# ----------------------------------------------------------------------

# ----------------------------------------------------------------------


class admin_QuoteOfDay(admin_MainEntityMixin):
    pass


admin.site.register(QuoteOfDay, admin_QuoteOfDay)


# ----------------------------------------------------------------------

# ----------------------------------------------------------------------


class admin_StaticStrings(admin_ForeignKeyEntityMixin):
    list_display = (
        "CompanyTitle",
        "SystemTitle",
        "CompanyLogo_Image_Col",
    )

    list_display_links = (
        "CompanyTitle",
        "SystemTitle",
        "CompanyLogo_Image_Col",
    )

    fieldsets = (
        (
            "سامانه",
            {
                "classes": (),
                "fields": ("SystemTitle",),
            },
        ),
        (
            "شرکت",
            {
                "classes": (),
                "fields": ("CompanyTitle", "CompanyLogo_Image"),
            },
        ),
        (
            "صفحه ورود",
            {
                "classes": (),
                "fields": ("LoginPageMessages",),
            },
        ),
    )

    actions = ()

    @admin.display(description="لوگو")
    def CompanyLogo_Image_Col(self, obj):
        return format_html(
            (
                '<img src="{}" width="85" height="85" alt="" '
                'loading="lazy" decoding="async" />'
            ),
            obj.CompanyLogo_Image_Url,
        )

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


admin.site.register(StaticStrings, admin_StaticStrings)


# ----------------------------------------------------------------------

# ----------------------------------------------------------------------


class CustomUserAdmin(DefaultUserAdmin):
    list_display = (
        "username",
        "first_name",
        "last_name",
        "is_staff",
    )

    list_display_links = (
        "username",
        "first_name",
        "last_name",
        "is_staff",
    )

    list_select_related = True

    actions = ["add_to_group"]

    @admin.action(
        description="افزودن کاربران انتخاب‌شده به گروه",
        permissions=["change"],
    )
    def add_to_group(self, request, queryset):
        # Second POST: user picked a group and clicked "افزودن به گروه"
        if "apply_group" in request.POST:
            form = GroupSelectionForm(request.POST)
            if form.is_valid():
                group = form.cleaned_data["group"]
                users = list(queryset.only("pk", "username", "first_name", "last_name"))
                if not users:
                    self.message_user(
                        request,
                        "هیچ کاربری انتخاب نشده است.",
                        messages.WARNING,
                    )
                    return None

                through = self.model._meta.get_field("groups").remote_field.model
                through_objs = [through(user_id=u.pk, group_id=group.pk) for u in users]

                ct = ContentType.objects.get_for_model(self.model)
                change_message = json.dumps(
                    [{"added": {"name": "groups", "object": group.name}}]
                )
                logs = [
                    LogEntry(
                        user=request.user,
                        content_type=ct,
                        object_id=str(u.pk),
                        object_repr=str(u)[:200],
                        action_flag=CHANGE,
                        change_message=change_message,
                    )
                    for u in users
                ]

                with transaction.atomic():
                    through.objects.bulk_create(
                        through_objs,
                        ignore_conflicts=True,
                        batch_size=500,
                    )
                    LogEntry.objects.bulk_create(logs, batch_size=500)

                self.message_user(
                    request,
                    f"{len(users)} کاربر به گروه «{group.name}» افزوده شدند.",
                    messages.SUCCESS,
                )
                return None
        else:
            # First POST: render the intermediate page
            form = GroupSelectionForm()

        user_ids = list(queryset.values_list("pk", flat=True))
        context = {
            **self.admin_site.each_context(request),
            "form": form,
            "user_ids": user_ids,
            "user_count": len(user_ids),
            "opts": self.model._meta,
            "title": "افزودن کاربران به گروه",
        }
        return render(
            request,
            "admin/app_settings/userproxy/add_to_group.html",
            context,
        )


admin.site.register(UserProxy, CustomUserAdmin)
admin.site.register(GroupProxy, DefaultGroupAdmin)
# ----------------------------------------------------------------------

# ----------------------------------------------------------------------

for registered_model in (Site, User, Group):
    if admin.site.is_registered(registered_model):
        admin.site.unregister(registered_model)

# ----------------------------------------------------------------------

# ----------------------------------------------------------------------
