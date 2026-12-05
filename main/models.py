from django.db import models

from django.contrib.auth.models import AbstractUser, BaseUserManager

from pathlib import Path
from django.core.exceptions import ValidationError

from .validators import validate_image_file, validate_catalog_file


def validate_catalog_file(value):
    allowed_extensions = {
        '.jpg',
        '.jpeg',
        '.png',
        '.webp',
        '.mp4',
        '.webm',
    }

    extension = Path(value.name).suffix.lower()

    if extension not in allowed_extensions:
        raise ValidationError(
            'Yalnız JPG, JPEG, PNG, WEBP, MP4 və WEBM faylları qəbul edilir.'
        )

class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('Email tələb olunur.')

        email = self.normalize_email(email)

        user = self.model(
            email=email,
            **extra_fields
        )

        user.set_password(password)
        user.save(using=self._db)

        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser is_staff=True olmalıdır.')

        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser is_superuser=True olmalıdır.')

        return self.create_user(email, password, **extra_fields)


class User(AbstractUser):

    username = None

    email = models.EmailField(unique=True)
    mobile_number = models.CharField(max_length=20)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['first_name', 'last_name', 'mobile_number']

    objects = UserManager()

class Category(models.Model):

    name = models.CharField(max_length=255)

    parent = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='subcategories'
    )

    def __str__(self):
        return self.name

class Material(models.Model):

    name = models.CharField(max_length=255)

    def __str__(self):
        return self.name


class Color(models.Model):

    name = models.CharField(max_length=255)

    def __str__(self):
        return self.name


class Product(models.Model):

    class Status(models.TextChoices):
        GENERAL = 'general', 'Ümumi'
        POPULAR = 'popular', 'Populyar'
        NEW = 'new', 'Yeni'
        DISCOUNTED = 'discounted', 'Endirimdə'
        OUTLET = 'outlet', 'Outlet'

    article = models.CharField(
        max_length=100,
        unique=True
    )

    name = models.CharField(max_length=255)

    view_count = models.PositiveIntegerField(default=0)

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.GENERAL
    )

    main_image = models.ImageField(
        upload_to="products/",
        validators=[validate_image_file]
    )

    category = models.ForeignKey(
        'Category',
        on_delete=models.PROTECT,
        related_name='products'
    )

    height = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True
    )

    width = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True
    )

    length = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True
    )

    weight = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True
    )

    materials = models.ManyToManyField(
        'Material',
        blank=True,
        related_name='products'
    )

    colors = models.ManyToManyField(
        'Color',
        blank=True,
        related_name='products'
    )

    tags = models.ManyToManyField(
        'Tag',
        blank=True,
        related_name='products'
    )

    def __str__(self):
        return f'{self.article} - {self.name}'

class Tag(models.Model):
    name = models.CharField(
        max_length=100,
        unique=True
    )

    def __str__(self):
        return self.name

class ProductImage(models.Model):

    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='additional_images'
    )

    image = models.ImageField(
        upload_to="products/additional/",
        validators=[validate_image_file]
    )

    def __str__(self):
        return self.product.name

class CatalogItem(models.Model):

    file = models.FileField(
        upload_to="catalog/",
        validators=[validate_catalog_file]
    )

    def __str__(self):
        return self.file.name

class Service(models.Model):

    name = models.CharField(max_length=255)

    description = models.TextField()

    image = models.ImageField(
        upload_to="services/",
        validators=[validate_image_file]
    )

    def __str__(self):
        return self.name

class Project(models.Model):
    title = models.CharField(max_length=255)

    main_image = models.ImageField(
        upload_to="projects/",
        validators=[validate_image_file]
    )

    categories = models.ManyToManyField(
        'Category',
        related_name='projects'
    )

    link = models.URLField(max_length=500)

    def __str__(self):
        return self.title

class ProjectImage(models.Model):

    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name='additional_images'
    )

    image = models.ImageField(
        upload_to="projects/additional/",
        validators=[validate_image_file]
    )

    def __str__(self):
        return self.project.title

class AboutSection(models.Model):

    title = models.CharField(max_length=255)

    image = models.ImageField(
        upload_to="about/",
        validators=[validate_image_file]
    )

    description = models.TextField()

    def __str__(self):
        return self.title

class ContactMessage(models.Model):

    first_name = models.CharField(max_length=150)

    last_name = models.CharField(max_length=150)

    email = models.EmailField()

    phone_number = models.CharField(max_length=20)

    city = models.CharField(max_length=150)

    message = models.TextField()

class Wishlist(models.Model):

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='wishlist'
    )

    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='wishlists'
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'product'],
                name='unique_user_product_wishlist'
            )
        ]


class SiteSettings(models.Model):
    logo = models.ImageField(
        upload_to="settings/",
        validators=[validate_image_file]
    )

    phone_number_1 = models.CharField(
        max_length=20,
        blank=True
    )

    phone_number_2 = models.CharField(
        max_length=20,
        blank=True
    )

    phone_number_3 = models.CharField(
        max_length=20,
        blank=True
    )

    phone_number_4 = models.CharField(
        max_length=20,
        blank=True
    )

    email = models.EmailField(
        blank=True
    )

    contact_image_1 = models.ImageField(
        upload_to="settings/contact/",
        validators=[validate_image_file]
    )

    contact_image_2 = models.ImageField(
        upload_to="settings/contact/",
        validators=[validate_image_file]
    )

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    def __str__(self):
        return "Site Settings"

class SocialMedia(models.Model):

    platform = models.CharField(max_length=100)

    url = models.URLField()

class Review(models.Model):

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='reviews'
    )

    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='reviews'
    )

    comment = models.TextField()

    is_approved = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.user.email} - {self.product.name}"
