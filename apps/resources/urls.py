from django.urls import path

from apps.resources.views import (
    chapters_for_subject_view,
    resource_create_view,
    resource_delete_view,
    resource_search_view,
    subjects_for_classes_view,
)


urlpatterns = [
    path("", resource_search_view, name="resource_search"),
    path("upload/", resource_create_view, name="resource_create"),
    path("api/subjects-for-classes/", subjects_for_classes_view, name="subjects_for_classes"),
    path("api/chapters-for-subject/", chapters_for_subject_view, name="chapters_for_subject"),
    path("<int:pk>/delete/", resource_delete_view, name="resource_delete"),
]
