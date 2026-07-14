from django.test import TestCase, Client
from django.contrib.auth.models import User, Group
from .models import Band, Genre, BandPerson, Person, Review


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


class BandArchiveDeleteIntegrationTests(TestCase):
    def setUp(self):
        self.client = Client()

        self.genre = Genre.objects.create(name="Heavy Metal")

        self.band = Band.objects.create(
            name="Test Band",
            genre=self.genre,
            formed_year=2000,
            country="Norway"
        )

    def test_archive_band(self):
        response = self.client.post(
            f"/api/bands/archive/{self.band.id}/"
        )

        self.assertEqual(response.status_code, 302)

        self.band.refresh_from_db()
        self.assertTrue(self.band.is_archived)

    def test_delete_band(self):
        response = self.client.post(
            f"/api/bands/delete/{self.band.id}/"
        )

        self.assertEqual(response.status_code, 302)

        self.assertFalse(
            Band.objects.filter(id=self.band.id).exists()
        )


class BandArchiveDeleteIntegrationTests(TestCase):
    def setUp(self):
        self.client = Client()

        self.genre = Genre.objects.create(
            name="Heavy Metal"
        )

        self.band = Band.objects.create(
            name="Test Band",
            genre=self.genre,
            formed_year=2000,
            country="Norway"
        )

    def test_archive_band(self):
        response = self.client.post(
            f"/api/bands/archive/{self.band.id}/"
        )

        self.assertEqual(response.status_code, 302)

        self.band.refresh_from_db()
        self.assertTrue(self.band.is_archived)

    def test_delete_band(self):
        response = self.client.post(
            f"/api/bands/delete/{self.band.id}/"
        )

        self.assertEqual(response.status_code, 302)

        band_exists = Band.objects.filter(
            id=self.band.id
        ).exists()

        self.assertFalse(band_exists)


class BandPersonLinkIntegrationTests(TestCase):
    def setUp(self):
        self.client = Client()

        self.genre = Genre.objects.create(name="Black Metal")

        self.band = Band.objects.create(
            name="Test Band",
            genre=self.genre,
            formed_year=1995,
            country="Norway"
        )

        self.person = Person.objects.create(
            name="Test Musician",
            birth_year=1975,
            country="Norway"
        )

    def test_link_person_to_band(self):
        response = self.client.post(
            "/api/bands/add-person/",
            data='{"band_id": %s, "person_id": %s, "role": "Guitar", "joined_year": 1995}' % (self.band.id, self.person.id),
            content_type="application/json"
        )

        self.assertEqual(response.status_code, 201)

        link_exists = BandPerson.objects.filter(
            band=self.band,
            person=self.person,
            role="Guitar"
        ).exists()

        self.assertTrue(link_exists)

    def test_remove_person_from_band(self):
        link = BandPerson.objects.create(
            band=self.band,
            person=self.person,
            role="Vocals",
            joined_year=1995
        )

        response = self.client.post(
            f"/api/bands/remove-person/{link.id}/"
        )

        self.assertEqual(response.status_code, 200)

        self.assertFalse(
            BandPerson.objects.filter(id=link.id).exists()
        )


class BandBrowseSearchIntegrationTests(TestCase):
    def setUp(self):
        self.client = Client()

        self.metal_genre = Genre.objects.create(name="Heavy Metal")
        self.black_genre = Genre.objects.create(name="Black Metal")

        Band.objects.create(
            name="Metallica",
            genre=self.metal_genre,
            formed_year=1981,
            country="USA"
        )

        Band.objects.create(
            name="Mayhem",
            genre=self.black_genre,
            formed_year=1984,
            country="Norway"
        )

        Band.objects.create(
            name="Archived Band",
            genre=self.metal_genre,
            formed_year=2000,
            country="Sweden",
            is_archived=True
        )

    def test_browse_returns_active_bands(self):
        response = self.client.get("/api/bands/browse/")

        self.assertEqual(response.status_code, 200)

        data = response.json()
        names = [band["name"] for band in data["bands"]]

        self.assertIn("Metallica", names)
        self.assertIn("Mayhem", names)
        self.assertNotIn("Archived Band", names)

    def test_search_returns_matching_band(self):
        response = self.client.get(
            "/api/bands/browse/",
            {"search": "Metal"}
        )

        self.assertEqual(response.status_code, 200)

        data = response.json()
        names = [band["name"] for band in data["bands"]]

        self.assertIn("Metallica", names)
        self.assertNotIn("Mayhem", names)

    def test_search_is_case_insensitive(self):
        response = self.client.get(
            "/api/bands/browse/",
            {"search": "metallica"}
        )

        self.assertEqual(response.status_code, 200)

        data = response.json()

        self.assertEqual(len(data["bands"]), 1)
        self.assertEqual(data["bands"][0]["name"], "Metallica")

    def test_search_with_no_match_returns_empty_list(self):
        response = self.client.get(
            "/api/bands/browse/",
            {"search": "Nonexistent"}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["bands"], [])

class BandFilterSortIntegrationTests(TestCase):
    def setUp(self):
        self.client = Client()

        self.heavy_metal = Genre.objects.create(name="Heavy Metal")
        self.black_metal = Genre.objects.create(name="Black Metal")

        Band.objects.create(
            name="Metallica",
            genre=self.heavy_metal,
            formed_year=1981,
            country="USA"
        )

        Band.objects.create(
            name="Mayhem",
            genre=self.black_metal,
            formed_year=1984,
            country="Norway"
        )

        Band.objects.create(
            name="Bathory",
            genre=self.black_metal,
            formed_year=1983,
            country="Sweden"
        )

    def test_filter_by_genre(self):
        response = self.client.get(
            "/api/bands/",
            {"genre": "Black Metal"}
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Mayhem")
        self.assertContains(response, "Bathory")
        self.assertNotContains(response, "Metallica")

    def test_filter_by_country(self):
        response = self.client.get(
            "/api/bands/",
            {"country": "Norway"}
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Mayhem")
        self.assertNotContains(response, "Metallica")
        self.assertNotContains(response, "Bathory")

    def test_sort_by_name(self):
        response = self.client.get(
            "/api/bands/",
            {"sort": "name"}
        )

        self.assertEqual(response.status_code, 200)

        bands = list(response.context["bands"])

        self.assertEqual(
            [band.name for band in bands],
            ["Bathory", "Mayhem", "Metallica"]
        )

    def test_sort_by_year(self):
        response = self.client.get(
            "/api/bands/",
            {"sort": "year"}
        )

        self.assertEqual(response.status_code, 200)

        bands = list(response.context["bands"])

        self.assertEqual(
            [band.name for band in bands],
            ["Metallica", "Bathory", "Mayhem"]
        )

class ReviewSubmissionIntegrationTests(TestCase):
    def setUp(self):
        self.client = Client()

        self.genre = Genre.objects.create(name="Heavy Metal")

        self.band = Band.objects.create(
            name="Metallica",
            genre=self.genre,
            formed_year=1981,
            country="USA"
        )

    def test_submit_review_api(self):
        response = self.client.post(
            f"/api/bands/{self.band.id}/reviews/submit/",
            data='{"rating":5,"comment":"Great band"}',
            content_type="application/json"
        )

        self.assertEqual(response.status_code, 201)

        review = Review.objects.get(band=self.band)

        self.assertEqual(review.rating, 5)
        self.assertEqual(review.comment, "Great band")

    def test_submit_review_form(self):
        response = self.client.post(
            f"/api/bands/{self.band.id}/reviews/submit-form/",
            data={
                "rating": 4,
                "comment": "Very good"
            }
        )

        self.assertEqual(response.status_code, 302)

        review = Review.objects.get(band=self.band)

        self.assertEqual(review.rating, 4)
        self.assertEqual(review.comment, "Very good")

    def test_submit_review_to_missing_band_returns_404(self):
        response = self.client.post(
            "/api/bands/99999/reviews/submit/",
            data='{"rating":5,"comment":"Test"}',
            content_type="application/json"
        )

        self.assertEqual(response.status_code, 404)

class ReviewSubmissionIntegrationTests(TestCase):
    def setUp(self):
        self.client = Client()

        self.genre = Genre.objects.create(
            name="Heavy Metal"
        )

        self.band = Band.objects.create(
            name="Metallica",
            genre=self.genre,
            formed_year=1981,
            country="USA"
        )

    def test_submit_review_api(self):
        response = self.client.post(
            f"/api/bands/{self.band.id}/reviews/submit/",
            data='{"rating": 5, "comment": "Great band"}',
            content_type="application/json"
        )

        self.assertEqual(response.status_code, 201)

        review = Review.objects.get(band=self.band)

        self.assertEqual(review.rating, 5)
        self.assertEqual(review.comment, "Great band")

    def test_submit_review_form(self):
        response = self.client.post(
            f"/api/bands/{self.band.id}/reviews/submit-form/",
            data={
                "rating": 4,
                "comment": "Very good"
            }
        )

        self.assertEqual(response.status_code, 302)

        review = Review.objects.get(band=self.band)

        self.assertEqual(review.rating, 4)
        self.assertEqual(review.comment, "Very good")

    def test_submit_review_invalid_band(self):
        response = self.client.post(
            "/api/bands/9999/reviews/submit/",
            data='{"rating":5,"comment":"Test"}',
            content_type="application/json"
        )

        self.assertEqual(response.status_code, 404)

class ReviewEditDeleteIntegrationTests(TestCase):
    def setUp(self):
        self.client = Client()

        self.user = User.objects.create_user(
            username="reviewuser",
            password="testpass123"
        )

        self.other_user = User.objects.create_user(
            username="otheruser",
            password="testpass123"
        )

        self.genre = Genre.objects.create(name="Heavy Metal")

        self.band = Band.objects.create(
            name="Metallica",
            genre=self.genre,
            formed_year=1981,
            country="USA"
        )

        self.review = Review.objects.create(
            user=self.user,
            band=self.band,
            rating=4,
            comment="Good band"
        )

    def test_owner_can_edit_review(self):
        self.client.login(
            username="reviewuser",
            password="testpass123"
        )

        response = self.client.post(
            f"/api/reviews/{self.review.id}/edit/",
            data={
                "rating": 5,
                "comment": "Amazing band"
            }
        )

        self.assertEqual(response.status_code, 302)

        self.review.refresh_from_db()

        self.assertEqual(self.review.rating, 5)
        self.assertEqual(self.review.comment, "Amazing band")

    def test_other_user_cannot_edit_review(self):
        self.client.login(
            username="otheruser",
            password="testpass123"
        )

        response = self.client.post(
            f"/api/reviews/{self.review.id}/edit/",
            data={
                "rating": 1,
                "comment": "Changed"
            }
        )

        self.assertEqual(response.status_code, 403)

        self.review.refresh_from_db()

        self.assertEqual(self.review.rating, 4)
        self.assertEqual(self.review.comment, "Good band")

    def test_owner_can_delete_review(self):
        self.client.login(
            username="reviewuser",
            password="testpass123"
        )

        response = self.client.post(
            f"/api/reviews/{self.review.id}/delete/"
        )

        self.assertEqual(response.status_code, 302)

        self.assertFalse(
            Review.objects.filter(id=self.review.id).exists()
        )

    def test_other_user_cannot_delete_review(self):
        self.client.login(
            username="otheruser",
            password="testpass123"
        )

        response = self.client.post(
            f"/api/reviews/{self.review.id}/delete/"
        )

        self.assertEqual(response.status_code, 403)

        self.assertTrue(
            Review.objects.filter(id=self.review.id).exists()
        )

class ReviewSubmissionIntegrationTests(TestCase):
    def setUp(self):
        self.client = Client()

        self.genre = Genre.objects.create(name="Heavy Metal")

        self.band = Band.objects.create(
            name="Metallica",
            genre=self.genre,
            formed_year=1981,
            country="USA"
        )

    def test_submit_review_api(self):
        response = self.client.post(
            f"/api/bands/{self.band.id}/reviews/submit/",
            data='{"rating":5,"comment":"Great band"}',
            content_type="application/json"
        )

        self.assertEqual(response.status_code, 201)

        review = Review.objects.get(band=self.band)

        self.assertEqual(review.rating, 5)
        self.assertEqual(review.comment, "Great band")

    def test_submit_review_form(self):
        response = self.client.post(
            f"/api/bands/{self.band.id}/reviews/submit-form/",
            data={
                "rating": 4,
                "comment": "Very good"
            }
        )

        self.assertEqual(response.status_code, 302)

        review = Review.objects.get(band=self.band)

        self.assertEqual(review.rating, 4)
        self.assertEqual(review.comment, "Very good")

    def test_submit_review_to_missing_band_returns_404(self):
        response = self.client.post(
            "/api/bands/99999/reviews/submit/",
            data='{"rating":5,"comment":"Test"}',
            content_type="application/json"
        )

        self.assertEqual(response.status_code, 404)