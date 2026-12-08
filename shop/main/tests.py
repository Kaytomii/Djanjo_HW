from django.test import TestCase

from django.contrib.auth.models import Group, User

from .models import (
    Book,
    Buyer,
    Contact,
    Product,
    QuestionnaireResponse,
    Reader,
    Seller,
)


# Перевіряємо збереження валідних відповідей і показ помилок для некоректних.
class QuestionnaireViewTests(TestCase):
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


class ContactViewTests(TestCase):
    def setUp(self):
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


class LibraryViewTests(TestCase):
    def setUp(self):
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


class SalesViewTests(TestCase):
    def setUp(self):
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
