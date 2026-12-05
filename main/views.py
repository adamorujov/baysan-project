from django.shortcuts import render

from rest_framework.generics import ListAPIView, ListCreateAPIView, RetrieveUpdateAPIView, RetrieveAPIView, CreateAPIView
from .serializers import (
    CategoryTreeSerializer, WishlistItemSerializer, ReviewSerializer, 
    RegisterSerializer, UserSerializer
    )

from django.db.models import Prefetch
from .models import Product, Review, Wishlist, Product, Category, Color, ContactMessage, Service, Project, ProjectImage, AboutSection, CatalogItem, SiteSettings, SocialMedia

from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework import status

from .serializers import (
    ProductListSerializer,
    ProductDetailSerializer,
    CategoryTreeSerializer,
    ColorSerializer,
    ContactMessageSerializer,
    ServiceSerializer,
    ProjectListSerializer,
    ProjectDetailSerializer,
    AboutSectionSerializer,
    CatalogItemSerializer,
    SiteSettingsSerializer,
    SocialMediaSerializer
)
from .filters import ProductFilter
from .pagination import ProductPagination, CatalogPagination
from .services import increment_product_view_count
from django.db.models import Q

from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

from rest_framework_simplejwt.tokens import RefreshToken



class CategoryListView(ListAPIView):
    serializer_class = CategoryTreeSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        return (
            Category.objects
            .filter(parent__isnull=True)
            .prefetch_related("subcategories")
            .order_by("id")
        )




class ProductListView(ListAPIView):

    serializer_class = ProductListSerializer
    pagination_class = ProductPagination
    filterset_class = ProductFilter
    search_fields = ['name', 'article']

    def get_queryset(self):
        return Product.objects.select_related(
            'category',
            'category__parent'
        ).prefetch_related(
            'colors'
        ).distinct()

class ColorListView(ListAPIView):
    serializer_class = ColorSerializer
    permission_classes = [AllowAny]

    queryset = Color.objects.all().order_by("name")

class ProductStatusListView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        statuses = [
            {
                "value": value,
                "label": label,
            }
            for value, label in Product.Status.choices
        ]

        return Response(statuses)


class ProductDetailView(RetrieveAPIView):
    serializer_class = ProductDetailSerializer

    def get_queryset(self):
        return Product.objects.select_related(
            'category',
            'category__parent'
        ).prefetch_related(
            'additional_images',
            'materials',
            'colors',
            'tags',
            Prefetch(
                'reviews',
                queryset=Review.objects.filter(is_approved=True),
                to_attr='approved_reviews'
            )
        )

    def retrieve(self, request, *args, **kwargs):
        product = self.get_object()

        increment_product_view_count(product.id)
        product.refresh_from_db(fields=['view_count'])

        serializer = self.get_serializer(product)
        return Response(serializer.data)


class WishlistView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        wishlist_items = Wishlist.objects.filter(
            user=request.user
        ).select_related(
            'product',
            'product__category',
            'product__category__parent'
        ).prefetch_related(
            'product__materials'
        )

        serializer = WishlistItemSerializer(
            wishlist_items,
            many=True,
            context={'request': request}
        )

        return Response(serializer.data)

    def post(self, request):
        product_id = request.data.get('product_id')

        if not product_id:
            return Response(
                {'detail': 'product_id tələb olunur.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            product = Product.objects.get(id=product_id)
        except Product.DoesNotExist:
            return Response(
                {'detail': 'Məhsul tapılmadı.'},
                status=status.HTTP_404_NOT_FOUND
            )

        wishlist_item, created = Wishlist.objects.get_or_create(
            user=request.user,
            product=product
        )

        serializer = WishlistItemSerializer(
            wishlist_item,
            context={'request': request}
        )

        return Response(
            serializer.data,
            status=status.HTTP_201_CREATED if created
            else status.HTTP_200_OK
        )

class WishlistDeleteView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, product_id):
        deleted_count, _ = Wishlist.objects.filter(
            user=request.user,
            product_id=product_id
        ).delete()

        if deleted_count == 0:
            return Response(
                {'detail': 'Məhsul wishlist-də tapılmadı.'},
                status=status.HTTP_404_NOT_FOUND
            )

        return Response(status=status.HTTP_204_NO_CONTENT)

class ReviewListCreateView(ListCreateAPIView):
    serializer_class = ReviewSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Review.objects.filter(
            user=self.request.user
        ).select_related('product')

    def perform_create(self, serializer):
        serializer.save(
            user=self.request.user,
            is_approved=False
        )

class ReviewDetailView(RetrieveUpdateAPIView):
    serializer_class = ReviewSerializer
    permission_classes = [IsAuthenticated]
    http_method_names = ['get', 'put', 'patch', 'head', 'options']

    def get_queryset(self):
        return Review.objects.filter(
            user=self.request.user
        )

    def perform_update(self, serializer):
        serializer.save(is_approved=False)

class RegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = serializer.save()

        refresh = RefreshToken.for_user(user)

        return Response(
            {
                'user': UserSerializer(user).data,
                'access': str(refresh.access_token),
                'refresh': str(refresh),
            },
            status=status.HTTP_201_CREATED
        )

class ContactMessageCreateView(CreateAPIView):
    queryset = ContactMessage.objects.all()
    serializer_class = ContactMessageSerializer
    permission_classes = [AllowAny]

class ServiceListView(ListAPIView):
    queryset = Service.objects.all()
    serializer_class = ServiceSerializer
    permission_classes = [AllowAny]

class ProjectListView(ListAPIView):
    serializer_class = ProjectListSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        queryset = (
            Project.objects
            .prefetch_related("categories")
            .order_by("-id")
        )

        category_id = self.request.query_params.get("category")

        if category_id:
            queryset = queryset.filter(
                categories__id=category_id,
                categories__parent__isnull=True,
            )

        return queryset.distinct()

class ProjectDetailView(RetrieveAPIView):
    serializer_class = ProjectDetailSerializer
    permission_classes = [AllowAny]

    queryset = (
        Project.objects
        .prefetch_related(
            "categories",
            "additional_images",
        )
    )

class AboutSectionListView(ListAPIView):
    queryset = AboutSection.objects.all()
    serializer_class = AboutSectionSerializer
    permission_classes = [AllowAny]

class CatalogListView(ListAPIView):
    serializer_class = CatalogItemSerializer
    permission_classes = [AllowAny]
    pagination_class = CatalogPagination

    queryset = CatalogItem.objects.all().order_by("-id")

class SiteSettingsView(RetrieveAPIView):
    serializer_class = SiteSettingsSerializer
    permission_classes = [AllowAny]

    def get_object(self):
        return SiteSettings.objects.get(pk=1)

class SocialMediaListView(ListAPIView):
    queryset = SocialMedia.objects.all().order_by('id')
    serializer_class = SocialMediaSerializer
    permission_classes = [AllowAny]


class SiteSearchView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        query = request.query_params.get("q", "").strip()

        if not query:
            return Response([])

        results = []

        products = Product.objects.filter(
            Q(name__icontains=query) |
            Q(article__icontains=query)
        )

        for product in products:
            results.append({
                "id": product.id,
                "title": product.name,
                "type": "product",
                "image": product.main_image.url if product.main_image else None,
                "url": f"/products/{product.id}",
            })

        categories = Category.objects.filter(
            name__icontains=query
        )

        for category in categories:
            results.append({
                "id": category.id,
                "title": category.name,
                "type": "category",
                "image": None,
                "url": f"/products?category={category.id}",
            })

        services = Service.objects.filter(
            Q(name__icontains=query) |
            Q(description__icontains=query)
        )

        for service in services:
            results.append({
                "id": service.id,
                "title": service.name,
                "type": "service",
                "image": service.image.url if service.image else None,
                "url": f"/services/{service.id}",
            })

        projects = Project.objects.filter(
            title__icontains=query
        )

        for project in projects:
            results.append({
                "id": project.id,
                "title": project.title,
                "type": "project",
                "image": project.main_image.url if project.main_image else None,
                "url": f"/projects/{project.id}",
            })

        return Response(results)
