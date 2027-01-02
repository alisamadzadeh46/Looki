from django.contrib import admin

from home.tones import TonedImageAdminMixin

from .models import Brand, Category, Images, Product, ProductFeature, Review


@admin.register(Category)
class CategoryAdmin(TonedImageAdminMixin, admin.ModelAdmin):
    list_display = ('name', 'sub_category', 'slug')
    search_fields = ('name',)
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Brand)
class BrandAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug')
    search_fields = ('name',)
    prepopulated_fields = {'slug': ('name',)}


class ProductImageInline(admin.TabularInline):
    model = Images
    extra = 1


class ProductFeatureInline(admin.TabularInline):
    model = ProductFeature
    extra = 1


@admin.register(Product)
class ProductAdmin(TonedImageAdminMixin, admin.ModelAdmin):
    list_display = ('name', 'price', 'discount_price', 'stock', 'status', 'image_tag')
    list_editable = ('price', 'discount_price', 'stock', 'status')
    list_filter = ('status', 'category', 'brand', 'new', 'are_selling', 'future')
    search_fields = ('name', 'summary')
    readonly_fields = ('image_tag',)
    filter_horizontal = ('category',)
    inlines = (ProductImageInline, ProductFeatureInline)
    prepopulated_fields = {'slug': ('name',)}
    list_per_page = 20


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('product', 'user', 'rating', 'approved', 'created')
    list_filter = ('approved', 'rating')
    search_fields = ('product__name', 'user__username', 'text')
    autocomplete_fields = ('product', 'user')
    actions = ('approve',)

    @admin.action(description='تایید نظرات انتخاب شده')
    def approve(self, request, queryset):
        self.message_user(request, '{} نظر تایید شد'.format(queryset.update(approved=True)))
