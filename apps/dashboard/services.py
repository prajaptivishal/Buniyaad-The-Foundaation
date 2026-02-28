from django.db.models import Q

from apps.accounts.models import AcademicClass, CustomUser, Role


def filter_users_for_admin(
    search_term: str | None = None,
    role_id: int | None = None,
    class_id: int | None = None,
    is_active: bool | None = None,
    order_by: str = "-date_joined",
):
    qs = CustomUser.objects.select_related(
        "role",
        "assigned_class",
    )

    if search_term:
        qs = qs.filter(
            Q(first_name__icontains=search_term)
            | Q(last_name__icontains=search_term)
            | Q(username__icontains=search_term)
            | Q(email__icontains=search_term)
        )

    if role_id:
        qs = qs.filter(role_id=role_id)

    if class_id:
        qs = qs.filter(assigned_class_id=class_id)

    if is_active is not None:
        qs = qs.filter(is_active=is_active)

    if order_by:
        qs = qs.order_by(order_by)

    return qs


def get_filter_options():
    roles = Role.objects.all().order_by("name")
    classes = AcademicClass.objects.all().order_by("display_order", "name")
    return roles, classes

