from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model

User = get_user_model()


class UserListViewTest(TestCase):
    def setUp(self):
        self.client_user = User.objects.create_user(username="client1", password="test123", role="client")
        self.agent_user = User.objects.create_user(username="agent1", password="test123", role="agent")
        self.admin_user = User.objects.create_superuser(username="admin1", password="test123", role="admin")

    def test_admin_sees_users(self):
        self.client.login(username="admin1", password="test123")
        response = self.client.get(reverse("adminpanel:user_list"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "client1")
        self.assertContains(response, "agent1")

    def test_agent_gets_403(self):
        self.client.login(username="agent1", password="test123")
        response = self.client.get(reverse("adminpanel:user_list"))
        self.assertEqual(response.status_code, 403)

    def test_client_gets_403(self):
        self.client.login(username="client1", password="test123")
        response = self.client.get(reverse("adminpanel:user_list"))
        self.assertEqual(response.status_code, 403)

    def test_admin_changes_role(self):
        self.client.login(username="admin1", password="test123")
        self.client.post(reverse("adminpanel:change_role", args=[self.client_user.pk]), {"role": "agent"})
        self.client_user.refresh_from_db()
        self.assertEqual(self.client_user.role, "agent")

    def test_admin_cant_demote_self(self):
        self.client.login(username="admin1", password="test123")
        response = self.client.post(reverse("adminpanel:change_role", args=[self.admin_user.pk]), {"role": "client"})
        self.assertEqual(response.status_code, 302)
        self.admin_user.refresh_from_db()
        self.assertEqual(self.admin_user.role, "admin")

    def test_admin_cant_block_self(self):
        self.client.login(username="admin1", password="test123")
        response = self.client.post(reverse("adminpanel:toggle_active", args=[self.admin_user.pk]))
        self.assertEqual(response.status_code, 302)
        self.admin_user.refresh_from_db()
        self.assertTrue(self.admin_user.is_active)

    def test_admin_blocks_user(self):
        self.client.login(username="admin1", password="test123")
        self.client.post(reverse("adminpanel:toggle_active", args=[self.client_user.pk]))
        self.client_user.refresh_from_db()
        self.assertFalse(self.client_user.is_active)
