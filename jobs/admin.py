from django.contrib import admin

from .models import Job


@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = ("job_name", "company", "city", "salary_raw",
                    "experience", "education")
    list_filter = ("city", "education", "experience", "company_type")
    search_fields = ("job_name", "company", "skills")
    list_per_page = 50