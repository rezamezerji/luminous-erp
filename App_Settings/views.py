import json
import random

import requests
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse, JsonResponse
from django.template import loader
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from jdatetime import datetime as jdatetime

from .models import *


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
@csrf_exempt
def App_Settings_QouteOfDay_Get(request):
    try:
        active_quotes = QuoteOfDay.objects.filter(IsDeleted=False, Status=True)
        if not active_quotes.exists():
            return JsonResponse(
                {"success": False, "message": "No active quotes found"}, status=404
            )

        random_quote = random.choice(active_quotes)
        return JsonResponse(
            {
                "title": random_quote.Title,
            }
        )
    except Exception as e:
        return JsonResponse(
            {"success": False, "message": f"Error retrieving quote: {str(e)}"},
            status=500,
        )


# ----------------------------------------------------------------------------------------------------------------------------------------------------------
@require_http_methods(["GET"])
@csrf_exempt
def App_Settings_StaticStrings_Get(request):
    try:
        obj = StaticStrings.objects.filter(IsDeleted=False, Status=True, Code=1).first()
        if obj:

            data = {
                "CompanyLogo_Image": (
                    request.build_absolute_uri(obj.CompanyLogo_Image.url)
                    if obj.CompanyLogo_Image
                    else None
                ),
                "CompanyTitle": obj.CompanyTitle,
                "SystemTitle": obj.SystemTitle,
                "LoginPageMessages": obj.LoginPageMessages,
            }
            return JsonResponse(data)
        else:
            return JsonResponse(
                {"success": False, "message": "No active object found!"},
                status=404,
            )

    except Exception as e:
        return JsonResponse(
            {"success": False, "message": f"Error retrieving object: {str(e)}"},
            status=500,
        )


# ----------------------------------------------------------------------------------------------------------------------------------------------------------
def App_Settings_Now_Date_Get(request):
    return JsonResponse({"Now_Date": jdatetime.now().strftime("%Y-%m-%d")})


# ----------------------------------------------------------------------------------------------------------------------------------------------------------
def App_Settings_Now_DateTime_Get(request):
    return JsonResponse({"Now_DateTime": jdatetime.now().strftime("%Y/%m/%d %H:%M:%S")})


# ----------------------------------------------------------------------------------------------------------------------------------------------------------
