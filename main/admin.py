
from django.contrib import admin

from django.contrib.auth.admin import UserAdmin
from django.utils.translation import gettext_lazy as _

from .models import (
    User,
    ContactMessage,
    Service,
    Project,
    ProjectImage,
    AboutSection,
    CatalogItem,
    SiteSettings,
    SocialMedia,
    Category,
    Product,
    ProductImage,
    Material,
    Color,
    Tag,
    Wishlist,
    Review,
)

from .forms import (
    CategoryAdminForm,
    ProductAdminForm,
    ProjectAdminForm,
)


# -------------------------
# Category
# -------------------------

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    form = CategoryAdminForm

    list_display = ("id", "name", "parent")
    search_fields = ("name",)
    list_filter = ("parent",)


# -------------------------
# Product
# -------------------------

class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    form = ProductAdminForm

    list_display = (
        "id",
        "article",
        "name",
        "category",
        "status",
        "view_count",
    )

    search_fields = ("article", "name")
    list_filter = ("status", "category")

    filter_horizontal = (
        "materials",
        "colors",
        "tags",
    )

    inlines = [ProductImageInline]

    list_per_page = 25

    readonly_fields = ("view_count",)

    fieldsets = (
        ("Əsas məlumatlar", {
            "fields": (
                "article",
                "name",
                "category",
                "status",
                "main_image",
            ),
        }),
        ("Ölçülər və çəki", {
            "fields": (
                "height",
                "width",
                "length",
                "weight",
            ),
        }),
        ("Xüsusiyyətlər", {
            "fields": (
                "materials",
                "colors",
                "tags",
            ),
        }),
        ("Statistika", {
            "fields": ("view_count",),
        }),
    )


# -------------------------
# Material
# -------------------------

@admin.register(Material)
class MaterialAdmin(admin.ModelAdmin):
    list_display = ("id", "name")
    search_fields = ("name",)


# -------------------------
# Color
# -------------------------

@admin.register(Color)
class ColorAdmin(admin.ModelAdmin):
    list_display = ("id", "name")
    search_fields = ("name",)


# -------------------------
# Tag
# -------------------------

@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ("id", "name")
    search_fields = ("name",)


# -------------------------
# Contact Message
# -------------------------

@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "first_name",
        "last_name",
        "email",
        "phone_number",
        "city",
    )

    search_fields = (
        "first_name",
        "last_name",
        "email",
        "phone_number",
        "city",
    )

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return True


# -------------------------
# Service
# -------------------------

@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ("id", "name")
    search_fields = ("name",)


# -------------------------
# Project
# -------------------------

class ProjectImageInline(admin.TabularInline):
    model = ProjectImage
    extra = 1


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    form = ProjectAdminForm

    list_display = ("id", "title")
    search_fields = ("title",)

    filter_horizontal = ("categories",)

    inlines = [ProjectImageInline]


# -------------------------
# About
# -------------------------

@admin.register(AboutSection)
class AboutSectionAdmin(admin.ModelAdmin):
    list_display = ("id", "title")
    search_fields = ("title",)


# -------------------------
# Catalog
# -------------------------

@admin.register(CatalogItem)
class CatalogItemAdmin(admin.ModelAdmin):
    list_display = ("id", "file")


# -------------------------
# Site Settings
# -------------------------

@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    list_display = ("id", "email")

    def has_add_permission(self, request):
        return not SiteSettings.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False


# -------------------------
# Social Media
# -------------------------

@admin.register(SocialMedia)
class SocialMediaAdmin(admin.ModelAdmin):
    list_display = ("id", "platform", "url")
    search_fields = ("platform",)


# -------------------------
# Wishlist
# -------------------------

@admin.register(Wishlist)
class WishlistAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "product")
    search_fields = (
        "user__email",
        "product__article",
        "product__name",
    )


# -------------------------
# Review
# -------------------------


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "user",
        "product",
        "is_approved",
    )

    list_filter = (
        "is_approved",
        "product",
    )

    search_fields = (
        "user__email",
        "product__article",
        "product__name",
        "comment",
    )

    list_editable = ("is_approved",)

    actions = ("approve_reviews", "reject_reviews")

    @admin.action(description="Seçilmiş rəyləri təsdiqlə")
    def approve_reviews(self, request, queryset):
        queryset.update(is_approved=True)

    @admin.action(description="Seçilmiş rəyləri təsdiqdən çıxar")
    def reject_reviews(self, request, queryset):
        queryset.update(is_approved=False)

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    ordering = ("email",)

    list_display = (
        "id",
        "email",
        "first_name",
        "last_name",
        "mobile_number",
        "is_staff",
        "is_active",
    )

    search_fields = (
        "email",
        "first_name",
        "last_name",
        "mobile_number",
    )

    list_display_links = ("id", "email")

    list_filter = (
        "is_staff",
        "is_active",
        "is_superuser",
    )

    fieldsets = (
        (None, {
            "fields": ("email", "password"),
        }),
        (_("Personal info"), {
            "fields": (
                "first_name",
                "last_name",
                "mobile_number",
            ),
        }),
        (_("Permissions"), {
            "fields": (
                "is_active",
                "is_staff",
                "is_superuser",
                "groups",
                "user_permissions",
            ),
        }),
        (_("Important dates"), {
            "fields": (
                "last_login",
                "date_joined",
            ),
        }),
    )

    add_fieldsets = (
        (None, {
            "classes": ("wide",),
            "fields": (
                "email",
                "first_name",
                "last_name",
                "mobile_number",
                "password1",
                "password2",
                "is_staff",
                "is_active",
            ),
        }),
    )

    filter_horizontal = (
        "groups",
        "user_permissions",
    )


admin.site.site_header = 'BAYSAN MMC – İdarəetmə paneli'
admin.site.site_title = 'BAYSAN MMC Admin'
admin.site.index_title = 'Saytın idarə edilməsi'