from django.contrib import admin
from .models import Assignment


@admin.register(Assignment)
class AssignmentAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "title",
        "course",
        "due_date",
        "status",
        "created_at",
        "updated_at",
    )
    list_filter = ("status", "course")
    search_fields = ("title", "course", "description")
    ordering = ("-created_at",)
