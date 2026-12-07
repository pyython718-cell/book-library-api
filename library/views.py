from drf_spectacular.utils import extend_schema
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticatedOrReadOnly

from .filters import BookFilter
from .models import Author, Book
from .serializers import AuthorSerializer, BookSerializer


class AuthorViewSet(viewsets.ModelViewSet):
    queryset = Author.objects.all()
    serializer_class = AuthorSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    search_fields = ["first_name", "last_name"]
    ordering_fields = ["last_name", "first_name"]

    @extend_schema(responses=BookSerializer(many=True), summary="Список книг автора")
    @action(detail=True, methods=["get"], url_path="books")
    def books(self, request, pk=None):
        author = self.get_object()
        queryset = author.books.select_related("author")
        page = self.paginate_queryset(queryset)
        serializer = BookSerializer(page, many=True, context=self.get_serializer_context())
        return self.get_paginated_response(serializer.data)


class BookViewSet(viewsets.ModelViewSet):
    queryset = Book.objects.select_related("author")
    serializer_class = BookSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    filterset_class = BookFilter
    search_fields = ["title"]
    ordering_fields = ["title", "published_year", "created_at"]