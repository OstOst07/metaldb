from django.test import TestCase, Client
from django.contrib.auth.models import User, Group
from .models import Band, Genre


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


class BandCreateIntegrationTests(TestCase):
    def setUp(self):
        self.client = Client()

        self.admin_group = Group.objects.create(name="Admin")

        self.admin_user = User.objects.create_user(
            username="admin2",
            password="testpass123"
        )
        self.admin_user.groups.add(self.admin_group)

        self.normal_user = User.objects.create_user(
            username="normal2",
            password="testpass123"
        )

    def test_admin_can_create_band(self):
        self.client.login(username="admin2", password="testpass123")

        response = self.client.post(
            "/api/bands/create/",
            data='{"name":"Metallica","genre":"Thrash Metal","formed_year":1981,"country":"USA"}',
            content_type="application/json"
        )

        self.assertEqual(response.status_code, 201)
        self.assertTrue(Band.objects.filter(name="Metallica").exists())
        self.assertTrue(Genre.objects.filter(name="Thrash Metal").exists())

    def test_normal_user_cannot_create_band(self):
        self.client.login(username="normal2", password="testpass123")

        response = self.client.post(
            "/api/bands/create/",
            data='{"name":"Slayer","genre":"Thrash Metal","formed_year":1981,"country":"USA"}',
            content_type="application/json"
        )

        self.assertEqual(response.status_code, 403)

    def test_anonymous_user_cannot_create_band(self):
        response = self.client.post(
            "/api/bands/create/",
            data='{"name":"Ghost","genre":"Heavy Metal","formed_year":2006,"country":"Sweden"}',
            content_type="application/json"
        )

        self.assertEqual(response.status_code, 401)


class BandUpdateIntegrationTests(TestCase):
    def setUp(self):
        self.client = Client()

        self.genre = Genre.objects.create(name="Heavy Metal")
        self.new_genre = Genre.objects.create(name="Black Metal")

        self.band = Band.objects.create(
            name="Old Band",
            genre=self.genre,
            formed_year=1990,
            country="Norway"
        )

    def test_update_band_with_form_post(self):
        response = self.client.post(
            f"/api/bands/edit/{self.band.id}/",
            data={
                "name": "Updated Band",
                "genre": self.new_genre.id,
                "country": "Sweden"
            }
        )

        self.assertEqual(response.status_code, 302)

        self.band.refresh_from_db()
        self.assertEqual(self.band.name, "Updated Band")
        self.assertEqual(self.band.genre, self.new_genre)
        self.assertEqual(self.band.country, "Sweden")