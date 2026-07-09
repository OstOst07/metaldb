from django.test import TestCase, Client
from django.contrib.auth.models import User, Group


class AuthAndRoleTests(TestCase):
    def setUp(self):
        self.client = Client()

        self.admin_group = Group.objects.create(name="Admin")

        self.admin_user = User.objects.create_user(
            username="admin",
            password="testpass123"
        )
        self.admin_user.groups.add(self.admin_group)

        self.normal_user = User.objects.create_user(
            username="normal",
            password="testpass123"
        )

    def test_login_success(self):
        response = self.client.post(
            "/api/login/",
            data='{"username":"admin","password":"testpass123"}',
            content_type="application/json"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["message"], "Login successful")

    def test_login_wrong_password(self):
        response = self.client.post(
            "/api/login/",
            data='{"username":"admin","password":"wrong"}',
            content_type="application/json"
        )

        self.assertEqual(response.status_code, 401)

    def test_admin_only_requires_login(self):
        response = self.client.get("/api/admin-only/")

        self.assertEqual(response.status_code, 302)

    def test_admin_user_can_access_admin_only(self):
        self.client.login(username="admin", password="testpass123")

        response = self.client.get("/api/admin-only/")

        self.assertEqual(response.status_code, 200)

    def test_normal_user_cannot_access_admin_only(self):
        self.client.login(username="normal", password="testpass123")

        response = self.client.get("/api/admin-only/")

        self.assertEqual(response.status_code, 302)