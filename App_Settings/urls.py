from django.urls import path

from . import views

urlpatterns = [
    path(
        "App_Settings/QouteOfDay/Get/",
        views.App_Settings_QouteOfDay_Get,
        name="App_Settings_QouteOfDay_Get",
    ),
    path(
        "App_Settings/StaticStrings/Get/",
        views.App_Settings_StaticStrings_Get,
        name="App_Settings_StaticStrings_Get",
    ),
    path(
        "App_Settings/Now_Date/Get/",
        views.App_Settings_Now_Date_Get,
        name="App_Settings_Now_Date_Get",
    ),
    path(
        "App_Settings/Now_DateTime/Get/",
        views.App_Settings_Now_DateTime_Get,
        name="App_Settings_Now_DateTime_Get",
    ),
]
