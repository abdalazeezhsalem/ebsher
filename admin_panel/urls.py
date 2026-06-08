from django.urls import path
from . import views

urlpatterns = [
    path('', views.admin_dashboard, name='admin_dashboard'),
    path('order/<int:order_id>/status/', views.update_order_status, name='update_order_status'),
    path('review/<int:review_id>/toggle/', views.toggle_review_approval, name='toggle_review_approval'),
    path('review/<int:review_id>/delete/', views.delete_review, name='delete_review'),
    path('gallery/<int:item_id>/toggle/', views.toggle_gallery_active, name='toggle_gallery_active'),
    path('product/save/', views.save_product, name='save_product'),
    path('product/<int:product_id>/toggle/', views.toggle_product_active, name='toggle_product_active'),
    path('logout/', views.logout_admin, name='logout_admin'),
]
