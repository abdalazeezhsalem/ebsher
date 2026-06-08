import json
import random
import string
from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from core.models import Product, Order, OrderItem, Review, GalleryItem, OrderStatus, ProductCategory

def home(request):
    reviews = Review.objects.filter(is_approved=True).order_by('-created_at')[:8]
    gallery_items = GalleryItem.objects.filter(is_active=True).order_by('-created_at')[:6]
    
    # Static categories configurations
    categories_info = {
        'TSHIRT': {
            'name': 'T-Shirt',
            'name_ar': 'تيشيرت مخصص',
            'image': 'core/products/tshirt.png',
            'min_price': '89.99',
            'description': 'تيشيرت قطني 100% مريح للغاية للارتداء اليومي وبأعلى دقة طباعة.'
        },
        'MUG': {
            'name': 'Mug',
            'name_ar': 'كوب سيراميك',
            'image': 'core/products/mug.png',
            'min_price': '39.99',
            'description': 'كوب سيراميك فاخر للقهوة والشاي بلمسة  لامعة وطباعة حرارية.'
        },
        'MEDAL': {
            'name': 'Medal',
            'name_ar': 'ميدالية للتكريم',
            'image': 'core/products/medal.png',
            'min_price': '74.99',
            'description': 'ميدالية معدنية ثقيلة ومقاومة للصدأ، مناسبة للتكريم والجوائز الرسمية.'
        },
        'BAG': {
            'name': 'Bag',
            'name_ar': 'حقيبة توت قماشية',
            'image': 'core/products/bag.png',
            'min_price': '34.99',
            'description': 'حقيبة قماشية صديقة للبيئة متينة وقابلة لإعادة الاستخدام بمساحة طباعة واسعة.'
        }
    }
    
    context = {
        'reviews': reviews,
        'gallery_items': gallery_items,
        'categories_info': categories_info
    }
    return render(request, 'core/index.html', context)

def cart(request):
    return render(request, 'core/cart.html')

def generate_order_number():
    chars = string.ascii_uppercase + string.digits
    code = "".join(random.choices(chars, k=6))
    return f"ABR-{code}"

def checkout(request):
    if request.method == 'POST':
        try:
            body = json.loads(request.body.decode('utf-8'))
            customer_name = body.get('customer_name')
            customer_email = body.get('customer_email')
            customer_phone = body.get('customer_phone')
            shipping_address = body.get('shipping_address')
            notes = body.get('notes', '')
            items = body.get('items', [])

            if not all([customer_name, customer_email, customer_phone, shipping_address, items]):
                return JsonResponse({'success': False, 'error': 'بعض الحقول المطلوبة مفقودة.'}, status=400)

            # Calculate total securely on the server
            total_price = 0
            calculated_items = []
            
            for item in items:
                qty = int(item.get('quantity', 1))
                p_cat = item.get('productType', 'TSHIRT')
                
                # Fetch product from DB to get base price
                product = Product.objects.filter(category=p_cat, is_active=True).first()
                if product:
                    base_p = float(product.base_price)
                else:
                    # Fallback defaults if not in db
                    fallback_prices = {'TSHIRT': 89.99, 'MUG': 39.99, 'MEDAL': 74.99, 'BAG': 34.99}
                    base_p = fallback_prices.get(p_cat, 89.99)
                
                # Size premium
                size = item.get('selectedSize', 'Standard')
                size_premium = 0
                if p_cat == 'TSHIRT' and (size == 'XL' or size == 'XXL'):
                    size_premium = 10 if size == 'XXL' else 5
                elif p_cat in ['MUG', 'BAG'] and size == 'Large':
                    size_premium = 5
                elif p_cat == 'MEDAL' and size == 'Large':
                    size_premium = 10
                
                # Design fee (10 SAR if any text or upload exists)
                has_custom = bool(item.get('customText') or item.get('customDesignUrl'))
                design_fee = 10 if has_custom else 0
                
                unit_p = base_p + size_premium + design_fee
                line_price = unit_p * qty
                total_price += line_price
                
                calculated_items.append({
                    'item_data': item,
                    'qty': qty,
                    'p_cat': p_cat,
                    'unit_price': unit_p
                })

            # Generate unique order number
            order_number = generate_order_number()
            while Order.objects.filter(order_number=order_number).exists():
                order_number = generate_order_number()

            # Create Order
            order = Order.objects.create(
                order_number=order_number,
                customer_name=customer_name,
                customer_email=customer_email,
                customer_phone=customer_phone,
                shipping_address=shipping_address,
                notes=notes,
                total_price=total_price,
                status=OrderStatus.PENDING
            )

            # Create OrderItems
            for calc_item in calculated_items:
                item = calc_item['item_data']
                p_cat = calc_item['p_cat']
                if p_cat not in ProductCategory:
                    p_cat = ProductCategory.TSHIRT
                
                OrderItem.objects.create(
                    order=order,
                    product_category=p_cat,
                    product_name=item.get('productName', 'Custom Product'),
                    quantity=calc_item['qty'],
                    unit_price=calc_item['unit_price'],
                    selected_color=item.get('selectedColor', 'White'),
                    selected_size=item.get('selectedSize', 'Standard'),
                    custom_text=item.get('customText', ''),
                    custom_image_url=item.get('customDesignUrl', ''), # AI background removed layer
                    final_preview_url=item.get('finalPreviewUrl', ''),  # Photorealistic preview mockup
                    design_data=item.get('designData', {})             # exact coordinates, rotation, scales
                )

            return JsonResponse({'success': True, 'order_number': order_number})
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)}, status=500)
            
    return render(request, 'core/checkout.html')

def checkout_success(request):
    return render(request, 'core/success.html')

def track_order(request):
    """
    Renders the Order Tracking page where customers can search for their order
    by order number (e.g. ABR-XXXXXX).
    """
    order_number = request.GET.get('order_number', '').strip().upper()
    order = None
    error_message = None
    
    if order_number:
        try:
            order = Order.objects.prefetch_related('items').get(order_number=order_number)
        except Order.DoesNotExist:
            error_message = 'الطلب غير موجود. يرجى التحقق من الرقم والمحاولة مرة أخرى (Order not found. Please check and try again).'
            
    lang = request.session.get('absher_lang', 'ar')
    is_rtl = lang == 'ar'
    
    context = {
        'order': order,
        'order_number': order_number,
        'error_message': error_message,
        'is_rtl': is_rtl,
        'lang': lang,
    }
    return render(request, 'core/track.html', context)
