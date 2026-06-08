from django.test import TestCase, Client
from django.urls import reverse
from core.models import Order, OrderItem, OrderStatus, ProductCategory

class OrderTrackingTests(TestCase):
    def setUp(self):
        self.client = Client()
        
        # Seed test order
        self.order = Order.objects.create(
            order_number="ABR-TRACK1",
            customer_name="Track Customer",
            customer_email="track@ebsher.com",
            customer_phone="0512345678",
            shipping_address="Jeddah, Saudi Arabia",
            status=OrderStatus.PROCESSING,
            total_price=120.00
        )
        
        self.item = OrderItem.objects.create(
            order=self.order,
            product_category=ProductCategory.MUG,
            product_name="Ceramic Mug",
            quantity=2,
            unit_price=60.00,
            selected_color="#FFFFFF",
            selected_size="Standard"
        )

    def test_track_order_page_renders_form(self):
        """
        The tracking page should load without an order number.
        """
        response = self.client.get(reverse('track_order'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'core/track.html')
        self.assertContains(response, 'تتبع حالة طلبك')

    def test_track_order_successful_match(self):
        """
        Tracking a valid order number should display the visual status timeline and order details.
        """
        response = self.client.get(reverse('track_order'), {'order_number': 'ABR-TRACK1'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'ABR-TRACK1')
        self.assertContains(response, 'Track Customer')
        self.assertContains(response, 'Jeddah, Saudi Arabia')
        self.assertContains(response, 'Ceramic Mug')

    def test_track_order_not_found(self):
        """
        Tracking a non-existent order number should show an error message.
        """
        response = self.client.get(reverse('track_order'), {'order_number': 'ABR-INVALID'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'الطلب غير موجود')

