from django import forms
from django.contrib.auth import get_user_model

from apps.accounts.models import AcademicClass, Role
from apps.learning.models import Chapter, Subject


User = get_user_model()


class UserForm(forms.ModelForm):
    password1 = forms.CharField(
        label="Password",
        widget=forms.PasswordInput,
        required=False,
    )
    password2 = forms.CharField(
        label="Confirm password",
        widget=forms.PasswordInput,
        required=False,
    )

    class Meta:
        model = User
        fields = [
            "username",
            "first_name",
            "last_name",
            "email",
            "student_mobile_number",
            "guardian_name",
            "guardian_mobile_number",
            "role",
            "assigned_class",
            "teaching_classes",
            "is_active",
            "is_staff",
            "is_superuser",
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        input_class = "w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm text-slate-900 placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-sky-500/70 focus:border-sky-500/70"
        select_class = "w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm text-slate-900 focus:outline-none focus:ring-2 focus:ring-sky-500/70 focus:border-sky-500/70"
        for name in ["role", "assigned_class", "teaching_classes"]:
            if name in self.fields:
                self.fields[name].widget.attrs.update({"class": select_class})
        for name in ["password1", "password2", "student_mobile_number", "guardian_name", "guardian_mobile_number"]:
            if name in self.fields:
                self.fields[name].widget.attrs.update({"class": input_class})
        for name in ["is_active", "is_staff", "is_superuser"]:
            if name in self.fields:
                self.fields[name].widget.attrs.setdefault("class", "")

    def clean(self):
        cleaned_data = super().clean()
        password1 = cleaned_data.get("password1") or ""
        password2 = cleaned_data.get("password2") or ""

        if password1 or password2:
            if password1 != password2:
                self.add_error("password2", "Passwords do not match.")

        role = cleaned_data.get("role")
        if not role:
            return cleaned_data

        slug = getattr(role, "slug", None)

        # Derive Django permission flags from role
        if slug == "admin":
            cleaned_data["is_staff"] = True
            cleaned_data["is_superuser"] = True
        elif slug == "teacher" or getattr(role, "is_staff_role", False):
            cleaned_data["is_staff"] = True
            cleaned_data["is_superuser"] = False
        elif getattr(role, "is_student_role", False):
            cleaned_data["is_staff"] = False
            cleaned_data["is_superuser"] = False

        if not getattr(role, "is_student_role", False):
            cleaned_data["student_mobile_number"] = ""
            cleaned_data["guardian_name"] = ""
            cleaned_data["guardian_mobile_number"] = ""

        if slug == "admin":
            cleaned_data["assigned_class"] = None
            cleaned_data["teaching_classes"] = self.fields["teaching_classes"].queryset.none()
        elif slug == "teacher":
            cleaned_data["assigned_class"] = None
        elif getattr(role, "is_student_role", False):
            cleaned_data["teaching_classes"] = self.fields["teaching_classes"].queryset.none()

        return cleaned_data


class UserCreateForm(UserForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["password1"].required = True
        self.fields["password2"].required = True

    def save(self, commit=True):
        user = super().save(commit=False)
        password = self.cleaned_data.get("password1")
        if password:
            user.set_password(password)
        if commit:
            user.save()
            self.save_m2m()
        return user


class UserUpdateForm(UserForm):
    def save(self, commit=True):
        user = super().save(commit=False)
        password = self.cleaned_data.get("password1")
        if password:
            user.set_password(password)
        if commit:
            user.save()
            self.save_m2m()
        return user


class AcademicClassForm(forms.ModelForm):
    class Meta:
        model = AcademicClass
        fields = ["name", "display_order"]


    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        field_class = "w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm text-slate-900 placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-sky-500/70 focus:border-sky-500/70"
        for field in self.fields.values():
            field.widget.attrs.update({"class": field_class})


class SubjectForm(forms.ModelForm):
    class Meta:
        model = Subject
        fields = ["academic_class", "name"]


    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        field_class = "w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm text-slate-900 placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-sky-500/70 focus:border-sky-500/70"
        for field in self.fields.values():
            field.widget.attrs.update({"class": field_class})


class ChapterForm(forms.ModelForm):
    academic_class = forms.ModelChoiceField(
        queryset=AcademicClass.objects.all().order_by("display_order", "name"),
        required=True,
        label="Class",
    )

    class Meta:
        model = Chapter
        fields = ["academic_class", "subject", "number", "title"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # If this is a bound form, use submitted class to filter subjects
        if "academic_class" in self.data:
            try:
                class_id = int(self.data.get("academic_class"))
                self.fields["subject"].queryset = Subject.objects.filter(
                    academic_class_id=class_id
                ).order_by("name")
            except (TypeError, ValueError):
                self.fields["subject"].queryset = Subject.objects.none()
        elif self.instance.pk and self.instance.subject_id:
            # When editing, pre-select class and restrict subjects
            academic_class = self.instance.subject.academic_class
            self.fields["academic_class"].initial = academic_class
            self.fields["subject"].queryset = Subject.objects.filter(
                academic_class=academic_class
            ).order_by("name")
        else:
            self.fields["subject"].queryset = Subject.objects.none()

        field_class = "w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm text-slate-900 placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-sky-500/70 focus:border-sky-500/70"
        for field in self.fields.values():
            field.widget.attrs.update({"class": field_class})

    def clean(self):
        cleaned_data = super().clean()
        academic_class = cleaned_data.get("academic_class")
        subject = cleaned_data.get("subject")
        if academic_class and subject and subject.academic_class_id != academic_class.id:
            self.add_error("subject", "Subject does not belong to the selected class.")
        return cleaned_data
