
from django.db import models
from django.contrib.auth.models import AbstractUser, BaseUserManager
from pathlib import Path
from django.core.exceptions import ValidationError

from .validators import validate_image_file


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
            raise ValueError('Superuser üçün is_staff=True olmalıdır.')

        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser üçün is_superuser=True olmalıdır.')

        return self.create_user(email, password, **extra_fields)


class User(AbstractUser):

    username = None

    first_name = models.CharField(
        'Ad',
        max_length=150
    )

    last_name = models.CharField(
        'Soyad',
        max_length=150
    )

    email = models.EmailField(
        'Elektron poçt',
        unique=True
    )

    mobile_number = models.CharField(
        'Mobil nömrə',
        max_length=20
    )

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['first_name', 'last_name', 'mobile_number']

    objects = UserManager()

    class Meta:
        verbose_name = 'İstifadəçi'
        verbose_name_plural = 'İstifadəçilər'


class Category(models.Model):

    name = models.CharField(
        'Kateqoriya adı',
        max_length=255
    )

    parent = models.ForeignKey(
        'self',
        verbose_name='Əsas kateqoriya',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='subcategories'
    )

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = 'Kateqoriya'
        verbose_name_plural = 'Kateqoriyalar'


class Material(models.Model):

    name = models.CharField(
        'Material adı',
        max_length=255
    )

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = 'Material'
        verbose_name_plural = 'Materiallar'


class Color(models.Model):

    name = models.CharField(
        'Rəng adı',
        max_length=255
    )

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = 'Rəng'
        verbose_name_plural = 'Rənglər'


class Product(models.Model):

    class Status(models.TextChoices):
        GENERAL = 'general', 'Ümumi'
        POPULAR = 'popular', 'Populyar'
        NEW = 'new', 'Yeni'
        DISCOUNTED = 'discounted', 'Endirimdə'
        OUTLET = 'outlet', 'Outlet'

    article = models.CharField(
        'Məhsul artikulu',
        max_length=100,
        unique=True
    )

    name = models.CharField(
        'Məhsul adı',
        max_length=255
    )

    view_count = models.PositiveIntegerField(
        'Baxış sayı',
        default=0
    )

    status = models.CharField(
        'Məhsul statusu',
        max_length=20,
        choices=Status.choices,
        default=Status.GENERAL
    )

    main_image = models.ImageField(
        'Əsas şəkil',
        upload_to='products/',
        validators=[validate_image_file]
    )

    category = models.ForeignKey(
        'Category',
        verbose_name='Alt kateqoriya',
        on_delete=models.PROTECT,
        related_name='products'
    )

    height = models.DecimalField(
        'Hündürlük',
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True
    )

    width = models.DecimalField(
        'En',
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True
    )

    length = models.DecimalField(
        'Uzunluq',
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True
    )

    weight = models.DecimalField(
        'Çəki',
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True
    )

    materials = models.ManyToManyField(
        'Material',
        verbose_name='Materiallar',
        blank=True,
        related_name='products'
    )

    colors = models.ManyToManyField(
        'Color',
        verbose_name='Rənglər',
        blank=True,
        related_name='products'
    )

    tags = models.ManyToManyField(
        'Tag',
        verbose_name='Teqlər',
        blank=True,
        related_name='products'
    )

    def __str__(self):
        return f'{self.article} - {self.name}'

    class Meta:
        verbose_name = 'Məhsul'
        verbose_name_plural = 'Məhsullar'


class Tag(models.Model):

    name = models.CharField(
        'Teq adı',
        max_length=100,
        unique=True
    )

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = 'Teq'
        verbose_name_plural = 'Teqlər'


class ProductImage(models.Model):

    product = models.ForeignKey(
        Product,
        verbose_name='Məhsul',
        on_delete=models.CASCADE,
        related_name='additional_images'
    )

    image = models.ImageField(
        'Əlavə şəkil',
        upload_to='products/additional/',
        validators=[validate_image_file]
    )

    def __str__(self):
        return self.product.name

    class Meta:
        verbose_name = 'Məhsul şəkli'
        verbose_name_plural = 'Məhsul şəkilləri'


class CatalogItem(models.Model):

    file = models.FileField(
        'Kataloq faylı',
        upload_to='catalog/',
        validators=[validate_catalog_file]
    )

    def __str__(self):
        return self.file.name

    class Meta:
        verbose_name = 'Kataloq faylı'
        verbose_name_plural = 'Kataloq faylları'


class Service(models.Model):

    name = models.CharField(
        'Xidmət adı',
        max_length=255
    )

    description = models.TextField(
        'Açıqlama'
    )

    image = models.ImageField(
        'Şəkil',
        upload_to='services/',
        validators=[validate_image_file]
    )

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = 'Xidmət'
        verbose_name_plural = 'Xidmətlər'


class Project(models.Model):

    title = models.CharField(
        'Layihə adı',
        max_length=255
    )

    main_image = models.ImageField(
        'Əsas şəkil',
        upload_to='projects/',
        validators=[validate_image_file]
    )

    categories = models.ManyToManyField(
        'Category',
        verbose_name='Kateqoriyalar',
        related_name='projects'
    )

    link = models.URLField(
        'Layihə linki',
        max_length=500
    )

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = 'Layihə'
        verbose_name_plural = 'Layihələr'


class ProjectImage(models.Model):

    project = models.ForeignKey(
        Project,
        verbose_name='Layihə',
        on_delete=models.CASCADE,
        related_name='additional_images'
    )

    image = models.ImageField(
        'Əlavə şəkil',
        upload_to='projects/additional/',
        validators=[validate_image_file]
    )

    def __str__(self):
        return self.project.title

    class Meta:
        verbose_name = 'Layihə şəkli'
        verbose_name_plural = 'Layihə şəkilləri'


class AboutSection(models.Model):

    title = models.CharField(
        'Başlıq',
        max_length=255
    )

    image = models.ImageField(
        'Şəkil',
        upload_to='about/',
        validators=[validate_image_file]
    )

    description = models.TextField(
        'Açıqlama'
    )

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = 'Haqqımızda bölməsi'
        verbose_name_plural = 'Haqqımızda bölmələri'


class ContactMessage(models.Model):

    first_name = models.CharField(
        'Ad',
        max_length=150
    )

    last_name = models.CharField(
        'Soyad',
        max_length=150
    )

    email = models.EmailField(
        'Elektron poçt'
    )

    phone_number = models.CharField(
        'Telefon nömrəsi',
        max_length=20
    )

    city = models.CharField(
        'Şəhər',
        max_length=150
    )

    message = models.TextField(
        'Mesaj'
    )

    class Meta:
        verbose_name = 'Əlaqə müraciəti'
        verbose_name_plural = 'Əlaqə müraciətləri'


class Wishlist(models.Model):

    user = models.ForeignKey(
        User,
        verbose_name='İstifadəçi',
        on_delete=models.CASCADE,
        related_name='wishlist'
    )

    product = models.ForeignKey(
        Product,
        verbose_name='Məhsul',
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
        verbose_name = 'Seçilmiş məhsul'
        verbose_name_plural = 'Seçilmiş məhsullar'


class SiteSettings(models.Model):

    logo = models.ImageField(
        'Loqo',
        upload_to='settings/',
        validators=[validate_image_file]
    )

    phone_number_1 = models.CharField(
        'Telefon nömrəsi 1',
        max_length=20,
        blank=True
    )

    phone_number_2 = models.CharField(
        'Telefon nömrəsi 2',
        max_length=20,
        blank=True
    )

    phone_number_3 = models.CharField(
        'Telefon nömrəsi 3',
        max_length=20,
        blank=True
    )

    phone_number_4 = models.CharField(
        'Telefon nömrəsi 4',
        max_length=20,
        blank=True
    )

    email = models.EmailField(
        'Elektron poçt',
        blank=True
    )

    contact_image_1 = models.ImageField(
        'Əlaqə səhifəsi şəkli 1',
        upload_to='settings/contact/',
        validators=[validate_image_file]
    )

    contact_image_2 = models.ImageField(
        'Əlaqə səhifəsi şəkli 2',
        upload_to='settings/contact/',
        validators=[validate_image_file]
    )

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    def __str__(self):
        return 'Sayt tənzimləmələri'

    class Meta:
        verbose_name = 'Sayt tənzimləməsi'
        verbose_name_plural = 'Sayt tənzimləmələri'


class SocialMedia(models.Model):

    platform = models.CharField(
        'Sosial şəbəkə',
        max_length=100
    )

    url = models.URLField(
        'Keçid'
    )

    class Meta:
        verbose_name = 'Sosial media hesabı'
        verbose_name_plural = 'Sosial media hesabları'


class Review(models.Model):

    user = models.ForeignKey(
        User,
        verbose_name='İstifadəçi',
        on_delete=models.CASCADE,
        related_name='reviews'
    )

    product = models.ForeignKey(
        Product,
        verbose_name='Məhsul',
        on_delete=models.CASCADE,
        related_name='reviews'
    )

    comment = models.TextField(
        'Rəy'
    )

    is_approved = models.BooleanField(
        'Təsdiqlənib',
        default=False
    )

    def __str__(self):
        return f'{self.user.email} - {self.product.name}'

    class Meta:
        verbose_name = 'Məhsul rəyi'
        verbose_name_plural = 'Məhsul rəyləri'
