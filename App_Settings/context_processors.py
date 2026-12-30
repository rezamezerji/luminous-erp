# App_Settings / context_processors.py
from django.core.cache import cache

_CACHE_KEY = "app_settings:static_strings"
_CACHE_TTL = 300  # 5 minutes


def static_strings(request):
    """
    Inject StaticStrings.SystemTitle and CompanyTitle into every template
    as `static_system_title` and `static_company_title`.

    Cached for 5 minutes. Invalidated by post_save / post_delete signals
    on StaticStrings (see App_Settings/models.py).
    """
    data = cache.get(_CACHE_KEY)
    if data is None:
        from App_Settings.models import StaticStrings

        row = (
            StaticStrings.objects.filter(IsDeleted=False, Status=True)
            .only("SystemTitle", "CompanyTitle")
            .first()
        )
        data = {
            "system_title": (row.SystemTitle or "") if row else "",
            "company_title": (row.CompanyTitle or "") if row else "",
        }
        cache.set(_CACHE_KEY, data, _CACHE_TTL)
    return {
        "static_system_title": data["system_title"],
        "static_company_title": data["company_title"],
    }
