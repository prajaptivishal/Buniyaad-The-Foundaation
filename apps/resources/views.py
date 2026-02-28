from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_GET, require_http_methods

from apps.learning.models import Subject, Chapter
from apps.resources.forms import ResourceForm
from apps.resources.models import Resource
from apps.resources.services import (
    get_resource_summary_for_user,
    search_resources_for_user,
)


def _can_upload_resources(user):
    if not getattr(user, "is_authenticated", False):
        return False
    role = getattr(user, "role", None)
    if getattr(user, "is_superuser", False) or (role and getattr(role, "slug", None) == "admin"):
        return True
    if role and getattr(role, "slug", None) == "teacher":
        teaching_qs = getattr(user, "teaching_classes", None)
        return bool(teaching_qs and teaching_qs.exists())
    return False


@login_required
@require_GET
def resource_search_view(request):
    query = request.GET.get("q") or ""
    subject_id = request.GET.get("subject")
    chapter_id = request.GET.get("chapter")
    resource_type = request.GET.get("type")

    resources = search_resources_for_user(
        user=request.user,
        query=query,
        subject_id=int(subject_id) if subject_id else None,
        chapter_id=int(chapter_id) if chapter_id else None,
        resource_type=resource_type or None,
    )

    user = request.user
    role = getattr(user, "role", None)
    slug = getattr(role, "slug", None) if role else None

    if user.is_superuser or slug == "admin":
        subjects = Subject.objects.all().select_related("academic_class")
    elif role and getattr(role, "is_student_role", False) and getattr(
        user, "assigned_class_id", None
    ):
        subjects = Subject.objects.filter(
            academic_class=user.assigned_class
        ).select_related("academic_class")
    elif slug == "teacher":
        teaching_qs = getattr(user, "teaching_classes", None)
        if teaching_qs and teaching_qs.exists():
            subjects = Subject.objects.filter(
                academic_class__in=teaching_qs.all()
            ).select_related("academic_class")
        else:
            subjects = Subject.objects.none()
    else:
        subjects = Subject.objects.none()
    summary = get_resource_summary_for_user(request.user)

    context = {
        "resources": resources,
        "subjects": subjects,
        "summary": summary,
        "query": query,
        "selected_subject_id": subject_id,
        "selected_chapter_id": chapter_id,
        "selected_type": resource_type,
    }

    return render(request, "resources/resource_list.html", context)


@login_required
@require_GET
def subjects_for_classes_view(request):
    from apps.accounts.models import AcademicClass

    class_ids_param = request.GET.get("class_ids") or ""
    try:
        ids = [int(x) for x in class_ids_param.split(",") if x.strip()]
    except ValueError:
        ids = []

    subjects = Subject.objects.none()
    if ids:
        subjects = Subject.objects.filter(
            academic_class_id__in=ids
        ).select_related("academic_class").order_by(
            "academic_class__display_order",
            "name",
        )

    data = [
        {
            "id": s.id,
            "name": s.name,
            "class_name": s.academic_class.name,
        }
        for s in subjects
    ]
    from django.http import JsonResponse

    return JsonResponse({"subjects": data})


@login_required
@require_GET
def chapters_for_subject_view(request):
    subject_id = request.GET.get("subject_id")
    try:
        subject_id_int = int(subject_id)
    except (TypeError, ValueError):
        from django.http import JsonResponse

        return JsonResponse({"chapters": []})

    chapters = Chapter.objects.filter(subject_id=subject_id_int).order_by("number")
    data = [
        {
            "id": c.id,
            "name": f"Chapter {c.number}: {c.title}",
        }
        for c in chapters
    ]
    from django.http import JsonResponse

    return JsonResponse({"chapters": data})


@login_required
@user_passes_test(_can_upload_resources)
@require_http_methods(["GET", "POST"])
def resource_create_view(request):
    if request.method == "POST":
        form = ResourceForm(request.POST, request.FILES, user=request.user)
        if form.is_valid():
            resource = form.save(commit=False)
            resource.created_by = request.user
            resource.save()
            form.save_m2m()
            return redirect("resources:resource_search")
    else:
        form = ResourceForm(user=request.user)

    return render(
        request,
        "resources/resource_form.html",
        {
            "form": form,
            "title": "Upload resource",
        },
    )


@login_required
@user_passes_test(_can_upload_resources)
@require_http_methods(["POST"])
def resource_delete_view(request, pk: int):
    resource = get_object_or_404(Resource, pk=pk)
    resource.delete()
    return redirect("resources:resource_search")
