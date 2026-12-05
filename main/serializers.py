from rest_framework import serializers
from django.contrib.auth.password_validation import validate_password

from django.core.exceptions import ValidationError as DjangoValidationError
from .services import verify_recaptcha

from .models import (
    Category,
    Product,
    ProductImage,
    Material,
    Color,
    Tag,
    Review,
    Wishlist,
    User,
    ContactMessage,
    Service,
    Project,
    ProjectImage,
    AboutSection,
    CatalogItem,
    SiteSettings,
    SocialMedia
)


class CategoryBriefSerializer(serializers.ModelSerializer):

    class Meta:
        model = Category
        fields = ['id', 'name']


class ProductCategorySerializer(serializers.ModelSerializer):

    parent = CategoryBriefSerializer(read_only=True)

    class Meta:
        model = Category
        fields = ['id', 'name', 'parent']


class MaterialSerializer(serializers.ModelSerializer):

    class Meta:
        model = Material
        fields = ['id', 'name']


class ColorSerializer(serializers.ModelSerializer):

    class Meta:
        model = Color
        fields = ['id', 'name']


class TagSerializer(serializers.ModelSerializer):

    class Meta:
        model = Tag
        fields = ['id', 'name']


class ProductImageSerializer(serializers.ModelSerializer):

    class Meta:
        model = ProductImage
        fields = ['id', 'image']


class ProductListSerializer(serializers.ModelSerializer):

    class Meta:
        model = Product
        fields = [
            'id',
            'name',
            'main_image',
            'view_count',
            'status',
        ]


class ProductDetailSerializer(serializers.ModelSerializer):

    category = ProductCategorySerializer(read_only=True)

    materials = MaterialSerializer(many=True, read_only=True)

    colors = ColorSerializer(many=True, read_only=True)

    tags = TagSerializer(many=True, read_only=True)

    additional_images = ProductImageSerializer(
        many=True,
        read_only=True
    )

    class Meta:
        model = Product
        fields = [
            'id',
            'article',
            'name',
            'main_image',
            'additional_images',
            'view_count',
            'status',
            'category',
            'height',
            'width',
            'length',
            'weight',
            'materials',
            'colors',
            'tags',
        ]




class CategoryTreeSerializer(serializers.ModelSerializer):
    subcategories = serializers.SerializerMethodField()

    class Meta:
        model = Category
        fields = [
            "id",
            "name",
            "subcategories",
        ]

    def get_subcategories(self, obj):
        return [
            {
                "id": category.id,
                "name": category.name,
            }
            for category in obj.subcategories.all()
        ]



class PublicReviewSerializer(serializers.ModelSerializer):
    class Meta:
        model = Review
        fields = ['id', 'comment']

class ProductDetailSerializer(serializers.ModelSerializer):
    category = ProductCategorySerializer(read_only=True)
    materials = MaterialSerializer(many=True, read_only=True)
    colors = ColorSerializer(many=True, read_only=True)
    tags = TagSerializer(many=True, read_only=True)
    additional_images = ProductImageSerializer(many=True, read_only=True)

    reviews = serializers.SerializerMethodField()
    similar_products = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = [
            'id',
            'article',
            'name',
            'main_image',
            'additional_images',
            'view_count',
            'status',
            'category',
            'height',
            'width',
            'length',
            'weight',
            'materials',
            'colors',
            'tags',
            'reviews',
            'similar_products',
        ]

    def get_reviews(self, obj):
        reviews = getattr(obj, 'approved_reviews', [])
        return PublicReviewSerializer(reviews, many=True).data

    def get_similar_products(self, obj):
        products = Product.objects.filter(
            category_id=obj.category_id
        ).exclude(
            id=obj.id
        ).order_by('id')[:4]

        return ProductListSerializer(
            products,
            many=True,
            context=self.context
        ).data


class WishlistProductSerializer(serializers.ModelSerializer):
    category = ProductCategorySerializer(read_only=True)
    materials = MaterialSerializer(many=True, read_only=True)

    class Meta:
        model = Product
        fields = [
            'id',
            'article',
            'name',
            'main_image',
            'view_count',
            'category',
            'height',
            'width',
            'length',
            'weight',
            'materials',
        ]


class WishlistItemSerializer(serializers.ModelSerializer):
    product = WishlistProductSerializer(read_only=True)

    class Meta:
        model = Wishlist
        fields = ['id', 'product']

class ReviewSerializer(serializers.ModelSerializer):
    class Meta:
        model = Review
        fields = [
            'id',
            'product',
            'comment',
            'is_approved',
        ]
        read_only_fields = ['id', 'is_approved']

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            'id',
            'first_name',
            'last_name',
            'mobile_number',
            'email',
        ]

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(
        write_only=True,
        validators=[validate_password]
    )

    password_confirm = serializers.CharField(
        write_only=True
    )

    class Meta:
        model = User
        fields = [
            'id',
            'first_name',
            'last_name',
            'mobile_number',
            'email',
            'password',
            'password_confirm',
        ]

    def validate(self, attrs):
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError({
                'password_confirm': 'Şifrələr eyni deyil.'
            })

        return attrs

    def create(self, validated_data):
        validated_data.pop('password_confirm')

        password = validated_data.pop('password')

        user = User.objects.create_user(
            password=password,
            **validated_data
        )

        return user

class ContactMessageSerializer(serializers.ModelSerializer):
    recaptcha_token = serializers.CharField(
        write_only=True,
        required=True
    )

    class Meta:
        model = ContactMessage
        fields = [
            'id',
            'first_name',
            'last_name',
            'email',
            'phone_number',
            'city',
            'message',
            'recaptcha_token',
        ]
        read_only_fields = ['id']

    def validate(self, attrs):
        token = attrs.pop('recaptcha_token')

        try:
            verify_recaptcha(token)
        except DjangoValidationError as exc:
            raise serializers.ValidationError({
                'recaptcha_token': exc.messages
            })

        return attrs

class ServiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Service
        fields = [
            'id',
            'name',
            'description',
            'image',
        ]

class ProjectCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name"]

class ProjectImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProjectImage
        fields = [
            'id',
            'image',
        ]

class ProjectListSerializer(serializers.ModelSerializer):
    categories = CategoryBriefSerializer(many=True, read_only=True)

    class Meta:
        model = Project
        fields = [
            'id',
            'title',
            'main_image',
            'categories',
            'link',
        ]

class ProjectDetailSerializer(serializers.ModelSerializer):

    additional_images = ProjectImageSerializer(
        many=True,
        read_only=True
    )

    class Meta:
        model = Project
        fields = [
            'id',
            'title',
            'main_image',
            'additional_images',
            'categories',
            'link',
        ]

class AboutSectionSerializer(serializers.ModelSerializer):
    class Meta:
        model = AboutSection
        fields = [
            'id',
            'title',
            'image',
            'description',
        ]

class CatalogItemSerializer(serializers.ModelSerializer):
    file_type = serializers.SerializerMethodField()

    class Meta:
        model = CatalogItem
        fields = [
            "id",
            "file",
            "file_type",
        ]

    def get_file_type(self, obj):
        extension = obj.file.name.rsplit(".", 1)[-1].lower()

        image_extensions = {
            "jpg",
            "jpeg",
            "png",
            "webp",
            "gif",
            "bmp",
        }

        if extension in image_extensions:
            return "image"

        return "video"


class SiteSettingsSerializer(serializers.ModelSerializer):
    class Meta:
        model = SiteSettings
        fields = [
            'logo',
            'phone_number_1',
            'phone_number_2',
            'phone_number_3',
            'phone_number_4',
            'email',
            'contact_image_1',
            'contact_image_2',
        ]

class SocialMediaSerializer(serializers.ModelSerializer):
    class Meta:
        model = SocialMedia
        fields = [
            'id',
            'platform',
            'url',
        ]


class ProductStatusSerializer(serializers.Serializer):
    value = serializers.CharField()
    label = serializers.CharField()


class SearchResultSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    title = serializers.CharField()
    type = serializers.CharField()
    image = serializers.CharField(allow_null=True)
    url = serializers.CharField()

