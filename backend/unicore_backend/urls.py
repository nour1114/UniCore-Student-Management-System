from django.contrib import admin
from django.urls import include, path

from enrollment.views import home


urlpatterns = [
    path("admin/", admin.site.urls),
    path("", home, name="home"),
    path("api/", include("enrollment.urls")),
]
