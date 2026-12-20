# -*- coding: utf-8 -*-
from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model

from blog.models import Post

User = get_user_model()


class BlogListViewTest(TestCase):
    def setUp(self):
        self.agent = User.objects.create_user(username="agent1", password="test123", role="agent")
        self.published = Post.objects.create(
            title="Test Post",
            slug="test-post",
            content="Post content",
            status="published",
            author=self.agent,
            country="turkey",
        )
        self.draft = Post.objects.create(
            title="Draft",
            slug="draft-post",
            content="Draft content",
            status="draft",
            author=self.agent,
            country="egypt",
        )

    def test_published_posts_visible(self):
        response = self.client.get(reverse("blog:blog_list"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Test Post")
        self.assertNotContains(response, "Draft")

    def test_search_posts(self):
        response = self.client.get(reverse("blog:blog_list"), {"search": "Test"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Test Post")


class BlogDetailViewTest(TestCase):
    def setUp(self):
        self.agent = User.objects.create_user(username="agent1", password="test123", role="agent")
        self.post = Post.objects.create(
            title="Test Post",
            slug="test-post",
            content="Post content",
            status="published",
            author=self.agent,
            country="thailand",
        )

    def test_post_detail_page(self):
        response = self.client.get(reverse("blog:blog_detail", args=[self.post.slug]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Post content")


class BlogCreateViewTest(TestCase):
    def setUp(self):
        self.agent = User.objects.create_user(username="agent1", password="test123", role="agent")
        self.client_user = User.objects.create_user(username="client1", password="test123", role="client")

    def test_client_cannot_create_post_403(self):
        self.client.login(username="client1", password="test123")
        response = self.client.get(reverse("blog:blog_create"))
        self.assertEqual(response.status_code, 403)

    def test_agent_can_create_post(self):
        self.client.login(username="agent1", password="test123")
        response = self.client.post(reverse("blog:blog_create"), {
            "title": "New Post",
            "slug": "new-post",
            "country": "egypt",
            "content": "New post content",
            "excerpt": "Short description",
            "status": "published",
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Post.objects.filter(title="New Post").exists())


class BlogEditViewTest(TestCase):
    def setUp(self):
        self.agent = User.objects.create_user(username="agent1", password="test123", role="agent")
        self.post = Post.objects.create(
            title="Old Post",
            slug="old-post",
            content="Old content",
            status="published",
            author=self.agent,
            country="greece",
        )

    def test_agent_can_edit_post(self):
        self.client.login(username="agent1", password="test123")
        response = self.client.post(reverse("blog:blog_edit", args=[self.post.pk]), {
            "title": "Updated Post",
            "slug": "old-post",
            "country": "greece",
            "content": "Updated content",
            "excerpt": "",
            "status": "published",
        })
        self.assertEqual(response.status_code, 302)
        self.post.refresh_from_db()
        self.assertEqual(self.post.title, "Updated Post")


class BlogDeleteViewTest(TestCase):
    def setUp(self):
        self.agent = User.objects.create_user(username="agent1", password="test123", role="agent")
        self.post = Post.objects.create(
            title="Delete Post",
            slug="delete-post",
            content="Content",
            status="published",
            author=self.agent,
            country="italy",
        )

    def test_agent_can_delete_post(self):
        self.client.login(username="agent1", password="test123")
        response = self.client.get(reverse("blog:blog_delete", args=[self.post.pk]))
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Post.objects.filter(pk=self.post.pk).exists())


class FeedbackViewTest(TestCase):
    def setUp(self):
        self.client = Client()

    def test_feedback_page_loads(self):
        response = self.client.get(reverse("core:feedback"))
        self.assertEqual(response.status_code, 200)

    def test_feedback_form_valid(self):
        response = self.client.post(reverse("core:feedback"), {
            "name": "Ivan Ivanov",
            "email": "ivan@example.com",
            "message": "This is a test message for the feedback form",
        })
        self.assertEqual(response.status_code, 302)

    def test_feedback_empty_name_rejected(self):
        response = self.client.post(reverse("core:feedback"), {
            "name": "",
            "email": "ivan@example.com",
            "message": "Test message",
        })
        self.assertEqual(response.status_code, 200)
        html = response.content.decode("utf-8")
        self.assertIn("required", html.lower())

    def test_feedback_short_message_rejected(self):
        response = self.client.post(reverse("core:feedback"), {
            "name": "Ivan",
            "email": "ivan@example.com",
            "message": "Short",
        })
        self.assertEqual(response.status_code, 200)
        html = response.content.decode("utf-8")
        self.assertIn("10", html)
