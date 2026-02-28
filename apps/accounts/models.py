from django.contrib.auth.models import AbstractUser
from django.db import models


class Role(models.Model):
    name = models.CharField(max_length=50, unique=True, db_index=True)
    slug = models.SlugField(max_length=60, unique=True)
    is_staff_role = models.BooleanField(default=False)
    is_student_role = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class AcademicClass(models.Model):
    name = models.CharField(max_length=50, unique=True, db_index=True)
    display_order = models.PositiveIntegerField(default=0, db_index=True)

    class Meta:
        ordering = ["display_order", "name"]

    def __str__(self):
        return self.name


class CustomUser(AbstractUser):
    role = models.ForeignKey(
        Role,
        related_name="users",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
    )
    assigned_class = models.ForeignKey(
        AcademicClass,
        related_name="users",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
    )
    teaching_classes = models.ManyToManyField(
        AcademicClass,
        related_name="teachers",
        blank=True,
    )
    student_mobile_number = models.CharField(max_length=20, null=True, blank=True)
    guardian_name = models.CharField(max_length=150, null=True, blank=True)
    guardian_mobile_number = models.CharField(max_length=20, null=True, blank=True)

    class Meta:
        indexes = [
            models.Index(fields=["username"]),
            models.Index(fields=["email"]),
        ]

    @property
    def is_student(self):
        return bool(self.role and self.role.is_student_role)

    @property
    def is_staff_like(self):
        return bool(self.is_staff or (self.role and self.role.is_staff_role))
