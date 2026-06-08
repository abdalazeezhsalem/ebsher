from django.urls import path
from . import views

urlpatterns = [
    path('', views.studio_view, name='studio'),
    path('api/upload/', views.api_upload_logo, name='studio_upload'),
    path('api/remove-bg/', views.api_remove_background, name='studio_remove_bg'),
    path('api/generate-preview/', views.api_generate_preview, name='studio_generate_preview'),
]
