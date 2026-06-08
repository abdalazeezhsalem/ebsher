from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse, HttpResponseForbidden
from django.views.decorators.csrf import csrf_exempt
from core.models import Order, OrderItem, Review, GalleryItem, OrderStatus, ProductCategory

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

    # Fetch reviews & gallery items
    reviews = Review.objects.all().order_by('-created_at')
    gallery_items = list(GalleryItem.objects.all().order_by('-created_at'))
    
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
