from django import forms

from apps.accounts.models import AcademicClass
from apps.learning.models import Subject
from apps.resources.models import Resource


class ResourceForm(forms.ModelForm):
    class Meta:
        model = Resource
        fields = [
            "title",
            "description",
            "resource_type",
            "file",
            "video_url",
            "subject",
            "chapter",
            "allowed_classes",
            "is_published",
        ]

    def __init__(self, *args, **kwargs):
        user = kwargs.pop("user", None)
        super().__init__(*args, **kwargs)

        input_class = "w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm text-slate-900 placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-sky-500/70 focus:border-sky-500/70"
        select_class = "w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm text-slate-900 focus:outline-none focus:ring-2 focus:ring-sky-500/70 focus:border-sky-500/70"

        for name in [
            "title",
            "description",
            "video_url",
        ]:
            if name in self.fields:
                self.fields[name].widget.attrs.update({"class": input_class})

        for name in [
            "resource_type",
            "subject",
            "chapter",
            "allowed_classes",
        ]:
            if name in self.fields:
                self.fields[name].widget.attrs.update({"class": select_class})

        if user is not None and getattr(user, "is_authenticated", False):
            role = getattr(user, "role", None)
            slug = getattr(role, "slug", None) if role else None

            if user.is_superuser or slug == "admin":
                # Admin: can choose any class and subject
                self.fields["allowed_classes"].queryset = AcademicClass.objects.all()
                self.fields["subject"].queryset = Subject.objects.all()
            elif slug == "teacher":
                teaching_qs = getattr(user, "teaching_classes", None)
                if teaching_qs and teaching_qs.exists():
                    teaching_classes = teaching_qs.all()
                    self.fields["allowed_classes"].queryset = teaching_classes
                    self.fields["subject"].queryset = Subject.objects.filter(
                        academic_class__in=teaching_classes
                    )
                else:
                    self.fields["allowed_classes"].queryset = AcademicClass.objects.none()
                    self.fields["subject"].queryset = Subject.objects.none()
            else:
                self.fields["allowed_classes"].queryset = AcademicClass.objects.none()
                self.fields["subject"].queryset = Subject.objects.none()
        else:
            self.fields["allowed_classes"].queryset = AcademicClass.objects.none()
            self.fields["subject"].queryset = Subject.objects.none()

    def clean(self):
        cleaned_data = super().clean()
        resource_type = cleaned_data.get("resource_type")
        file = cleaned_data.get("file")
        video_url = cleaned_data.get("video_url")

        if resource_type == Resource.NOTE and not file:
            self.add_error("file", "Please upload a file for notes.")
        if resource_type == Resource.VIDEO and not video_url:
            self.add_error("video_url", "Please provide a video URL.")

        return cleaned_data
