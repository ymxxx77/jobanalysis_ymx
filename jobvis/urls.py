from django.contrib import admin
from django.urls import include, path

from jobs import views

urlpatterns = [
    path("", views.dashboard),          # 首页 = 大屏
    path("admin/", admin.site.urls),
    path("api/", include("jobs.urls")),
    path("ai/", views.ai_page),
]