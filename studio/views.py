import os
import json
import uuid
from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.core.files.storage import default_storage
from django.conf import settings
from . import cv_engine

def studio_view(request):
    """
    Renders the interactive canvas Design Studio.
    """
    category = request.GET.get('category', 'TSHIRT').upper()
    valid_categories = ['TSHIRT', 'MUG', 'MEDAL', 'BAG']
    if category not in valid_categories:
        category = 'TSHIRT'
        
    context = {
        'default_category': category
    }
    return render(request, 'studio/studio.html', context)

def api_upload_logo(request):
    """
    POST API: Uploads a user logo, runs a CV print quality audit (dimensions + sharpness),
    and returns upload results.
    """
    if request.method != 'POST':
        return JsonResponse({'error': 'POST method required.'}, status=405)
        
    logo_file = request.FILES.get('file')
    if not logo_file:
        return JsonResponse({'error': 'No file uploaded.'}, status=400)
        
    # Check extension
    ext = os.path.splitext(logo_file.name)[1].lower()
    if ext not in ['.png', '.jpg', '.jpeg', '.svg']:
        return JsonResponse({'error': 'Unsupported file format. Use PNG, JPG, or SVG.'}, status=400)
        
    # Check file size (max 5MB)
    if logo_file.size > 5 * 1024 * 1024:
        return JsonResponse({'error': 'File size exceeds maximum 5MB limit.'}, status=400)

    try:
        # Generate unique file name
        unique_name = f"logo_{uuid.uuid4().hex}{ext}"
        save_path = os.path.join(settings.MEDIA_ROOT, 'uploads', unique_name)
        
        # Ensure directory exists
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        
        # Save file
        with open(save_path, 'wb+') as destination:
            for chunk in logo_file.chunks():
                destination.write(chunk)
                
        # Run CV Image Quality Audit
        audit_results = cv_engine.audit_image_quality(save_path)
        
        file_url = f"{settings.MEDIA_URL}uploads/{unique_name}"
        
        return JsonResponse({
            'success': True,
            'url': file_url,
            'audit': audit_results
        })
    except Exception as e:
        return JsonResponse({'error': f"Failed to save logo: {str(e)}"}, status=500)

def api_remove_background(request):
    """
    POST API: Runs the AI background removal pipeline (rembg) on a previously uploaded image.
    """
    if request.method != 'POST':
        return JsonResponse({'error': 'POST method required.'}, status=405)
        
    try:
        body = json.loads(request.body.decode('utf-8'))
        image_url = body.get('imageUrl')
        
        if not image_url:
            return JsonResponse({'error': 'imageUrl parameter is required.'}, status=400)
            
        # Map URL to local path
        relative_path = image_url.lstrip('/')
        # Handle media url match
        if relative_path.startswith('media/'):
            relative_path = relative_path[6:]
            
        absolute_path = os.path.join(settings.MEDIA_ROOT, relative_path)
        
        if not os.path.exists(absolute_path):
            return JsonResponse({'error': 'Uploaded file not found on server.'}, status=404)
            
        # Prepare output path
        dir_name, base_name = os.path.split(absolute_path)
        name_part, _ = os.path.splitext(base_name)
        output_name = f"{name_part}_no_bg.png"
        output_path = os.path.join(dir_name, output_name)
        
        tolerance = int(body.get('tolerance', 50))
        # Apply AI Background Removal
        success = cv_engine.remove_background(absolute_path, output_path, tolerance=tolerance)
        
        if success:
            output_url = image_url.replace(base_name, output_name)
            return JsonResponse({
                'success': True,
                'url': output_url
            })
        else:
            return JsonResponse({'error': 'AI processing failed.'}, status=500)
            
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

def api_generate_preview(request):
    """
    POST API: Generates the photorealistic product mockup and the flat isolated design layers
    using OpenCV/Pillow, storing them in media directories and returning their URLs.
    """
    if request.method != 'POST':
        return JsonResponse({'error': 'POST method required.'}, status=405)
        
    try:
        body = json.loads(request.body.decode('utf-8'))
        product_type = body.get('productType', 'TSHIRT').upper()
        product_color_hex = body.get('productColor', '#FFFFFF')
        elements = body.get('elements', [])
        
        # Setup output names
        unique_id = uuid.uuid4().hex
        mockup_name = f"mockup_{product_type}_{unique_id}.png"
        design_name = f"design_{product_type}_{unique_id}.png"
        
        mockup_path = os.path.join(settings.MEDIA_ROOT, 'previews', mockup_name)
        design_path = os.path.join(settings.MEDIA_ROOT, 'designs', design_name)
        
        os.makedirs(os.path.dirname(mockup_path), exist_ok=True)
        os.makedirs(os.path.dirname(design_path), exist_ok=True)
        
        # Run CV blend pipeline
        cv_engine.warp_and_blend_design(
            product_type=product_type,
            product_color_hex=product_color_hex,
            elements=elements,
            output_mockup_path=mockup_path,
            output_design_path=design_path
        )
        
        mockup_url = f"{settings.MEDIA_URL}previews/{mockup_name}"
        design_url = f"{settings.MEDIA_URL}designs/{design_name}"
        
        return JsonResponse({
            'success': True,
            'finalPreviewUrl': mockup_url,
            'customDesignUrl': design_url
        })
    except Exception as e:
        return JsonResponse({'error': f"Rendering failed: {str(e)}"}, status=500)
