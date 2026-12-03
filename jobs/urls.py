from django.urls import path

from . import views

urlpatterns = [
    path("summary/", views.summary),
    path("city/", views.city),
    path("salary/", views.salary),
    path("education/", views.education),
    path("experience/", views.experience),
    path("skills/", views.skills),
    path("company/", views.company),
    path("ai/", views.ai_query),
]