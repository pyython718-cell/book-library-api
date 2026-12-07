import django_filters

from .models import Book


class BookFilter(django_filters.FilterSet):
    author = django_filters.NumberFilter(field_name="author_id", label="ID автора")
    author_last_name = django_filters.CharFilter(
        field_name="author__last_name", lookup_expr="icontains", label="Фамилия автора"
    )
    year_from = django_filters.NumberFilter(field_name="published_year", lookup_expr="gte", label="Год от")
    year_to = django_filters.NumberFilter(field_name="published_year", lookup_expr="lte", label="Год до")

    class Meta:
        model = Book
        fields = []