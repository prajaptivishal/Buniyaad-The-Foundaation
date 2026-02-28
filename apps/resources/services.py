from django.db.models import Q

from apps.accounts.models import CustomUser
from apps.learning.models import Subject
from apps.resources.models import Resource


def get_user_permitted_resources(user: CustomUser):
    qs = Resource.objects.filter(is_published=True).select_related(
        "subject",
        "chapter",
        "created_by",
    ).prefetch_related(
        "allowed_roles",
        "allowed_classes",
    )

    if not user.is_authenticated:
        return qs.none()

    # Admins can see all published resources
    role = getattr(user, "role", None)
    slug = getattr(role, "slug", None) if role else None
    if user.is_superuser or slug == "admin":
        return qs

    # Students: restricted to their single assigned class
    if role and getattr(role, "is_student_role", False):
        if not user.assigned_class_id:
            return qs.none()
        return qs.filter(allowed_classes=user.assigned_class).distinct()

    # Teachers: can see resources for any of their teaching classes
    if slug == "teacher":
        teaching_qs = getattr(user, "teaching_classes", None)
        if not teaching_qs:
            return qs.none()
        teaching_classes = teaching_qs.all()
        if not teaching_classes.exists():
            return qs.none()
        return qs.filter(allowed_classes__in=teaching_classes).distinct()

    return qs.none()


def search_resources_for_user(
    user: CustomUser,
    query: str | None = None,
    subject_id: int | None = None,
    chapter_id: int | None = None,
    resource_type: str | None = None,
):
    qs = get_user_permitted_resources(user)

    if query:
        qs = qs.filter(title__icontains=query)

    if subject_id:
        qs = qs.filter(subject_id=subject_id)

    if chapter_id:
        qs = qs.filter(chapter_id=chapter_id)

    if resource_type:
        qs = qs.filter(resource_type=resource_type)

    return qs


def get_hierarchy_for_class(academic_class):
    subjects = Subject.objects.filter(
        academic_class=academic_class
    ).prefetch_related(
        "chapters"
    )
    return subjects


def get_resource_summary_for_user(user: CustomUser):
    qs = get_user_permitted_resources(user)
    total = qs.count()
    notes = qs.filter(resource_type=Resource.NOTE).count()
    videos = qs.filter(resource_type=Resource.VIDEO).count()
    return {
        "total": total,
        "notes": notes,
        "videos": videos,
    }
