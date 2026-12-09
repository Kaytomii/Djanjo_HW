from django.db import models
from django.contrib.auth.models import User
import uuid

# Create your models here.

CYRILLIC_COLLATION = "utf8mb4_unicode_ci"

class Tag(models.Model):
    name = models.CharField(max_length=50, )

    def __str__(self):
        return self.name

class Card(models.Model):
    title = models.CharField(max_length=200, )
    description = models.CharField(max_length=200, )
    image = models.ImageField(upload_to='cards/')
    created_at = models.DateTimeField()
    tags = models.ManyToManyField(Tag, related_name='cards', blank=True)


class QuestionnaireResponse(models.Model):
    # Спільні варіанти тем для вибору у формі та збереження у базі даних.
    TOPIC_CHOICES = [
        ("orders", "Замовлення"),
        ("delivery", "Доставка"),
        ("other", "Інше"),
    ]

    full_name = models.CharField(max_length=100, )
    email = models.EmailField()
    age = models.PositiveSmallIntegerField()
    topic = models.CharField(
        max_length=20,
        choices=TOPIC_CHOICES,
    )
    visit_date = models.DateField()
    rating = models.PositiveSmallIntegerField()
    comment = models.TextField(blank=True, )
    accepted_terms = models.BooleanField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.full_name} — {self.get_topic_display()}"


class Contact(models.Model):
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    email = models.EmailField()
    phone = models.CharField(max_length=30)
    notes = models.TextField(blank=True)

    def __str__(self):
        return f"{self.first_name} {self.last_name}"


class Book(models.Model):
    title = models.CharField(max_length=200)
    author = models.CharField(max_length=200)
    publication_year = models.PositiveIntegerField()
    genre = models.CharField(max_length=100)
    publisher = models.CharField(max_length=150)
    is_available = models.BooleanField(default=True)

    def __str__(self):
        return self.title


class Reader(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="reader_profile",
        null=True,
        blank=True,
    )
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    phone = models.CharField(max_length=30)
    email = models.EmailField()
    registration_date = models.DateField(auto_now_add=True)
    books = models.ManyToManyField(
        Book,
        through="BorrowRecord",
        related_name="readers",
        blank=True,
    )

    def __str__(self):
        return f"{self.first_name} {self.last_name}"


class BorrowRecord(models.Model):
    reader = models.ForeignKey(
        Reader,
        on_delete=models.CASCADE,
        related_name="borrow_records",
    )
    book = models.ForeignKey(
        Book,
        on_delete=models.CASCADE,
        related_name="borrow_records",
    )
    borrowed_at = models.DateField(auto_now_add=True)
    returned_at = models.DateField(null=True, blank=True)

    def __str__(self):
        return f"{self.reader} - {self.book}"


class Buyer(models.Model):
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    phone = models.CharField(max_length=30)
    email = models.EmailField()

    def __str__(self):
        return f"{self.first_name} {self.last_name}"


class Seller(models.Model):
    POSITION_CHOICES = [
        ("salesperson", "Salesperson"),
        ("senior_salesperson", "Senior salesperson"),
        ("sales_manager", "Sales department manager"),
    ]

    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    phone = models.CharField(max_length=30)
    email = models.EmailField()
    hired_at = models.DateField()
    position = models.CharField(max_length=30, choices=POSITION_CHOICES)

    def __str__(self):
        return f"{self.first_name} {self.last_name}"


class Product(models.Model):
    name = models.CharField(max_length=150)
    description = models.TextField()

    def __str__(self):
        return self.name


class Sale(models.Model):
    buyer = models.ForeignKey(
        Buyer,
        on_delete=models.PROTECT,
        related_name="sales",
    )
    seller = models.ForeignKey(
        Seller,
        on_delete=models.PROTECT,
        related_name="sales",
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        related_name="sales",
    )
    sold_at = models.DateField()
    amount = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"{self.product} - {self.sold_at}"


class Category(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


class PoemAuthor(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=120, unique=True)

    def __str__(self):
        return self.name


class PoemTheme(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=120, unique=True)

    def __str__(self):
        return self.name


class Poem(models.Model):
    title = models.CharField(max_length=150)
    text = models.TextField()
    author = models.ForeignKey(
        PoemAuthor,
        on_delete=models.CASCADE,
        related_name="poems",
    )
    theme = models.ForeignKey(
        PoemTheme,
        on_delete=models.CASCADE,
        related_name="poems",
    )

    def __str__(self):
        return self.title