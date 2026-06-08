from django.test import TestCase, Client
from django.urls import reverse
from core.models import Order, OrderItem, Review, GalleryItem, OrderStatus, ProductCategory

class AdminPanelTests(TestCase):
    def setUp(self):
        self.client = Client()
        
        # Seed test data
        self.order = Order.objects.create(
            order_number="ABR-TEST99",
            customer_name="Test Customer",
            customer_email="test@ebsher.com",
            customer_phone="0500000000",
            shipping_address="Riyadh, Saudi Arabia",
            notes="Handle with care",
            status=OrderStatus.PENDING,
            total_price=99.99
        )
        
        self.order_item = OrderItem.objects.create(
            order=self.order,
            product_category=ProductCategory.TSHIRT,
            product_name="Custom T-Shirt",
            quantity=1,
            unit_price=89.99,
            selected_color="#FFFFFF",
            selected_size="M",
            custom_text="Design Text",
            custom_image_url="/media/uploads/test.png",
            final_preview_url="/media/previews/test_mockup.png",
            design_data={
                "elements": [
                    {
                        "type": "text",
                        "text": "Design Text",
                        "x": 100,
                        "y": 150,
                        "width": 120,
                        "height": 30,
                        "rotation": 0,
                        "fontFamily": "Cairo",
                        "fontSize": 24,
                        "fontColor": "#000000"
                    }
                ]
            }
        )
        
        self.review = Review.objects.create(
            customer_name="Reviewer",
            rating=5,
            comment="Awesome quality!",
            product_category=ProductCategory.TSHIRT,
            is_approved=False
        )
        
        self.gallery_item = GalleryItem.objects.create(
            title="Sleek Medal",
            title_ar="ميدالية أنيقة",
            image_url="/static/core/products/medal.png",
            category=ProductCategory.MEDAL,
            is_active=True
        )

    def test_unauthenticated_dashboard_redirects_to_login(self):
        """
        Unauthenticated requests should render the login page.
        """
        response = self.client.get(reverse('admin_dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'admin_panel/login.html')
        self.assertContains(response, 'رمز المرور السري')

    def test_passcode_authentication_failure(self):
        """
        Submitting an incorrect passcode should show an error and keep the user unauthenticated.
        """
        response = self.client.post(reverse('admin_dashboard'), {'passcode': 'wrong_pass'})
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'admin_panel/login.html')
        self.assertContains(response, 'رمز المرور غير صحيح')
        self.assertFalse(self.client.session.get('admin_authenticated', False))

    def test_passcode_authentication_success(self):
        """
        Submitting a correct passcode ('1234' or 'absher2026') should authenticate and redirect.
        """
        response = self.client.post(reverse('admin_dashboard'), {'passcode': '1234'}, follow=True)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'admin_panel/dashboard.html')
        session = self.client.session
        self.assertTrue(session.get('admin_authenticated'))

    def test_authenticated_dashboard_shows_orders(self):
        """
        An authenticated user can view the orders and stats.
        """
        # Set session variable directly
        session = self.client.session
        session['admin_authenticated'] = True
        session.save()
        
        response = self.client.get(reverse('admin_dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'admin_panel/dashboard.html')
        self.assertContains(response, 'ABR-TEST99')
        self.assertContains(response, 'Test Customer')
        self.assertContains(response, 'Custom T-Shirt')

    def test_update_order_status(self):
        """
        Authenticated users can update the order fulfillment status.
        """
        session = self.client.session
        session['admin_authenticated'] = True
        session.save()
        
        url = reverse('update_order_status', args=[self.order.id])
        response = self.client.post(url, {'status': OrderStatus.PROCESSING})
        
        # Verify db updated
        self.order.refresh_from_db()
        self.assertEqual(self.order.status, OrderStatus.PROCESSING)
        self.assertEqual(response.status_code, 302) # Redirects back

    def test_toggle_review_approval(self):
        """
        Authenticated users can toggle review approval status.
        """
        session = self.client.session
        session['admin_authenticated'] = True
        session.save()
        
        url = reverse('toggle_review_approval', args=[self.review.id])
        response = self.client.post(url)
        
        self.review.refresh_from_db()
        self.assertTrue(self.review.is_approved)
        
        # Toggle back
        self.client.post(url)
        self.review.refresh_from_db()
        self.assertFalse(self.review.is_approved)

    def test_delete_review(self):
        """
        Authenticated users can delete customer reviews.
        """
        session = self.client.session
        session['admin_authenticated'] = True
        session.save()
        
        url = reverse('delete_review', args=[self.review.id])
        response = self.client.post(url)
        
        self.assertFalse(Review.objects.filter(id=self.review.id).exists())

    def test_toggle_gallery_active(self):
        """
        Authenticated users can toggle active state of work gallery items.
        """
        session = self.client.session
        session['admin_authenticated'] = True
        session.save()
        
        url = reverse('toggle_gallery_active', args=[self.gallery_item.id])
        response = self.client.post(url)
        
        self.gallery_item.refresh_from_db()
        self.assertFalse(self.gallery_item.is_active)

    def test_logout(self):
        """
        Logging out removes the session authentication flag.
        """
        session = self.client.session
        session['admin_authenticated'] = True
        session.save()
        
        response = self.client.get(reverse('logout_admin'))
        self.assertEqual(response.status_code, 302)
        
        # Check session is cleared
        self.assertFalse(self.client.session.get('admin_authenticated', False))

    def test_create_and_update_product(self):
        """
        Authenticated administrators can create and update products.
        """
        session = self.client.session
        session['admin_authenticated'] = True
        session.save()
        
        from core.models import Product
        
        # 1. Create a product
        create_url = reverse('save_product')
        payload = {
            'category': 'MUG',
            'name': 'New Ceramic Mug',
            'name_ar': 'كوب سيراميك جديد',
            'base_price': '45.00',
            'description': 'Description Eng',
            'description_ar': 'الوصف العربي',
            'image': 'core/products/mug.png'
        }
        response = self.client.post(create_url, payload)
        self.assertEqual(response.status_code, 302)
        
        # Verify created in db
        new_prod = Product.objects.get(name='New Ceramic Mug')
        self.assertEqual(float(new_prod.base_price), 45.00)
        self.assertEqual(new_prod.category, 'MUG')
        
        # 2. Update the product
        payload['product_id'] = new_prod.id
        payload['base_price'] = '49.99'
        response = self.client.post(create_url, payload)
        self.assertEqual(response.status_code, 302)
        
        new_prod.refresh_from_db()
        self.assertEqual(float(new_prod.base_price), 49.99)

    def test_toggle_product_active(self):
        """
        Authenticated administrators can toggle the active status of products.
        """
        session = self.client.session
        session['admin_authenticated'] = True
        session.save()
        
        from core.models import Product
        test_product = Product.objects.create(
            category='TSHIRT',
            name='Test Shirt',
            name_ar='تيشيرت تجريبي',
            slug='test-shirt',
            base_price=99.00,
            is_active=True
        )
        
        toggle_url = reverse('toggle_product_active', args=[test_product.id])
        response = self.client.post(toggle_url)
        self.assertEqual(response.status_code, 302)
        
        test_product.refresh_from_db()
        self.assertFalse(test_product.is_active)

