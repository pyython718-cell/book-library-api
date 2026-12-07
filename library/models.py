from django.db import models


class Author(models.Model):
    first_name = models.CharField("Имя", max_length=100)
    last_name = models.CharField("Фамилия", max_length=100)
    birth_date = models.DateField("Дата рождения", null=True, blank=True)
    bio = models.TextField("Биография", blank=True)

    class Meta:
        ordering = ["last_name", "first_name"]
        verbose_name = "автор"
        verbose_name_plural = "авторы"
        constraints = [
            models.UniqueConstraint(fields=["first_name", "last_name"], name="unique_author_name"),
        ]

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"

    def __str__(self):
        return self.full_name


class Book(models.Model):
    title = models.CharField("Название", max_length=255)
    author = models.ForeignKey(
        Author,
        verbose_name="Автор",
        on_delete=models.PROTECT,
        related_name="books",
    )
    isbn = models.CharField("ISBN", max_length=17, unique=True)
    published_year = models.PositiveSmallIntegerField("Год издания", null=True, blank=True)
    description = models.TextField("Описание", blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["title"]
        verbose_name = "книга"
        verbose_name_plural = "книги"

    def __str__(self):
        return self.title