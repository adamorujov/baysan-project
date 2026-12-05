from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.db.models import F
from django.conf import settings

import requests

from .models import Category, Product, Wishlist, Review


def validate_product_category(category):
    """
    Məhsul yalnız alt kateqoriyaya aid ola bilər.
    """

    if category.parent_id is None:
        raise ValidationError(
            "Məhsul əsas kateqoriyaya deyil, alt kateqoriyaya aid olmalıdır."
        )


def validate_project_categories(categories):
    """
    Layihələr yalnız əsas kateqoriyalarla əlaqələndirilə bilər.
    """

    for category in categories:
        if category.parent_id is not None:
            raise ValidationError(
                f"'{category.name}' alt kateqoriyadır. "
                "Layihələr yalnız əsas kateqoriyalarla əlaqələndirilə bilər."
            )

def increment_product_view_count(product_id):
    Product.objects.filter(
        id=product_id
    ).update(
        view_count=F('view_count') + 1
    )


def add_to_wishlist(user, product):
    """
    Məhsulu istifadəçinin wishlist-inə əlavə edir.
    """

    try:
        with transaction.atomic():
            wishlist_item, created = Wishlist.objects.get_or_create(
                user=user,
                product=product
            )

            return wishlist_item, created

    except IntegrityError:
        # Paralel sorğularda unique constraint qorunması
        wishlist_item = Wishlist.objects.get(
            user=user,
            product=product
        )

        return wishlist_item, False


def remove_from_wishlist(user, product_id):
    """
    Yalnız həmin istifadəçinin wishlist-indən məhsulu silir.
    """

    deleted_count, _ = Wishlist.objects.filter(
        user=user,
        product_id=product_id
    ).delete()

    if deleted_count == 0:
        raise ValidationError("Məhsul wishlist-də tapılmadı.")


def create_review(user, product, comment):
    """
    Yeni rəy yaradır.
    Rəy ilkin olaraq təsdiqlənməmiş olur.
    """

    return Review.objects.create(
        user=user,
        product=product,
        comment=comment,
        is_approved=False
    )


def update_review(user, review_id, comment):
    """
    İstifadəçinin yalnız öz rəyini redaktə etməsinə icazə verir.
    Redaktədən sonra rəy yenidən təsdiq gözləyir.
    """

    try:
        review = Review.objects.get(
            id=review_id,
            user=user
        )
    except Review.DoesNotExist:
        raise ValidationError("Rəy tapılmadı.")

    review.comment = comment
    review.is_approved = False

    review.save(update_fields=['comment', 'is_approved'])

    return review

def get_approved_reviews(product_id):
    return Review.objects.filter(
        product_id=product_id,
        is_approved=True
    )


def verify_recaptcha(token):
    if not token:
        raise ValidationError('reCAPTCHA token tələb olunur.')

    secret_key = settings.RECAPTCHA_SECRET_KEY

    if not secret_key:
        raise RuntimeError(
            'reCAPTCHA secret key konfiqurasiya edilməyib.'
        )

    try:
        response = requests.post(
            'https://www.google.com/recaptcha/api/siteverify',
            data={
                'secret': secret_key,
                'response': token,
            },
            timeout=10
        )

        response.raise_for_status()
        result = response.json()

    except requests.RequestException:
        raise ValidationError(
            'reCAPTCHA xidməti ilə əlaqə yaratmaq mümkün olmadı.'
        )

    if not result.get('success'):
        raise ValidationError(
            'reCAPTCHA yoxlaması uğursuz oldu.'
        )

    return True