from django.test import TestCase, RequestFactory
from django.contrib.auth import get_user_model
from django.core.exceptions import PermissionDenied

from core.decorators import role_required

User = get_user_model()


class RoleRequiredDecoratorTest(TestCase):
    """
    Тесты декоратора role_required.

    Проверяем четыре сценария:
    1. Анонимный пользователь → редирект на логин (302).
    2. Клиент пытается зайти на агентский view → 403 Forbidden.
    3. Агент заходит на агентский view → 200 OK.
    4. Админ заходит на view с ролями ["agent", "admin"] → 200 OK.
    """

    def setUp(self):
        """Создаём тестовых пользователей для каждого типа роли."""
        self.factory = RequestFactory()

        # Клиент
        self.client_user = User.objects.create_user(
            username="client_test",
            password="testpass123",
            role="client",
        )

        # Агент
        self.agent_user = User.objects.create_user(
            username="agent_test",
            password="testpass123",
            role="agent",
        )

        # Админ
        self.admin_user = User.objects.create_user(
            username="admin_test",
            password="testpass123",
            role="admin",
        )

    def _make_request(self, user=None):
        """
        Вспомогательная функция: создаёт HTTP-запрос с указанным пользователем.
        """
        request = self.factory.get("/test/")
        if user:
            request.user = user
        else:
            # Анонимный пользователь
            from django.contrib.auth.models import AnonymousUser
            request.user = AnonymousUser()
        return request

    def test_anonymous_user_redirect(self):
        """
        Тест 1: Анонимный пользователь перенаправляется на страницу входа.

        Декоратор role_required проверяет is_authenticated.
        Если False — редирект на LOGIN_URL (302).
        """

        @role_required("agent")
        def view_func(request):
            return "OK"

        request = self._make_request(user=None)
        response = view_func(request)
        # Должен быть редирект (302) на страницу входа
        self.assertEqual(response.status_code, 302)
        # Проверяем, что редирект идёт на страницу логина
        self.assertIn("login", response.url)

    def test_client_on_agent_view_403(self):
        """
        Тест 2: Клиент пытается зайти на view с ролью agent.

        Пользователь аутентифицирован, но его роль ("client") не входит
        в разрешённый список ("agent"). Должен вернуться 403.
        """

        @role_required("agent")
        def view_func(request):
            return "OK"

        request = self._make_request(user=self.client_user)
        # Должна быть выброшена PermissionDenied (403)
        with self.assertRaises(PermissionDenied):
            view_func(request)

    def test_agent_on_agent_view_200(self):
        """
        Тест 3: Агент заходит на view с ролью agent.

        Роль пользователя совпадает с разрешённой — доступ открыт.
        """

        @role_required("agent")
        def view_func(request):
            return "OK"

        request = self._make_request(user=self.agent_user)
        response = view_func(request)
        # Должен вернуться текст "OK" (200)
        self.assertEqual(response, "OK")

    def test_admin_on_agent_view_200(self):
        """
        Тест 4: Админ заходит на view с ролями ["agent", "admin"].

        Админ имеет роль "admin", которая входит в список ["agent", "admin"].
        """

        @role_required("agent", "admin")
        def view_func(request):
            return "OK"

        request = self._make_request(user=self.admin_user)
        response = view_func(request)
        # Админ есть в списке разрешённых ролей → OK
        self.assertEqual(response, "OK")

    def test_multiple_roles_allowed(self):
        """
        Доп. тест: несколько разрешённых ролей.

        Если view принимает ["client", "agent"], то клиент и агент
        должны получить доступ, а админ — 403.
        """

        @role_required("client", "agent")
        def view_func(request):
            return "OK"

        # Клиент — разрешён
        request = self._make_request(user=self.client_user)
        self.assertEqual(view_func(request), "OK")

        # Агент — разрешён
        request = self._make_request(user=self.agent_user)
        self.assertEqual(view_func(request), "OK")

        # Админ — не разрешён
        request = self._make_request(user=self.admin_user)
        with self.assertRaises(PermissionDenied):
            view_func(request)
