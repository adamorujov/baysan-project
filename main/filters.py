import django_filters

from .models import Product


class ProductFilter(django_filters.FilterSet):

    category = django_filters.NumberFilter(
        field_name='category__parent_id'
    )

    subcategory = django_filters.NumberFilter(
        field_name='category_id'
    )

    color = django_filters.NumberFilter(
        field_name='colors__id'
    )

    status = django_filters.CharFilter(
        field_name='status'
    )

    class Meta:
        model = Product
        fields = [
            'category',
            'subcategory',
            'color',
            'status',
        ]