from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse, HttpResponseForbidden
from django.views.decorators.csrf import csrf_exempt
from core.models import Product, Order, OrderItem, Review, GalleryItem, OrderStatus, ProductCategory

def admin_dashboard(request):
    """
    Renders the secure Admin Production Dashboard.
    Handles passcode login and displays orders, reviews, and gallery items.
    """
    # Get current language (Arabic by default)
    lang = request.GET.get('lang', request.session.get('absher_lang', 'ar'))
    request.session['absher_lang'] = lang
    
    # Passcode Authentication Check
    if not request.session.get('admin_authenticated', False):
        error_msg = None
        if request.method == 'POST':
            passcode = request.POST.get('passcode')
            if passcode in ['1234', 'absher2026']:
                request.session['admin_authenticated'] = True
                return redirect('admin_dashboard')
            else:
                error_msg = 'رمز المرور غير صحيح (Incorrect Passcode)'
        
        return render(request, 'admin_panel/login.html', {
            'error': error_msg,
            'lang': lang,
            'is_rtl': lang == 'ar'
        })

    # Fetch filters
    status_filter = request.GET.get('status', '').upper()
    search_query = request.GET.get('search', '').strip()
    category_filter = request.GET.get('category', '').upper()

    # Query Orders
    orders = Order.objects.prefetch_related('items').all().order_by('-created_at')
    
    # Apply filters
    if status_filter and status_filter in OrderStatus:
        orders = orders.filter(status=status_filter)
    if category_filter and category_filter in ProductCategory:
        orders = orders.filter(items__product_category=category_filter).distinct()
    if search_query:
        # We can search by order_number, customer_name, customer_email, customer_phone
        from django.db.models import Q
        orders = orders.filter(
            Q(order_number__icontains=search_query) |
            Q(customer_name__icontains=search_query) |
            Q(customer_phone__icontains=search_query) |
            Q(customer_email__icontains=search_query)
        )

    # Fetch summary stats
    total_orders = Order.objects.count()
    pending_orders = Order.objects.filter(status=OrderStatus.PENDING).count()
    processing_orders = Order.objects.filter(status=OrderStatus.PROCESSING).count()
    shipped_orders = Order.objects.filter(status=OrderStatus.SHIPPED).count()
    delivered_orders = Order.objects.filter(status=OrderStatus.DELIVERED).count()
    
    total_revenue = sum(order.total_price for order in Order.objects.all())

    # Fetch reviews, gallery items, and products
    reviews = Review.objects.all().order_by('-created_at')
    gallery_items = list(GalleryItem.objects.all().order_by('-created_at'))
    products = Product.objects.all().order_by('category', 'id')
    
    # Resolve relative static URLs in Python
    from django.templatetags.static import static
    for item in gallery_items:
        if item.image_url and not item.image_url.startswith('/') and not item.image_url.startswith('http'):
            item.resolved_image_url = static(item.image_url)
        else:
            item.resolved_image_url = item.image_url or ''

    context = {
        'orders': orders,
        'reviews': reviews,
        'gallery_items': gallery_items,
        'products': products,
        'lang': lang,
        'is_rtl': lang == 'ar',
        'status_choices': OrderStatus.choices,
        'product_categories': ProductCategory.choices,
        'stats': {
            'total_orders': total_orders,
            'pending': pending_orders,
            'processing': processing_orders,
            'shipped': shipped_orders,
            'delivered': delivered_orders,
            'revenue': total_revenue
        },
        'status_filter': status_filter,
        'search_query': search_query,
        'category_filter': category_filter,
    }
    
    return render(request, 'admin_panel/dashboard.html', context)

def update_order_status(request, order_id):
    """
    POST View: Updates an order's fulfillment status.
    """
    if not request.session.get('admin_authenticated', False):
        return HttpResponseForbidden("Not authorized")

    if request.method == 'POST':
        order = get_object_or_404(Order, id=order_id)
        new_status = request.POST.get('status')
        
        if new_status in OrderStatus:
            order.status = new_status
            order.save()
            
            # Support AJAX request
            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                return JsonResponse({
                    'success': True,
                    'order_number': order.order_number,
                    'status': order.status,
                    'status_display': order.get_status_display()
                })
                
        # Redirect back to the dashboard
        return redirect(request.META.get('HTTP_REFERER', 'admin_dashboard'))
        
    return HttpResponseForbidden("Invalid request")

def toggle_review_approval(request, review_id):
    """
    POST View: Approves or hides a customer review.
    """
    if not request.session.get('admin_authenticated', False):
        return HttpResponseForbidden("Not authorized")

    if request.method == 'POST':
        review = get_object_or_404(Review, id=review_id)
        review.is_approved = not review.is_approved
        review.save()
        
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({
                'success': True,
                'is_approved': review.is_approved
            })
            
        return redirect(request.META.get('HTTP_REFERER', 'admin_dashboard'))

    return HttpResponseForbidden("Invalid request")

def delete_review(request, review_id):
    """
    POST View: Deletes a customer review.
    """
    if not request.session.get('admin_authenticated', False):
        return HttpResponseForbidden("Not authorized")

    if request.method == 'POST':
        review = get_object_or_404(Review, id=review_id)
        review.delete()
        
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({'success': True})
            
        return redirect(request.META.get('HTTP_REFERER', 'admin_dashboard'))

    return HttpResponseForbidden("Invalid request")

def toggle_gallery_active(request, item_id):
    """
    POST View: Toggles visibility of a gallery item.
    """
    if not request.session.get('admin_authenticated', False):
        return HttpResponseForbidden("Not authorized")

    if request.method == 'POST':
        item = get_object_or_404(GalleryItem, id=item_id)
        item.is_active = not item.is_active
        item.save()
        
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({
                'success': True,
                'is_active': item.is_active
            })
            
        return redirect(request.META.get('HTTP_REFERER', 'admin_dashboard'))

    return HttpResponseForbidden("Invalid request")

def logout_admin(request):
    """
    GET View: Logs out the administrator.
    """
    if 'admin_authenticated' in request.session:
        del request.session['admin_authenticated']
    return redirect('admin_dashboard')

def save_product(request):
    """
    POST View: Creates a new product or updates an existing product.
    """
    if not request.session.get('admin_authenticated', False):
        return HttpResponseForbidden("Not authorized")
        
    if request.method == 'POST':
        product_id = request.POST.get('product_id')
        category = request.POST.get('category')
        name = request.POST.get('name')
        name_ar = request.POST.get('name_ar')
        base_price = request.POST.get('base_price')
        description = request.POST.get('description', '')
        description_ar = request.POST.get('description_ar', '')
        image = request.POST.get('image', '')
        
        # Validate/Generate slug
        from django.utils.text import slugify
        import random
        slug = slugify(name)
        if not slug:
            slug = f"{category.lower()}-{random.randint(1000, 9999)}"
            
        # Defaults for colors, sizes, and templates based on category
        default_colors = {
            'TSHIRT': [{"name": "White", "hex": "#FFFFFF"}, {"name": "Black", "hex": "#1a1a1a"}, {"name": "Navy", "hex": "#1e3a5f"}, {"name": "Red", "hex": "#dc2626"}, {"name": "Gray", "hex": "#6b7280"}, {"name": "Green", "hex": "#16a34a"}],
            'MUG': [{"name": "White", "hex": "#FFFFFF"}, {"name": "Black", "hex": "#1a1a1a"}, {"name": "Blue", "hex": "#2563eb"}, {"name": "Red", "hex": "#dc2626"}, {"name": "Pink", "hex": "#ec4899"}],
            'MEDAL': [{"name": "Gold", "hex": "#d4a017"}, {"name": "Silver", "hex": "#c0c0c0"}, {"name": "Bronze", "hex": "#cd7f32"}],
            'BAG': [{"name": "Natural", "hex": "#f5f0e8"}, {"name": "Black", "hex": "#1a1a1a"}, {"name": "Navy", "hex": "#1e3a5f"}, {"name": "Red", "hex": "#dc2626"}, {"name": "Green", "hex": "#16a34a"}]
        }
        default_sizes = {
            'TSHIRT': ["S", "M", "L", "XL", "XXL"],
            'MUG': ["Standard", "Large"],
            'MEDAL': ["Small", "Standard", "Large"],
            'BAG': ["Standard", "Large"]
        }
        default_images = {
            'TSHIRT': "core/products/tshirt.png",
            'MUG': "core/products/mug.png",
            'MEDAL': "core/products/medal.png",
            'BAG': "core/products/bag.png"
        }

        if product_id:
            # Update existing
            product = get_object_or_404(Product, id=product_id)
            product.category = category
            product.name = name
            product.name_ar = name_ar
            product.base_price = base_price
            product.description = description
            product.description_ar = description_ar
            if image:
                product.image = image
            product.save()
        else:
            # Create new
            # Ensure slug uniqueness
            base_slug = slug
            counter = 1
            while Product.objects.filter(slug=slug).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
                
            Product.objects.create(
                category=category,
                name=name,
                name_ar=name_ar,
                slug=slug,
                base_price=base_price,
                colors=default_colors.get(category, [{"name": "White", "hex": "#FFFFFF"}]),
                sizes=default_sizes.get(category, ["Standard"]),
                description=description,
                description_ar=description_ar,
                image=image or default_images.get(category, "core/products/tshirt.png"),
                is_active=True
            )
            
        # Clear specific local tab selection if wanted, or let tab stay
        return redirect('admin_dashboard')
        
    return HttpResponseForbidden("Invalid request")

def toggle_product_active(request, product_id):
    """
    POST View: Toggles product active/inactive state.
    """
    if not request.session.get('admin_authenticated', False):
        return HttpResponseForbidden("Not authorized")
        
    if request.method == 'POST':
        product = get_object_or_404(Product, id=product_id)
        product.is_active = not product.is_active
        product.save()
        
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({
                'success': True,
                'is_active': product.is_active
            })
            
        return redirect('admin_dashboard')
        
    return HttpResponseForbidden("Invalid request")
