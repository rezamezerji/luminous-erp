import logging
import random

from django.core.cache import cache
from django.http import HttpResponse, JsonResponse
from django.template import loader
from django.utils import timezone
from django.views.decorators.http import require_http_methods
from jdatetime import datetime as jdatetime

from .models import QuoteOfDay, StaticStrings

logger = logging.getLogger(__name__)


# ----------------------------------------------------------------------------------------------------------------------------------------------------------
def main(request):
    template = loader.get_template("main.html")
    current_time = timezone.now()
    context = {
        "current_time": current_time,
    }
    return HttpResponse(template.render(context))


# ----------------------------------------------------------------------------------------------------------------------------------------------------------
@require_http_methods(["GET"])
def App_Settings_QouteOfDay_Get(request):
    try:
        active_quotes = QuoteOfDay.objects.filter(
            IsDeleted=False,
            Status=True,
        ).only("Title")

        count = active_quotes.count()
        if count == 0:
            return JsonResponse(
                {
                    "success": False,
                    "message": "No active quotes found",
                },
                status=404,
            )

        random_quote = active_quotes[random.randrange(count)]
        return JsonResponse({"title": random_quote.Title})

    except Exception:
        logger.exception("Failed to retrieve daily quote")
        return JsonResponse(
            {"success": False, "message": "Temporary server error"},
            status=500,
        )


# ----------------------------------------------------------------------------------------------------------------------------------------------------------
@require_http_methods(["GET"])
def App_Settings_StaticStrings_Get(request):
    try:
        data = cache.get("app_settings:staticstrings_api")
        if data is None:
            obj = (
                StaticStrings.objects.filter(
                    IsDeleted=False,
                    Status=True,
                    Code="1",
                )
                .only(
                    "CompanyLogo_Image",
                    "CompanyTitle",
                    "SystemTitle",
                    "LoginPageMessages",
                )
                .first()
            )
            if obj is None:
                return JsonResponse(
                    {"success": False, "message": "No active object found!"},
                    status=404,
                )

            data = {
                "CompanyLogo_Image": (
                    getattr(obj.CompanyLogo_Image, "url", "")
                    if obj.CompanyLogo_Image
                    else None
                ),
                "CompanyTitle": obj.CompanyTitle,
                "SystemTitle": obj.SystemTitle,
                "LoginPageMessages": obj.LoginPageMessages,
            }
            cache.set("app_settings:staticstrings_api", data, 300)

        response_data = dict(data)
        if response_data.get("CompanyLogo_Image"):
            response_data["CompanyLogo_Image"] = request.build_absolute_uri(
                response_data["CompanyLogo_Image"]
            )

        return JsonResponse(response_data)
    except Exception:
        logger.exception("Failed to retrieve StaticStrings")
        return JsonResponse(
            {"success": False, "message": "Temporary server error"},
            status=500,
        )


# ----------------------------------------------------------------------------------------------------------------------------------------------------------
@require_http_methods(["GET"])
def App_Settings_Now_Date_Get(request):
    return JsonResponse({"Now_Date": jdatetime.now().strftime("%Y-%m-%d")})


# ----------------------------------------------------------------------------------------------------------------------------------------------------------
@require_http_methods(["GET"])
def App_Settings_Now_DateTime_Get(request):
    return JsonResponse({"Now_DateTime": jdatetime.now().strftime("%Y/%m/%d %H:%M:%S")})


# ----------------------------------------------------------------------------------------------------------------------------------------------------------
