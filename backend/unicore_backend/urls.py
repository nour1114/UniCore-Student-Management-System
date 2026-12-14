from django.urls import include, path

from enrollment.views import home


urlpatterns = [
    path("", home, name="home"),
    path("api/", include("enrollment.urls")),
]
