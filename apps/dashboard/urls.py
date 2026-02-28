from django.urls import path

from apps.dashboard.views import (
    admin_user_dashboard_view,
    chapter_create_view,
    class_create_view,
    subject_create_view,
    subjects_for_class_view,
    user_create_view,
    user_delete_view,
    user_update_view,
)


urlpatterns = [
    path("users/", admin_user_dashboard_view, name="admin_user_dashboard"),
    path("users/add/", user_create_view, name="user_create"),
    path("users/<int:pk>/edit/", user_update_view, name="user_update"),
    path("users/<int:pk>/delete/", user_delete_view, name="user_delete"),
    path("classes/add/", class_create_view, name="class_create"),
    path("subjects/add/", subject_create_view, name="subject_create"),
    path("chapters/add/", chapter_create_view, name="chapter_create"),
    path("subjects/for-class/", subjects_for_class_view, name="subjects_for_class"),
]
