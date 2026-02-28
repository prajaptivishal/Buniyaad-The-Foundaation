from django.contrib import admin

from apps.learning.models import Chapter, Subject, Topic


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ("name", "academic_class", "slug")
    list_filter = ("academic_class",)
    search_fields = ("name", "slug")


@admin.register(Chapter)
class ChapterAdmin(admin.ModelAdmin):
    list_display = ("title", "number", "subject")
    list_filter = ("subject__academic_class", "subject")
    search_fields = ("title",)
    ordering = ("subject__academic_class__display_order", "subject__name", "number")


@admin.register(Topic)
class TopicAdmin(admin.ModelAdmin):
    list_display = ("title", "chapter", "order")
    list_filter = ("chapter__subject__academic_class", "chapter__subject")
    search_fields = ("title",)
    ordering = ("chapter__subject__academic_class__display_order", "chapter__subject__name", "chapter__number", "order")
