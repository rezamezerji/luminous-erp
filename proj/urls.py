import django.views.defaults
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from viewflow.contrib.auth import AuthViewset
from viewflow.urls import Application, Site

# ---------------------------------------------------------------------------------
site = Site(
    title="نرم افزار یکپارچه مدیریت اطلاعات",
    viewsets=[
        Application(
            title="نرم افزار یکپارچه مدیریت اطلاعات",
            icon="people",
            app_name="process",
            viewsets=[
                # FlowAppViewset(Flow_Process_SampleForeignKey, icon="assignment"),
            ],
        ),
    ],
)


# ---------------------------------------------------------------------------------
def custom_page_not_found(request):
    return django.views.defaults.page_not_found(request, None)


urlpatterns = [
    path("accounts/", AuthViewset(with_profile_view=False).urls),
    path("wf/", site.urls),
]

if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT,
    )

urlpatterns += [
    path("", include("App_Settings.urls")),
    path("", admin.site.urls),
    path("404/", custom_page_not_found),
]

admin.site.site_title = "گروه نرم افزاری خبره فناوری | نرم افزار یکپارچه مدیریت اطلاعات"
admin.site.site_header = "نرم افزار یکپارچه مدیریت اطلاعات"
admin.site.index_title = "گروه نرم افزاری خبره فناوری"
# ---------------------------------------------------------------------------------
