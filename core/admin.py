from django.contrib import admin
from .models import Product, Order, OrderItem, Review, GalleryItem

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'base_price', 'is_active')
    search_fields = ('name', 'name_ar', 'slug')
    list_filter = ('category', 'is_active')

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('order_number', 'customer_name', 'customer_phone', 'status', 'total_price', 'created_at')
    search_fields = ('order_number', 'customer_name', 'customer_phone', 'customer_email')
    list_filter = ('status', 'created_at')
    inlines = [OrderItemInline]

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('customer_name', 'product_category', 'rating', 'is_approved', 'created_at')
    list_filter = ('rating', 'is_approved', 'product_category')
    search_fields = ('customer_name', 'comment')

@admin.register(GalleryItem)
class GalleryItemAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'is_active', 'created_at')
    list_filter = ('category', 'is_active')
    search_fields = ('title', 'title_ar')
