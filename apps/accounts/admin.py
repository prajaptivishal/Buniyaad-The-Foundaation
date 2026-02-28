from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from apps.accounts.models import AcademicClass, CustomUser, Role


@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "is_staff_role", "is_student_role")
    list_filter = ("is_staff_role", "is_student_role")
    search_fields = ("name", "slug")


@admin.register(AcademicClass)
class AcademicClassAdmin(admin.ModelAdmin):
    list_display = ("name", "display_order")
    list_editable = ("display_order",)
    ordering = ("display_order", "name")
    search_fields = ("name",)


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    list_display = ("username", "email", "first_name", "last_name", "role", "assigned_class", "student_mobile_number", "guardian_name", "is_active", "is_staff")
    list_filter = ("is_active", "is_staff", "is_superuser", "role", "assigned_class")
    search_fields = ("username", "email", "first_name", "last_name")
    fieldsets = UserAdmin.fieldsets + (
        (
            "Buniyaad profile",
            {
                "fields": (
                    "role",
                    "assigned_class",
                    "student_mobile_number",
                    "guardian_name",
                    "guardian_mobile_number",
                )
            },
        ),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        (
            "Buniyaad profile",
            {
                "fields": (
                    "role",
                    "assigned_class",
                    "student_mobile_number",
                    "guardian_name",
                    "guardian_mobile_number",
                )
            },
        ),
    )
