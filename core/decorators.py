from functools import wraps

from django.contrib.auth import REDIRECT_FIELD_NAME
from django.core.exceptions import PermissionDenied
from django.shortcuts import redirect
from django.utils.decorators import method_decorator


def role_required(*roles):
    """
    Декоратор для проверки роли пользователя.

    Анонимные пользователи перенаправляются на страницу входа.
    Аутентифицированные с неверной ролью получают 403.
    """

    def decorator(view_func):
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            if request.user.is_authenticated and request.user.role in roles:
                return view_func(request, *args, **kwargs)

            if not request.user.is_authenticated:
                from django.conf import settings
                return redirect(settings.LOGIN_URL)

            raise PermissionDenied(
                "У вас нет прав для доступа к этой странице."
            )

        return _wrapped_view

    return decorator


def role_required_cbv(*roles):
    def decorator(view_func):
        return role_required(*roles)(view_func)

    return decorator
