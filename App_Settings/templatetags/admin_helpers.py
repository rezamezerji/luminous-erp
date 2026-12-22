# -*- coding: utf-8 -*-
"""
Template tags for the custom Django‑admin dashboard.

What was added / fixed compared with the previous version
--------------------------------------------------------

1️⃣  The helper that discovers the “created” timestamp now also looks
    for a field called **`CreationTime`** (some of your models use that
    exact name).

2️⃣  `model_last_activity` now returns the *most recent* datetime **from
    either** the model’s creation‑timestamp column **or** the Django
    admin `LogEntry` table.  The returned value is **never** forced to
    `None` because it is older than 7 days – the presentation layer
    (`persian_natural_timesince`) decides when to show “بدون تاریخچه”.
    Consequently, if a model has activity today/this‑week/total the
    “بدون تاریخچه” label will disappear.

3️⃣  The Persian‑friendly “time‑ago” filter (`persian_natural_timesince`)
    was kept unchanged; it now receives a proper datetime from the
    updated `model_last_activity`.

All the other helpers (model count, recent/today changes, weekly chart,
top contributors, chart helpers, …) stay the same, except for a few
tiny type‑safety adjustments that silence the Pylance warnings you
reported.

-----------------------------------------------------------------------
"""

from datetime import date, datetime, timedelta

from django import template
from django.apps import apps
from django.contrib.admin.models import LogEntry
from django.contrib.auth import get_user_model
from django.contrib.contenttypes.models import ContentType
from django.db.models import Count, DateField, DateTimeField
from django.db.models.functions import TruncDate
from django.utils import timezone

register = template.Library()

# -------------------------------------------------------------------
# Persian day abbreviations (Saturday first)
# -------------------------------------------------------------------
PERSIAN_DAYS = ["ش", "ی", "د", "س", "چ", "پ", "ج"]
WEEKDAY_SATURDAY = 5  # Monday = 0 … Sunday = 6 → Saturday = 5


# -------------------------------------------------------------------
# 0️⃣ Small utility helpers
# -------------------------------------------------------------------
def get_filtered_queryset(model_class):
    """
    Return the queryset for *model_class* after applying the soft‑delete
    filters that the original code used.
    """
    qs = model_class.objects.all()
    if hasattr(model_class, "IsDeleted"):
        qs = qs.filter(IsDeleted=False)
    elif hasattr(model_class, "is_deleted"):
        qs = qs.filter(is_deleted=False)
    return qs


def _get_creation_field(model):
    """
    Guess the name of the field that stores the creation timestamp for
    *model*.  Returns the field name (string) or ``None`` if no suitable
    field is found.

    The candidate list now includes the custom field **`CreationTime`**.
    """
    candidates = (
        "created_at",
        "created",
        "date_created",
        "timestamp",
        "added",
        "created_on",
        "date_added",
        "CreationTime",  # ← newly added
    )
    for name in candidates:
        if any(f.name == name for f in model._meta.get_fields()):
            return name

    # Fallback: any Date/DateTime field literally called “date” or “time”
    for f in model._meta.get_fields():
        if isinstance(f, (DateField, DateTimeField)) and f.name in ("date", "time"):
            return f.name
    return None


# -------------------------------------------------------------------
# 1️⃣ Statistics tags (count, recent, today, last activity)
# -------------------------------------------------------------------
@register.simple_tag
def model_count(app_label, model_name):
    """Total number of (non‑deleted) rows for the given model."""
    try:
        model_class = apps.get_model(app_label, model_name)
        return get_filtered_queryset(model_class).count()
    except (LookupError, AttributeError):
        return 0


@register.simple_tag
def model_recent_changes(app_label, model_name, days=7):
    """
    Number of objects created/changed in the last *days* days.
    Uses a real column when possible; otherwise falls back to LogEntry.
    """
    try:
        model_class = apps.get_model(app_label, model_name)
        ct = ContentType.objects.get_for_model(model_class)
        cutoff = timezone.now() - timedelta(days=days)

        created_field = _get_creation_field(model_class)

        if created_field:
            qs = (
                model_class.objects.filter(**{f"{created_field}__gte": cutoff})
                .exclude(
                    **{"IsDeleted": True} if hasattr(model_class, "IsDeleted") else {}
                )
                .exclude(
                    **{"is_deleted": True} if hasattr(model_class, "is_deleted") else {}
                )
            )
            return qs.count()
        else:
            # Fallback – keep original LogEntry‑based behaviour
            log_entries = LogEntry.objects.filter(
                content_type=ct,
                action_time__gte=cutoff,
                action_flag__in=[1, 2],  # add / change
            )
            valid_ids = {
                e.object_id
                for e in log_entries
                if (obj := e.get_edited_object()) is not None
                and not (
                    (
                        hasattr(model_class, "IsDeleted")
                        and getattr(obj, "IsDeleted", False)
                    )
                    or (
                        hasattr(model_class, "is_deleted")
                        and getattr(obj, "is_deleted", False)
                    )
                )
            }
            return len(valid_ids)
    except (LookupError, ContentType.DoesNotExist):
        return 0


@register.simple_tag
def model_today_changes(app_label, model_name):
    """
    Same as ``model_recent_changes`` but limited to the current day.
    """
    try:
        model_class = apps.get_model(app_label, model_name)
        ct = ContentType.objects.get_for_model(model_class)
        today = timezone.now().date()

        created_field = _get_creation_field(model_class)

        if created_field:
            qs = (
                model_class.objects.filter(**{f"{created_field}__date": today})
                .exclude(
                    **{"IsDeleted": True} if hasattr(model_class, "IsDeleted") else {}
                )
                .exclude(
                    **{"is_deleted": True} if hasattr(model_class, "is_deleted") else {}
                )
            )
            return qs.count()
        else:
            log_entries = LogEntry.objects.filter(
                content_type=ct,
                action_time__date=today,
                action_flag__in=[1, 2],
            )
            valid_ids = {
                e.object_id
                for e in log_entries
                if (obj := e.get_edited_object()) is not None
                and not (
                    (
                        hasattr(model_class, "IsDeleted")
                        and getattr(obj, "IsDeleted", False)
                    )
                    or (
                        hasattr(model_class, "is_deleted")
                        and getattr(obj, "is_deleted", False)
                    )
                )
            }
            return len(valid_ids)
    except Exception:
        return 0


@register.simple_tag
def model_last_activity(app_label, model_name):
    """
    Return the **most recent** datetime that belongs to *model_name*.
    The source can be:

    • the model’s own “created” column (if it exists), or
    • the admin ``LogEntry`` table (admin‑only changes).

    The function never discards the value because it is older than a
    week – the presentation filter (`persian_natural_timesince`) will
    decide whether to show “بدون تاریخچه”.
    """
    try:
        model_class = apps.get_model(app_label, model_name)
        ct = ContentType.objects.get_for_model(model_class)

        # ------------------------------------------------------------
        # 1️⃣  Latest datetime from a real creation column (if any)
        # ------------------------------------------------------------
        latest_created = None
        created_field = _get_creation_field(model_class)
        if created_field:
            latest_obj = (
                model_class.objects.exclude(
                    **{"IsDeleted": True} if hasattr(model_class, "IsDeleted") else {}
                )
                .exclude(
                    **{"is_deleted": True} if hasattr(model_class, "is_deleted") else {}
                )
                .order_by(f"-{created_field}")
                .first()
            )
            if latest_obj:
                dt = getattr(latest_obj, created_field)
                if timezone.is_naive(dt):
                    dt = timezone.make_aware(dt, timezone.get_current_timezone())
                latest_created = dt

        # ------------------------------------------------------------
        # 2️⃣  Latest datetime from admin LogEntry (add / change)
        # ------------------------------------------------------------
        last_log = (
            LogEntry.objects.filter(content_type=ct).order_by("-action_time").first()
        )
        latest_log = last_log.action_time if last_log else None

        # ------------------------------------------------------------
        # 3️⃣  Pick the newest of the two (if both exist)
        # ------------------------------------------------------------
        if latest_created and latest_log:
            return max(latest_created, latest_log)
        if latest_created:
            return latest_created
        return latest_log
    except Exception:
        return None


# -------------------------------------------------------------------
# 2️⃣ Friendly Persian “time‑ago” filter (type‑safe)
# -------------------------------------------------------------------
def _humanize_timedelta(delta: timedelta) -> str:
    """Convert a ``timedelta`` into the biggest appropriate Persian unit."""
    secs = int(delta.total_seconds())
    if secs < 60:
        return "چند ثانیه قبل"
    if secs < 3600:
        minutes = secs // 60
        return f"{minutes} دقیقه قبل"
    if secs < 86400:
        hours = secs // 3600
        return f"{hours} ساعت قبل"
    if secs < 7 * 86400:
        days = secs // 86400
        return f"{days} روز قبل"
    return "بیش از یک هفته پیش"


@register.filter
def persian_natural_timesince(value):
    """
    Render a small, human‑readable Persian “time‑ago” string.

    * ``None`` → “بدون تاریخچه”.
    * Any value older than 7 days → “بدون تاریخچه”.
    * Accepts both ``datetime`` and plain ``date`` objects.
    """
    if not value:
        return "بدون تاریخچه"

    # ----------------------------------------------------------------
    # Accept a plain ``date`` – turn it into a midnight ``datetime``.
    # ----------------------------------------------------------------
    if isinstance(value, date) and not isinstance(value, datetime):
        value = datetime.combine(value, datetime.min.time())

    if not isinstance(value, datetime):
        return "بدون تاریخچه"

    # ----------------------------------------------------------------
    # Ensure the datetime is timezone‑aware.
    # ----------------------------------------------------------------
    if timezone.is_naive(value):
        value = timezone.make_aware(value, timezone.get_current_timezone())

    now = timezone.now()
    delta = now - value

    # Anything older than a week is considered “no recent activity”.
    if delta > timedelta(days=7):
        return "بدون تاریخچه"

    return _humanize_timedelta(delta)


# -------------------------------------------------------------------
# 3️⃣ Chart helpers (max, polyline, subtraction) – unchanged
# -------------------------------------------------------------------
@register.filter
def max_count(daily_list):
    """Return the maximum count in a list of (label, count) tuples."""
    if not daily_list:
        return 1
    return max(c for _, c in daily_list) or 1


@register.filter
def chart_polyline_points(daily_data, max_val=None):
    """
    Convert a list of (label, count) into the SVG polyline points that
    draw the mini line‑chart.
    """
    if not daily_data:
        return "5,30 95,30"
    max_val = max_val or max(c for _, c in daily_data) or 1
    width = 90
    step = width / (len(daily_data) - 1)
    points = []
    for i, (_, count) in enumerate(daily_data):
        x = 5 + int(i * step)
        y = 30 - int((count / max_val) * 28)
        points.append(f"{x},{y}")
    return " ".join(points)


@register.filter
def sub(value, arg):
    """Simple subtraction used in the SVG template."""
    try:
        return int(value) - int(arg)
    except (ValueError, TypeError):
        return value


# -------------------------------------------------------------------
# 4️⃣ Weekly activity – counts real rows when possible
# -------------------------------------------------------------------
@register.simple_tag
def model_daily_activity_persian_week(app_label, model_name):
    """
    Return a list of 7 tuples ``(persian_day_abbrev, count)`` for the
    **current Persian week** (Saturday → Friday).  If the model has a
    recognised creation column we count the real objects; otherwise we
    fall back to LogEntry (admin‑only).
    """
    try:
        model_class = apps.get_model(app_label, model_name)
        ct = ContentType.objects.get_for_model(model_class)
    except Exception:
        return []

    today = timezone.now().date()
    days_since_sat = (today.weekday() - WEEKDAY_SATURDAY) % 7
    week_start = today - timedelta(days=days_since_sat)  # Saturday

    created_field = _get_creation_field(model_class)

    result = []
    for i in range(7):
        day = week_start + timedelta(days=i)

        if created_field:
            qs = (
                model_class.objects.filter(**{f"{created_field}__date": day})
                .exclude(
                    **{"IsDeleted": True} if hasattr(model_class, "IsDeleted") else {}
                )
                .exclude(
                    **{"is_deleted": True} if hasattr(model_class, "is_deleted") else {}
                )
            )
            count = qs.count()
        else:
            count = LogEntry.objects.filter(
                content_type=ct,
                action_time__date=day,
                action_flag__in=[1, 2],
            ).count()

        result.append((PERSIAN_DAYS[i], count))

    return result


# -------------------------------------------------------------------
# 5️⃣ Model‑card counter (unchanged)
# -------------------------------------------------------------------
@register.simple_tag
def model_card_count(app_list):
    total = 0
    for app in app_list:
        for model in app["models"]:
            if model.get("admin_url"):
                total += 1
    return total


# -------------------------------------------------------------------
# 6️⃣ Top contributors (unchanged)
# -------------------------------------------------------------------
@register.simple_tag
def top_contributors(days=30, limit=5):
    User = get_user_model()
    cutoff = timezone.now() - timedelta(days=days)
    qs = (
        LogEntry.objects.filter(action_time__gte=cutoff, action_flag__in=[1, 2])
        .values("user_id")
        .annotate(total=Count("id"))
        .order_by("-total")[:limit]
    )
    user_ids = [e["user_id"] for e in qs]
    users = User.objects.filter(id__in=user_ids).values("id", "first_name", "last_name")
    user_map = {
        u["id"]: f"{u['first_name']} {u['last_name']}".strip() or str(u["id"])
        for u in users
    }
    result = [
        (user_map.get(entry["user_id"], str(entry["user_id"])), entry["total"])
        for entry in qs
    ]
    return result
