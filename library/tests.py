from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase

from .models import Author, Book


class BookAPITests(APITestCase):
    def setUp(self):
        self.author = Author.objects.create(first_name="Лев", last_name="Толстой")
        self.other_author = Author.objects.create(first_name="Фёдор", last_name="Достоевский")
        self.book = Book.objects.create(
            title="Война и мир", author=self.author, isbn="9785170000001", published_year=1869
        )
        Book.objects.create(
            title="Анна Каренина", author=self.author, isbn="9785170000002", published_year=1877
        )
        self.user = get_user_model().objects.create_user(username="tester", password="pass-12345-x")
        self.token = Token.objects.create(user=self.user)

    def auth(self):
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {self.token.key}")

    def test_list_is_public_and_paginated(self):
        response = self.client.get("/api/books/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("results", response.data)
        self.assertIn("count", response.data)

    def test_retrieve_is_public(self):
        response = self.client.get(f"/api/books/{self.book.pk}/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["title"], "Война и мир")

    def test_create_without_auth_is_denied(self):
        payload = {"title": "Новая", "author": self.author.pk, "isbn": "9785170000009"}
        response = self.client.post("/api/books/", payload, format="json")
        self.assertIn(response.status_code, (status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN))
        self.assertFalse(Book.objects.filter(isbn="9785170000009").exists())

    def test_update_and_delete_without_auth_are_denied(self):
        response = self.client.patch(f"/api/books/{self.book.pk}/", {"title": "X"}, format="json")
        self.assertIn(response.status_code, (status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN))
        response = self.client.delete(f"/api/books/{self.book.pk}/")
        self.assertIn(response.status_code, (status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN))
        self.assertTrue(Book.objects.filter(pk=self.book.pk).exists())

    def test_create_update_delete_with_token(self):
        self.auth()
        payload = {"title": "Идиот", "author": self.other_author.pk, "isbn": "978-5-17-000003-3"}
        response = self.client.post("/api/books/", payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["isbn"], "9785170000033")
        book_id = response.data["id"]

        response = self.client.patch(f"/api/books/{book_id}/", {"published_year": 1869}, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        response = self.client.delete(f"/api/books/{book_id}/")
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

    def test_invalid_isbn_rejected(self):
        self.auth()
        payload = {"title": "Плохая", "author": self.author.pk, "isbn": "123"}
        response = self.client.post("/api/books/", payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("isbn", response.data)

    def test_future_year_rejected(self):
        self.auth()
        payload = {"title": "Будущая", "author": self.author.pk, "isbn": "9785170000077", "published_year": 3000}
        response = self.client.post("/api/books/", payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("published_year", response.data)

    def test_search_by_title(self):
        response = self.client.get("/api/books/", {"search": "мир"})
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(response.data["results"][0]["title"], "Война и мир")

    def test_filter_by_author(self):
        response = self.client.get("/api/books/", {"author": self.author.pk})
        self.assertEqual(response.data["count"], 2)

    def test_author_books_endpoint(self):
        response = self.client.get(f"/api/authors/{self.author.pk}/books/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 2)

    def test_pagination(self):
        response = self.client.get("/api/books/", {"page_size": 1})
        self.assertEqual(len(response.data["results"]), 1)
        self.assertIsNotNone(response.data["next"])