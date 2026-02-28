from django.contrib.auth import authenticate, login, logout


def authenticate_user(request, username: str, password: str):
    user = authenticate(request, username=username, password=password)
    if user is not None and user.is_active:
        login(request, user)
        return user
    return None


def logout_user(request):
    logout(request)


def user_can_access_admin_dashboard(user) -> bool:
    if not user.is_authenticated:
        return False
    if user.is_superuser:
        return True
    role = getattr(user, "role", None)
    if role and getattr(role, "slug", None) == "admin":
        return True
    return False
