from django.test import TestCase

from django.contrib.auth.models import Group, User

from .models import (
    Book,
    Buyer,
    Category,
    Contact,
    PoemAuthor,
    Product,
    QuestionnaireResponse,
    Reader,
    Seller,
)


class RulesAcceptedTestCase(TestCase):
    def setUp(self):
        super().setUp()
        self.client.cookies["accepted_rules"] = "1"


# Перевіряємо збереження валідних відповідей і показ помилок для некоректних.
class QuestionnaireViewTests(RulesAcceptedTestCase):
    def test_valid_submission_is_saved(self):
        response = self.client.post(
            "/questions/",
            {
                "full_name": "Олена Приклад",
                "email": "olena@example.com",
                "age": 25,
                "topic": "delivery",
                "visit_date": "2026-12-01",
                "rating": 8,
                "comment": "Підкажіть час доставки",
                "accepted_terms": "on",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Дякуємо! Ваші відповіді збережено.")
        self.assertEqual(QuestionnaireResponse.objects.count(), 1)
        self.assertEqual(
            QuestionnaireResponse.objects.get().full_name,
            "Олена Приклад",
        )

    def test_invalid_submission_displays_errors_without_saving(self):
        response = self.client.post(
            "/questions/",
            {
                "full_name": "",
                "email": "непошта",
                "age": 0,
                "topic": "invalid",
                "visit_date": "не дата",
                "rating": 11,
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "This field is required.")
        self.assertContains(response, "Enter a valid email address.")
        self.assertEqual(QuestionnaireResponse.objects.count(), 0)


class ContactViewTests(RulesAcceptedTestCase):
    def setUp(self):
        super().setUp()
        self.contact = Contact.objects.create(
            first_name="Ivan",
            last_name="Petrenko",
            email="ivan@example.com",
            phone="+380501234567",
            notes="Test contact",
        )

    def test_add_edit_search_and_delete_contact(self):
        response = self.client.post(
            "/contacts/add/",
            {
                "first_name": "Olena",
                "last_name": "Shevchenko",
                "email": "olena@example.com",
                "phone": "+380671112233",
                "notes": "Friend",
            },
        )
        self.assertRedirects(response, "/contacts/")
        self.assertEqual(Contact.objects.count(), 2)

        response = self.client.post(
            f"/contacts/{self.contact.id}/edit/",
            {
                "first_name": "Ihor",
                "last_name": "Petrenko",
                "email": "ihor@example.com",
                "phone": "+380501234567",
                "notes": "Updated",
            },
        )
        self.assertRedirects(response, "/contacts/")
        self.contact.refresh_from_db()
        self.assertEqual(self.contact.first_name, "Ihor")

        response = self.client.get("/contacts/?search=Petrenko")
        self.assertContains(response, "Ihor")

        response = self.client.post(f"/contacts/{self.contact.id}/delete/")
        self.assertRedirects(response, "/contacts/")
        self.assertFalse(Contact.objects.filter(id=self.contact.id).exists())


class LibraryViewTests(RulesAcceptedTestCase):
    def setUp(self):
        super().setUp()
        Book.objects.create(
            title="Available Book",
            author="Author One",
            publication_year=2020,
            genre="Novel",
            publisher="Publisher One",
            is_available=True,
        )
        Book.objects.create(
            title="Borrowed Book",
            author="Author Two",
            publication_year=2018,
            genre="Science",
            publisher="Publisher Two",
            is_available=False,
        )

    def test_reader_registration_and_available_books(self):
        response = self.client.post(
            "/library/register/",
            {
                "username": "reader1",
                "first_name": "Ivan",
                "last_name": "Ivanov",
                "email": "reader@example.com",
                "phone": "+380501112233",
                "password1": "StrongReader123",
                "password2": "StrongReader123",
            },
        )
        self.assertRedirects(response, "/library/books/")
        self.assertTrue(
            User.objects.get(username="reader1").groups.filter(name="Readers").exists()
        )

        response = self.client.get("/library/books/?mode=available")
        self.assertContains(response, "Available Book")
        self.assertNotContains(response, "Borrowed Book")

    def test_reader_cannot_open_readers_page(self):
        user = User.objects.create_user(
            username="reader2",
            password="StrongReader123",
        )
        reader_group = Group.objects.get(name="Readers")
        user.groups.add(reader_group)
        Reader.objects.create(
            user=user,
            first_name="Petro",
            last_name="Petrenko",
            phone="+380671112233",
            email="petro@example.com",
        )
        self.client.login(username="reader2", password="StrongReader123")
        response = self.client.get("/library/readers/")
        self.assertEqual(response.status_code, 302)


class SalesViewTests(RulesAcceptedTestCase):
    def setUp(self):
        super().setUp()
        self.buyer = Buyer.objects.create(
            first_name="Alex",
            last_name="Buyer",
            phone="+10000000001",
            email="alex@example.com",
        )
        self.seller = Seller.objects.create(
            first_name="Sam",
            last_name="Seller",
            phone="+10000000002",
            email="sam@example.com",
            hired_at="2024-01-15",
            position="salesperson",
        )
        self.product = Product.objects.create(
            name="Laptop",
            description="Portable computer",
        )

    def test_create_sale_and_display_related_records(self):
        response = self.client.post(
            "/sales/add/",
            {
                "buyer": self.buyer.id,
                "seller": self.seller.id,
                "product": self.product.id,
                "sold_at": "2026-12-08",
                "amount": "999.99",
            },
        )
        self.assertRedirects(response, "/sales/")
        self.assertEqual(self.buyer.sales.count(), 1)

        response = self.client.get("/sales/")
        self.assertContains(response, "Laptop")
        self.assertContains(response, "Alex Buyer")
        self.assertContains(response, "Sam Seller")
        self.assertContains(response, "999.99")


class AccountCookieTests(TestCase):
    def test_rules_gate_and_visit_counter(self):
        response = self.client.get("/")
        self.assertRedirects(response, "/rules/", fetch_redirect_response=False)
        self.assertEqual(self.client.cookies["visit_count"].value, "1")

        response = self.client.get("/rules/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.client.cookies["visit_count"].value, "2")
        self.assertIn("last_visit", self.client.cookies)

    def test_account_preferences_and_name_cookies(self):
        self.client.cookies["accepted_rules"] = "1"
        response = self.client.post(
            "/account/name/",
            {"name": "Andrew"},
        )
        self.assertRedirects(response, "/account/", fetch_redirect_response=False)
        self.assertEqual(self.client.cookies["account_name"].value, "Andrew")
        self.assertEqual(self.client.cookies["account_name"]["max-age"], 604800)

        response = self.client.post(
            "/account/preferences/",
            {"theme": "dark", "language": "en"},
        )
        self.assertRedirects(response, "/account/", fetch_redirect_response=False)
        self.assertEqual(self.client.cookies["theme"].value, "dark")
        self.assertEqual(self.client.cookies["language"].value, "en")

        response = self.client.get("/statistics/")
        self.assertContains(response, "Andrew")
        self.assertContains(response, "Dark")

        self.client.post("/account/name/clear/")
        self.assertEqual(self.client.cookies["account_name"].value, "")

    def test_request_limit_blocks_the_eleventh_request_in_a_minute(self):
        responses = [self.client.get("/rules/") for _ in range(11)]
        self.assertTrue(all(response.status_code == 200 for response in responses[:10]))
        self.assertEqual(responses[10].status_code, 429)


class CategoryAPITests(TestCase):
    def setUp(self):
        self.client.cookies["accepted_rules"] = "1"
        self.list_url = "/api/categories/"

    def test_category_crud(self):
        response = self.client.post(
            self.list_url,
            {"name": "Electronics"},
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 201)
        category_id = response.json()["id"]
        self.assertEqual(Category.objects.get().name, "Electronics")

        detail_url = f"{self.list_url}{category_id}/"
        response = self.client.get(detail_url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"id": category_id, "name": "Electronics"})

        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 1)

        response = self.client.patch(
            detail_url,
            {"name": "Devices"},
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["name"], "Devices")

        response = self.client.put(
            detail_url,
            {"name": "Home devices"},
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["name"], "Home devices")

        response = self.client.delete(detail_url)
        self.assertEqual(response.status_code, 204)
        self.assertFalse(Category.objects.exists())

        response = self.client.get(detail_url)
        self.assertEqual(response.status_code, 404)

    def test_category_name_is_required(self):
        response = self.client.post(
            self.list_url,
            {},
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("name", response.json())


class UtilityServiceAPITests(TestCase):
    def test_fortune_and_random_number_endpoints(self):
        response = self.client.get("/api/fortunes/random/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("fortune", response.json())

        response = self.client.get("/api/numbers/random/")
        self.assertEqual(response.status_code, 200)
        self.assertGreaterEqual(response.json()["number"], 0)
        self.assertLessEqual(response.json()["number"], 100)

        response = self.client.get("/api/numbers/random/?minimum=12&maximum=12")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["number"], 12)

        response = self.client.get("/api/numbers/random/?minimum=8&maximum=3")
        self.assertEqual(response.status_code, 400)

        response = self.client.get(
            "/api/numbers/set/?minimum=4&maximum=9&count=7"
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()["numbers"]), 7)
        self.assertTrue(all(4 <= number <= 9 for number in response.json()["numbers"]))

        response = self.client.get("/api/numbers/set/?count=101")
        self.assertEqual(response.status_code, 400)

    def test_poem_endpoints(self):
        self.assertGreater(PoemAuthor.objects.count(), 0)

        response = self.client.get("/api/poems/random/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("text", response.json())

        response = self.client.get("/api/poems/random/author/avery-lane/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["author"], "Avery Lane")

        response = self.client.get("/api/poems/random/theme/love/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["theme"], "Love")

        response = self.client.get("/api/poems/authors/")
        self.assertEqual(response.status_code, 200)
        self.assertTrue(any(author["name"] == "Avery Lane" for author in response.json()))

        response = self.client.get("/api/poems/themes/")
        self.assertEqual(response.status_code, 200)
        self.assertTrue(any(theme["slug"] == "love" for theme in response.json()))

        response = self.client.get("/api/poems/authors/avery-lane/titles/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("First Light", response.json()["titles"])

        response = self.client.get("/api/poems/themes/love/titles/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("A Shared Window", response.json()["titles"])
