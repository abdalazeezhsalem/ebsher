from django.db import models

class ProductCategory(models.TextChoices):
    TSHIRT = 'TSHIRT', 'T-Shirt (تيشيرت)'
    MUG = 'MUG', 'Mug (كوب)'
    MEDAL = 'MEDAL', 'Medal (ميدالية)'
    BAG = 'BAG', 'Bag (حقيبة)'

class OrderStatus(models.TextChoices):
    PENDING = 'PENDING', 'Pending (قيد الانتظار)'
    PROCESSING = 'PROCESSING', 'Processing (قيد التنفيذ)'
    SHIPPED = 'SHIPPED', 'Shipped (تم الشحن)'
    DELIVERED = 'DELIVERED', 'Delivered (تم التسليم)'

class Product(models.Model):
    category = models.CharField(max_length=10, choices=ProductCategory.choices)
    name = models.CharField(max_length=255)
    name_ar = models.CharField(max_length=255)
    slug = models.SlugField(unique=True)
    base_price = models.DecimalField(max_digits=10, decimal_places=2)
    colors = models.JSONField(default=list)  # List of dicts: [{"name": "White", "hex": "#FFFFFF"}, ...]
    sizes = models.JSONField(default=list)   # List of strings: ["S", "M", ...]
    description = models.TextField()
    description_ar = models.TextField()
    image = models.CharField(max_length=255)  # Path to blank template (e.g. core/products/tshirt.png)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} ({self.get_category_display()})"

class Order(models.Model):
    order_number = models.CharField(max_length=50, unique=True)
    customer_name = models.CharField(max_length=255)
    customer_email = models.EmailField()
    customer_phone = models.CharField(max_length=50)
    shipping_address = models.TextField()
    notes = models.TextField(blank=True, default="")
    status = models.CharField(max_length=20, choices=OrderStatus.choices, default=OrderStatus.PENDING)
    total_price = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Order {self.order_number} - {self.customer_name}"

class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product_category = models.CharField(max_length=20, choices=ProductCategory.choices)
    product_name = models.CharField(max_length=255)
    quantity = models.PositiveIntegerField()
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    selected_color = models.CharField(max_length=50)
    selected_size = models.CharField(max_length=50)
    custom_text = models.TextField(blank=True, default="")
    custom_image_url = models.CharField(max_length=500, blank=True, default="") # Raw transparent design URL
    final_preview_url = models.CharField(max_length=500, blank=True, default="") # Photorealistic mockup URL
    design_data = models.JSONField(blank=True, null=True)                      # Detailed coordinates & properties
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.quantity} x {self.product_name} in {self.order.order_number}"

class Review(models.Model):
    customer_name = models.CharField(max_length=255)
    rating = models.PositiveIntegerField()
    comment = models.TextField()
    comment_ar = models.TextField(blank=True, default="")
    product_category = models.CharField(max_length=20, choices=ProductCategory.choices)
    is_approved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Review by {self.customer_name} ({self.rating}/5)"

class GalleryItem(models.Model):
    title = models.CharField(max_length=255)
    title_ar = models.CharField(max_length=255)
    image_url = models.CharField(max_length=255)
    category = models.CharField(max_length=20, choices=ProductCategory.choices)
    description = models.TextField(blank=True, default="")
    description_ar = models.TextField(blank=True, default="")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title
