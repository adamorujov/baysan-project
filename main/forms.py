 
from django import forms

from .models import Category, Product, Project


class CategoryAdminForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = "__all__"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Kateqoriyanın valideyni yalnız əsas kateqoriya ola bilər.
        self.fields["parent"].queryset = Category.objects.filter(
            parent__isnull=True
        ).exclude(pk=self.instance.pk)

    def clean_parent(self):
        parent = self.cleaned_data.get("parent")

        if parent and parent.parent_id is not None:
            raise forms.ValidationError(
                "Alt kateqoriyanın daxilində başqa kateqoriya yaratmaq olmaz."
            )

        return parent


class ProductAdminForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = "__all__"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Məhsul yalnız alt kateqoriyaya aid ola bilər.
        self.fields["category"].queryset = Category.objects.filter(
            parent__isnull=False
        )

    def clean_category(self):
        category = self.cleaned_data.get("category")

        if category and category.parent_id is None:
            raise forms.ValidationError(
                "Məhsul yalnız alt kateqoriyaya aid ola bilər."
            )

        return category


class ProjectAdminForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = "__all__"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Layihələrə yalnız əsas kateqoriyalar təyin edilə bilər.
        self.fields["categories"].queryset = Category.objects.filter(
            parent__isnull=True
        )

    def clean_categories(self):
        categories = self.cleaned_data.get("categories")

        for category in categories:
            if category.parent_id is not None:
                raise forms.ValidationError(
                    "Layihəyə yalnız əsas kateqoriyalar əlavə edilə bilər."
                )

        return categories
