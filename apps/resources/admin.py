from django.contrib import admin

from apps.resources.models import Resource


@admin.register(Resource)
class ResourceAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "resource_type",
        "subject",
        "chapter",
        "is_published",
        "created_by",
        "created_at",
    )
    list_filter = (
        "resource_type",
        "is_published",
        "subject__academic_class",
        "subject",
        "allowed_roles",
        "allowed_classes",
    )
    search_fields = ("title", "description")
    autocomplete_fields = ("subject", "chapter", "allowed_roles", "allowed_classes", "created_by")
    ordering = ("-created_at",)
