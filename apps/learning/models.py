from django.db import models

from apps.accounts.models import AcademicClass


class Subject(models.Model):
    name = models.CharField(max_length=100, db_index=True)
    slug = models.SlugField(max_length=110, unique=True)
    academic_class = models.ForeignKey(
        AcademicClass,
        related_name="subjects",
        on_delete=models.CASCADE,
    )

    class Meta:
        unique_together = ("academic_class", "name")
        ordering = ["academic_class__display_order", "name"]

    def __str__(self):
        return f"{self.academic_class} - {self.name}"


class Chapter(models.Model):
    title = models.CharField(max_length=150, db_index=True)
    number = models.PositiveIntegerField(default=1, db_index=True)
    subject = models.ForeignKey(
        Subject,
        related_name="chapters",
        on_delete=models.CASCADE,
    )

    class Meta:
        unique_together = ("subject", "number")
        ordering = [
            "subject__academic_class__display_order",
            "subject__name",
            "number",
        ]

    def __str__(self):
        return f"{self.subject} - {self.number}. {self.title}"


class Topic(models.Model):
    title = models.CharField(max_length=200, db_index=True)
    chapter = models.ForeignKey(
        Chapter,
        related_name="topics",
        on_delete=models.CASCADE,
    )
    order = models.PositiveIntegerField(default=1, db_index=True)

    class Meta:
        unique_together = ("chapter", "order")
        ordering = [
            "chapter__subject__academic_class__display_order",
            "chapter__subject__name",
            "chapter__number",
            "order",
        ]

    def __str__(self):
        return f"{self.chapter} - {self.title}"
