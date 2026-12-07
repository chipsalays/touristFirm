from functools import wraps

from django.contrib.auth import REDIRECT_FIELD_NAME
from django.core.exceptions import PermissionDenied
from django.shortcuts import redirect
from django.utils.decorators import method_decorator


def role_required(*roles):
    """
    Декоратор для проверки роли пользователя.

    Аргументы:
        *roles — список допустимых ролей (например, "client", "agent", "admin").

    Поведение:
        - Если пользователь не аутентифицирован — редирект на страницу входа.
        - Если пользователь аутентифицирован, но его роли нет в списке —
          возвращает 403 Forbidden (не редирект, а ошибка доступа).

    Пример использования:
        @role_required("agent", "admin")
        def agent_view(request):
            ...

        # Для class-based views:
        @method_decorator(role_required("agent", "admin"), name="dispatch")
        class AgentView(View):
            ...
    """

    def decorator(view_func):
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            # Проверяем: пользователь аутентифицирован И его роль в списке
            if request.user.is_authenticated and request.user.role in roles:
                # Роль разрешена — вызываем view
                return view_func(request, *args, **kwargs)

            # Не аутентифицирован — редирект на логин
            if not request.user.is_authenticated:
                from django.conf import settings
                return redirect(settings.LOGIN_URL)

            # Аутентифицирован, но роль не разрешена — 403 Forbidden
            raise PermissionDenied(
                "У вас нет прав для доступа к этой странице."
            )

        return _wrapped_view

    return decorator


# =============================================================================
# Декоратор для class-based views
# =============================================================================

def role_required_cbv(*roles):
    """
    Обёртка для использования role_required с class-based views.

    Возвращает декоратор, который можно применить к dispatch() класса.

    Пример:
        @method_decorator(role_required_cbv("agent"), name="dispatch")
        class AgentDashboard(View):
            ...
    """

    def decorator(view_func):
        return role_required(*roles)(view_func)

    return decorator
