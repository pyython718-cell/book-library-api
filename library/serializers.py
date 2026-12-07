from django.utils import timezone
from rest_framework import serializers

from .models import Author, Book


class AuthorSerializer(serializers.ModelSerializer):
    books_count = serializers.SerializerMethodField()

    class Meta:
        model = Author
        fields = ["id", "first_name", "last_name", "birth_date", "bio", "books_count"]
        read_only_fields = ["id"]

    def get_books_count(self, obj):
        return obj.books.count()

    def validate_birth_date(self, value):
        if value and value > timezone.localdate():
            raise serializers.ValidationError("Дата рождения не может быть в будущем.")
        return value


class BookSerializer(serializers.ModelSerializer):
    author_name = serializers.CharField(source="author.full_name", read_only=True)

    class Meta:
        model = Book
        fields = [
            "id",
            "title",
            "author",
            "author_name",
            "isbn",
            "published_year",
            "description",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def validate_title(self, value):
        value = value.strip()
        if len(value) < 2:
            raise serializers.ValidationError("Название должно содержать минимум 2 символа.")
        return value

    def validate_isbn(self, value):
        normalized = value.replace("-", "").replace(" ", "").upper()

        if len(normalized) == 10:
            valid = normalized[:9].isdigit() and (normalized[9].isdigit() or normalized[9] == "X")
        elif len(normalized) == 13:
            valid = normalized.isdigit()
        else:
            valid = False

        if not valid:
            raise serializers.ValidationError(
                "ISBN должен состоять из 10 или 13 символов (цифры, для ISBN-10 допускается X в конце)."
            )

        duplicates = Book.objects.filter(isbn=normalized)
        if self.instance is not None:
            duplicates = duplicates.exclude(pk=self.instance.pk)
        if duplicates.exists():
            raise serializers.ValidationError("Книга с таким ISBN уже существует.")

        return normalized

    def validate_published_year(self, value):
        if value is None:
            return value
        current_year = timezone.now().year
        if not 1450 <= value <= current_year:
            raise serializers.ValidationError(f"Год издания должен быть между 1450 и {current_year}.")
        return value