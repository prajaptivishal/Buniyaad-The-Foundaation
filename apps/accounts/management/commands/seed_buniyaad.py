from django.core.management.base import BaseCommand
from django.utils.text import slugify

from apps.accounts.models import AcademicClass, Role
from apps.learning.models import Chapter, Subject
from apps.resources.models import Resource


class Command(BaseCommand):
    help = "Seed core roles, classes, subjects, chapters, topics, and sample resources for Buniyaad"

    def handle(self, *args, **options):
        admin_role, _ = Role.objects.get_or_create(
            slug="admin",
            defaults={"name": "Admin", "is_staff_role": True, "is_student_role": False},
        )
        teacher_role, _ = Role.objects.get_or_create(
            slug="teacher",
            defaults={"name": "Teacher", "is_staff_role": True, "is_student_role": False},
        )
        student_role, _ = Role.objects.get_or_create(
            slug="student",
            defaults={"name": "Student", "is_staff_role": False, "is_student_role": True},
        )

        classes_data = [
            ("Class 6", 1),
            ("Class 7", 2),
            ("Class 8", 3),
        ]
        classes = []
        for name, order in classes_data:
            cls, _ = AcademicClass.objects.get_or_create(
                name=name,
                defaults={"display_order": order},
            )
            classes.append(cls)

        for academic_class in classes:
            subject, _ = Subject.objects.get_or_create(
                academic_class=academic_class,
                slug=slugify(f"{academic_class.name}-mathematics"),
                defaults={"name": "Mathematics"},
            )

            chapter_one, _ = Chapter.objects.get_or_create(
                subject=subject,
                number=1,
                defaults={"title": "Numbers and Operations"},
            )
            chapter_two, _ = Chapter.objects.get_or_create(
                subject=subject,
                number=2,
                defaults={"title": "Algebra Basics"},
            )

            resource_note, _ = Resource.objects.get_or_create(
                title=f"{academic_class.name} Mathematics Notes",
                subject=subject,
                defaults={
                    "description": "Foundation notes for core mathematical concepts.",
                    "resource_type": Resource.NOTE,
                    "is_published": True,
                },
            )
            resource_note.allowed_roles.add(student_role)
            resource_note.allowed_classes.add(academic_class)

            resource_video, _ = Resource.objects.get_or_create(
                title=f"{academic_class.name} Mathematics Intro Video",
                subject=subject,
                defaults={
                    "description": "Introductory video to the mathematics syllabus.",
                    "resource_type": Resource.VIDEO,
                    "video_url": "https://example.com/demo-math-video",
                    "is_published": True,
                },
            )
            resource_video.allowed_roles.add(student_role)
            resource_video.allowed_classes.add(academic_class)

        self.stdout.write(self.style.SUCCESS("Buniyaad core data seeded successfully."))
