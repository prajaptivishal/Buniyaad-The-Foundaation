from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.views.decorators.http import require_http_methods

from apps.accounts.services import (
    authenticate_user,
    logout_user,
    user_can_access_admin_dashboard,
)


@require_http_methods(["GET"])
def home_view(request):
    if not request.user.is_authenticated:
        return render(request, "landing.html")
    if user_can_access_admin_dashboard(request.user):
        return redirect("dashboard:admin_user_dashboard")
    return redirect("resources:resource_search")


@require_http_methods(["GET"])
def about_view(request):
    return render(request, "public/about.html")


@require_http_methods(["GET"])
def facilities_view(request):
    return render(request, "public/facilities.html")


@require_http_methods(["GET"])
def gallery_view(request):
    return render(request, "public/gallery.html")


@require_http_methods(["GET"])
def courses_view(request):
    return render(request, "public/courses.html")


@require_http_methods(["GET"])
def admission_view(request):
    return render(request, "public/admission.html")


@require_http_methods(["GET"])
def contact_view(request):
    return render(request, "public/contact.html")


@require_http_methods(["GET", "POST"])
def login_view(request):
    if request.user.is_authenticated:
        return redirect("home")

    next_url = request.GET.get("next") or request.POST.get("next") or None

    if request.method == "POST":
        username = request.POST.get("username") or ""
        password = request.POST.get("password") or ""
        user = authenticate_user(request, username=username, password=password)
        if user:
            if next_url:
                return redirect(next_url)
            return redirect("home")
        messages.error(request, "Invalid credentials or inactive account.")

    return render(request, "auth/login.html")


@login_required
@require_http_methods(["POST"])
def logout_view(request):
    logout_user(request)
    return redirect("auth:login")
