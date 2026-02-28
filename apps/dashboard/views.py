from django.contrib.auth.decorators import login_required, user_passes_test
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_GET, require_http_methods

from apps.accounts.services import user_can_access_admin_dashboard
from apps.dashboard.forms import (
    AcademicClassForm,
    ChapterForm,
    SubjectForm,
    UserCreateForm,
    UserUpdateForm,
)
from apps.dashboard.services import filter_users_for_admin, get_filter_options


def _admin_check(user):
    return user_can_access_admin_dashboard(user)


@login_required
@user_passes_test(_admin_check)
@require_GET
def admin_user_dashboard_view(request):
    search_term = request.GET.get("q") or ""
    role_id = request.GET.get("role") or None
    class_id = request.GET.get("class") or None
    is_active_param = request.GET.get("active")

    is_active = None
    if is_active_param == "1":
        is_active = True
    elif is_active_param == "0":
        is_active = False

    users = filter_users_for_admin(
        search_term=search_term or None,
        role_id=int(role_id) if role_id else None,
        class_id=int(class_id) if class_id else None,
        is_active=is_active,
    )

    roles, classes = get_filter_options()

    context = {
        "users": users,
        "roles": roles,
        "classes": classes,
        "search_term": search_term,
        "selected_role_id": role_id,
        "selected_class_id": class_id,
        "is_active_param": is_active_param,
    }

    return render(request, "dashboard/admin_user_dashboard.html", context)


@login_required
@user_passes_test(_admin_check)
@require_http_methods(["GET", "POST"])
def user_create_view(request):
    if request.method == "POST":
        form = UserCreateForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("dashboard:admin_user_dashboard")
    else:
        form = UserCreateForm()

    return render(
        request,
        "dashboard/user_form.html",
        {
            "form": form,
            "title": "Add user",
        },
    )


@login_required
@user_passes_test(_admin_check)
@require_http_methods(["GET", "POST"])
def user_update_view(request, pk: int):
    from django.contrib.auth import get_user_model

    User = get_user_model()
    user_obj = get_object_or_404(User, pk=pk)

    if request.method == "POST":
        form = UserUpdateForm(request.POST, instance=user_obj)
        if form.is_valid():
            form.save()
            return redirect("dashboard:admin_user_dashboard")
    else:
        form = UserUpdateForm(instance=user_obj)

    return render(
        request,
        "dashboard/user_form.html",
        {
            "form": form,
            "title": "Edit user",
            "object": user_obj,
        },
    )


@login_required
@user_passes_test(_admin_check)
@require_http_methods(["POST"])
def user_delete_view(request, pk: int):
    from django.contrib.auth import get_user_model

    User = get_user_model()
    user_obj = get_object_or_404(User, pk=pk)

    if request.user.pk == user_obj.pk:
        return redirect("dashboard:admin_user_dashboard")

    user_obj.delete()
    return redirect("dashboard:admin_user_dashboard")


@login_required
@user_passes_test(_admin_check)
@require_http_methods(["GET", "POST"])
def class_create_view(request):
    if request.method == "POST":
        form = AcademicClassForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("dashboard:admin_user_dashboard")
    else:
        form = AcademicClassForm()

    return render(
        request,
        "dashboard/curriculum_form.html",
        {
            "form": form,
            "title": "Add class",
        },
    )


@login_required
@user_passes_test(_admin_check)
@require_http_methods(["GET", "POST"])
def subject_create_view(request):
    if request.method == "POST":
        form = SubjectForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("dashboard:admin_user_dashboard")
    else:
        form = SubjectForm()

    return render(
        request,
        "dashboard/curriculum_form.html",
        {
            "form": form,
            "title": "Add subject",
        },
    )


@login_required
@user_passes_test(_admin_check)
@require_http_methods(["GET", "POST"])
def chapter_create_view(request):
    if request.method == "POST":
        form = ChapterForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("dashboard:admin_user_dashboard")
    else:
        form = ChapterForm()

    return render(
        request,
        "dashboard/curriculum_form.html",
        {
            "form": form,
            "title": "Add chapter",
        },
    )


@login_required
@user_passes_test(_admin_check)
@require_GET
def subjects_for_class_view(request):
    from apps.learning.models import Subject

    class_id = request.GET.get("class_id")
    try:
        class_id_int = int(class_id)
    except (TypeError, ValueError):
        return JsonResponse({"subjects": []})

    subjects = Subject.objects.filter(
        academic_class_id=class_id_int
    ).order_by("name")

    data = [{"id": s.id, "name": s.name} for s in subjects]
    return JsonResponse({"subjects": data})
