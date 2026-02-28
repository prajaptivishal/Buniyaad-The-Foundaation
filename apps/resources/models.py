from django.core.validators import FileExtensionValidator
from django.db import models

from apps.accounts.models import AcademicClass, CustomUser, Role
from apps.learning.models import Subject, Chapter, Topic


class Resource(models.Model):
    NOTE = "note"
    VIDEO = "video"
    RESOURCE_TYPE_CHOICES = [
        (NOTE, "Note"),
        (VIDEO, "Video"),
    ]

    title = models.CharField(max_length=200, db_index=True)
    description = models.TextField(blank=True)
    resource_type = models.CharField(
        max_length=10,
        choices=RESOURCE_TYPE_CHOICES,
        db_index=True,
    )
    file = models.FileField(
        upload_to="resources/files/",
        null=True,
        blank=True,
        validators=[
            FileExtensionValidator(
                allowed_extensions=["pdf", "doc", "docx", "ppt", "pptx"]
            )
        ],
    )
    video_url = models.URLField(blank=True)
    subject = models.ForeignKey(
        Subject,
        related_name="resources",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
    )
    chapter = models.ForeignKey(
        Chapter,
        related_name="resources",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
    )
    topic = models.ForeignKey(
        Topic,
        related_name="resources",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
    )
    allowed_roles = models.ManyToManyField(
        Role,
        related_name="resources",
        blank=True,
    )
    allowed_classes = models.ManyToManyField(
        AcademicClass,
        related_name="resources",
        blank=True,
    )
    is_published = models.BooleanField(default=True, db_index=True)
    created_by = models.ForeignKey(
        CustomUser,
        related_name="created_resources",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["resource_type", "is_published"]),
            models.Index(fields=["title"]),
        ]

    def __str__(self):
        return self.title
