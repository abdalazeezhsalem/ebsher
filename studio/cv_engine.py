import os
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from rembg import remove
from django.conf import settings

def remove_background(input_path, output_path, tolerance=50):
    """
    Strips background pixels from an image using the rembg ONNX pipeline with Alpha Matting.
    Applies morphological operations and a Gaussian blur on the alpha channel mask
    to smooth out edges and generate print-ready transparent PNGs.
    """
    try:
        input_image = Image.open(input_path)
        
        # Map tolerance slider (0-100) to rembg alpha matting parameters
        # Erode size: higher tolerance = more aggressive background erosion
        erode_size = int(4 + (tolerance / 8))  # default 10 at tolerance=50
        
        # Foreground threshold: higher tolerance = stricter foreground definition (keeps less)
        foreground_threshold = int(270 - (tolerance * 0.6))  # default 240 at tolerance=50
        
        # Background threshold: higher tolerance = looser background definition (cuts more)
        background_threshold = int(5 + (tolerance * 0.2))  # default 15 at tolerance=50

        # Run rembg with alpha matting enabled
        output_image = remove(
            input_image,
            alpha_matting=True,
            alpha_matting_foreground_threshold=foreground_threshold,
            alpha_matting_background_threshold=background_threshold,
            alpha_matting_erode_size=erode_size
        )
        
        # Post-process the alpha channel mask using OpenCV
        img_np = np.array(output_image)  # Convert PIL (RGBA) to NumPy array
        img_np = cv2.cvtColor(img_np, cv2.COLOR_RGBA2BGRA)
        
        alpha = img_np[:, :, 3]
        bgr = img_np[:, :, 0:3]
        
        # Run morphological closing and opening to fill holes and remove stray dust pixels
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
        alpha = cv2.morphologyEx(alpha, cv2.MORPH_CLOSE, kernel)
        alpha = cv2.morphologyEx(alpha, cv2.MORPH_OPEN, kernel)
        
        # Bleed foreground colors into background to prevent edge halos
        # We dilate the BGR channels under the mask where alpha is 0
        bg_mask = (alpha == 0)
        kernel_dilate = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        dilated_bgr = cv2.dilate(bgr, kernel_dilate)
        bgr_bleed = bgr.copy()
        bgr_bleed[bg_mask] = dilated_bgr[bg_mask]
        img_np[:, :, 0:3] = bgr_bleed
        
        # Apply a subtle Gaussian blur to the alpha channel mask to anti-alias and smooth edges
        alpha_smoothed = cv2.GaussianBlur(alpha, (3, 3), 0)
        
        # Replace the alpha channel mask with the smoothed version
        img_np[:, :, 3] = alpha_smoothed
        
        # Convert back to PIL Image and save
        final_image = Image.fromarray(cv2.cvtColor(img_np, cv2.COLOR_BGRA2RGBA))
        final_image.save(output_path, "PNG")
        return True
    except Exception as e:
        print(f"Error in AI background removal: {e}")
        return False

def audit_image_quality(image_path):
    """
    Performs a Print Quality Audit on user uploaded logos.
    Checks resolution, dimensions, and sharpness (Laplacian variance).
    """
    results = {
        "valid": True,
        "warnings": [],
        "width": 0,
        "height": 0,
        "sharpness": 0.0
    }
    
    try:
        if not os.path.exists(image_path):
            return {"valid": False, "warnings": ["الملف غير موجود."], "width": 0, "height": 0, "sharpness": 0.0}

        img = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
        if img is None:
            return {"valid": False, "warnings": ["صيغة الصورة غير مدعومة أو تالفة."], "width": 0, "height": 0, "sharpness": 0.0}
        
        h, w = img.shape
        results["width"] = w
        results["height"] = h
        
        laplacian_var = cv2.Laplacian(img, cv2.CV_64F).var()
        results["sharpness"] = round(laplacian_var, 2)
        
        if w < 300 or h < 300:
            results["valid"] = False
            results["warnings"].append("أبعاد الشعار منخفضة جداً للطباعة (أقل من 300 بكسل). قد يظهر مشوشاً جداً عند الطباعة.")
        elif w < 600 or h < 600:
            results["warnings"].append("دقة الشعار متوسطة. قد تظهر بعض البكسلة البسيطة عند تكبيره.")
            
        if laplacian_var < 80.0:
            results["warnings"].append("الشعار يبدو ضبابياً أو خارج نطاق التركيز (Blurry). ننصح برفع نسخة أكثر حدة ووضوحاً.")
            
    except Exception as e:
        results["valid"] = False
        results["warnings"].append(f"حدث خطأ أثناء فحص جودة الصورة: {str(e)}")
        
    return results

def get_best_font(font_family_name, font_size):
    """
    Tries to locate a suitable TrueType/OpenType font on macOS supplemental libraries.
    Falls back to default system font if not found.
    """
    font_paths = [
        "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/System/Library/Fonts/Supplemental/Times New Roman.ttf",
        "/System/Library/Fonts/Supplemental/Courier New.ttf",
        "/System/Library/Fonts/Supplemental/Georgia.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
        "/System/Library/Fonts/Cache/Cairo-Regular.ttf",
    ]
    
    family_map = {
        'cairo': ["/System/Library/Fonts/Supplemental/DecoTypeNaskh.ttf", "/System/Library/Fonts/Supplemental/Arial.ttf"],
        'arial': ["/System/Library/Fonts/Supplemental/Arial.ttf"],
        'georgia': ["/System/Library/Fonts/Supplemental/Georgia.ttf"],
        'courier': ["/System/Library/Fonts/Supplemental/Courier New.ttf"],
        'amiri': ["/System/Library/Fonts/Supplemental/DecoTypeNaskh.ttf", "/System/Library/Fonts/Supplemental/Times New Roman.ttf"]
    }
    
    cleaned_name = font_family_name.lower().split(',')[0].strip().replace('"', '')
    search_list = family_map.get(cleaned_name, font_paths) + font_paths
    
    for path in search_list:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, font_size)
            except Exception:
                continue
                
    return ImageFont.load_default()

def warp_mug_cylinder(flat_design_np, print_area):
    """
    Warp a flat design canvas horizontally (cylindrical compression) and vertically (smile curve)
    to match the physical surface projection of a ceramic mug without distorting the design's aspect ratio.
    """
    h, w, c = flat_design_np.shape
    
    pa_x, pa_y, pa_w, pa_h = print_area['x'], print_area['y'], print_area['width'], print_area['height']
    mid_x = pa_x + pa_w / 2
    half_w = pa_w / 2
    
    # 50-degree horizontal wrap angle
    phi = 50.0 * np.pi / 180.0  
    sin_phi = np.sin(phi)
    V = 6.5  # Curve depth mapping
    
    # Pre-generate coordinates grid
    cols, rows = np.meshgrid(np.arange(w), np.arange(h))
    map_x = cols.astype(np.float32)
    map_y = rows.astype(np.float32)
    
    # Mask of the printable safe zone
    mask = (cols >= pa_x) & (cols <= pa_x + pa_w) & (rows >= pa_y) & (rows <= pa_y + pa_h)
    
    # Normalized horizontal coordinate in projected space [-1.0, 1.0]
    u_proj = (cols[mask] - mid_x) / half_w
    
    # Compute inverse cylindrical coordinate mapping
    sin_val = np.clip(u_proj * sin_phi, -0.99, 0.99)
    u_flat = np.arcsin(sin_val) / phi
    
    # Map back to horizontal flat design pixels
    src_x = mid_x + u_flat * half_w
    
    # Smile curvature Y offset for cylindrical ellipsis perspective
    dy = V * np.sqrt(1.0 - sin_val**2)
    src_y = rows[mask] - dy
    
    map_x[mask] = src_x.astype(np.float32)
    map_y[mask] = src_y.astype(np.float32)
    
    # Remap design pixels
    warped = cv2.remap(flat_design_np, map_x, map_y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    return warped

def apply_fabric_displacement(flat_design_np, template_gray):
    """
    Applies displacement mapping based on the folds of the fabric (T-shirt / Bag templates).
    Generates Sobel gradients from the template image to shift design pixels realistically.
    """
    h, w, c = flat_design_np.shape
    
    # Smooth the grayscale template image to extract folds
    blurred = cv2.GaussianBlur(template_gray, (15, 15), 0)
    
    # Compute Sobel gradients
    gx = cv2.Sobel(blurred, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(blurred, cv2.CV_32F, 0, 1, ksize=3)
    
    # Normalize gradients to pixel displacement range [-8, 8]
    gx = cv2.normalize(gx, None, -8, 8, cv2.NORM_MINMAX)
    gy = cv2.normalize(gy, None, -8, 8, cv2.NORM_MINMAX)
    
    # Generate mapping coordinate grid
    cols, rows = np.meshgrid(np.arange(w), np.arange(h))
    map_x = (cols + gx).astype(np.float32)
    map_y = (rows + gy).astype(np.float32)
    
    # Apply remapping
    warped = cv2.remap(flat_design_np, map_x, map_y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    return warped

def hex_to_rgb(hex_str):
    """Converts #RRGGBB string to (B, G, R) tuple for OpenCV."""
    hex_str = hex_str.lstrip('#')
    rgb = tuple(int(hex_str[i:i+2], 16) for i in (0, 2, 4))
    return (rgb[2], rgb[1], rgb[0]) # OpenCV uses BGR

def warp_and_blend_design(product_type, product_color_hex, elements, output_mockup_path, output_design_path):
    """
    Main Computer Vision orchestration pipeline.
    1. Draws custom elements (text & uploaded logos) onto a flat 500x500 design layer.
    2. Exports this flat design layer as a transparent PNG (isolated design layer).
    3. Applies product warping (cylindrical mapping for Mug, fabric wrinkles displacement for T-shirt/Bag).
    4. Extracts highlights and shadows from the template and blends them photorealistically.
    """
    canvas_size = 500
    
    # Create flat design canvas (RGBA transparent)
    flat_canvas = Image.new("RGBA", (canvas_size, canvas_size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(flat_canvas)
    
    # Draw elements onto canvas (matching positions)
    for el in elements:
        el_type = el.get('type')
        x = int(el.get('x', 0))
        y = int(el.get('y', 0))
        w = int(el.get('width', 0))
        h = int(el.get('height', 0))
        rotation = float(el.get('rotation', 0))
        
        if el_type == 'image' and el.get('imageUrl'):
            try:
                # Load image element (extract local path from URL if absolute)
                from urllib.parse import urlparse
                url_path = urlparse(el.get('imageUrl')).path
                img_relative_path = url_path.lstrip('/')
                img_absolute_path = os.path.join(settings.BASE_DIR, img_relative_path)
                
                if os.path.exists(img_absolute_path):
                    el_img = Image.open(img_absolute_path).convert("RGBA")
                    # Resize to match element scale
                    el_img = el_img.resize((w, h), Image.Resampling.LANCZOS)
                    
                    if rotation != 0:
                        el_img = el_img.rotate(-rotation, resample=Image.Resampling.BICUBIC, expand=True)
                        new_w, new_h = el_img.size
                        x = x - (new_w - w) // 2
                        y = y - (new_h - h) // 2
                    
                    flat_canvas.paste(el_img, (x, y), el_img)
            except Exception as e:
                print(f"Error drawing image element: {e}")
                
        elif el_type == 'text' and el.get('text'):
            try:
                text_str = el.get('text')
                font_size = int(el.get('fontSize', 24))
                font_color = el.get('fontColor', '#FFFFFF')
                font_family = el.get('fontFamily', 'Arial')
                
                font = get_best_font(font_family, font_size)
                
                temp_img = Image.new("RGBA", (1, 1), (0, 0, 0, 0))
                temp_draw = ImageDraw.Draw(temp_img)
                bbox = temp_draw.textbbox((0, 0), text_str, font=font)
                text_w = bbox[2] - bbox[0]
                text_h = bbox[3] - bbox[1]
                
                pad = 40
                txt_canvas = Image.new("RGBA", (text_w + pad, text_h + pad), (0, 0, 0, 0))
                txt_draw = ImageDraw.Draw(txt_canvas)
                txt_draw.text((pad // 2, pad // 2), text_str, font=font, fill=font_color)
                
                if rotation != 0:
                    txt_canvas = txt_canvas.rotate(-rotation, resample=Image.Resampling.BICUBIC, expand=True)
                
                final_txt_w, final_txt_h = txt_canvas.size
                text_x = x - (final_txt_w - w) // 2
                text_y = y - (final_txt_h - h) // 2
                
                flat_canvas.paste(txt_canvas, (text_x, text_y), txt_canvas)
            except Exception as e:
                print(f"Error drawing text element: {e}")

    # Save isolated transparent PNG layer
    flat_canvas.save(output_design_path, "PNG")
    
    # Convert flat canvas to numpy RGBA for OpenCV warp pipelines
    flat_design_np = np.array(flat_canvas)
    flat_design_np = cv2.cvtColor(flat_design_np, cv2.COLOR_RGBA2BGRA)
    
    # Load corresponding blank product template
    template_filename = f"{product_type.lower()}.png"
    template_path = os.path.join(settings.BASE_DIR, 'core', 'static', 'core', 'products', template_filename)
    
    if not os.path.exists(template_path):
        cv2.imwrite(output_mockup_path, flat_design_np)
        return
        
    template = cv2.imread(template_path, cv2.IMREAD_UNCHANGED) # RGBA template
    if template is None:
        cv2.imwrite(output_mockup_path, flat_design_np)
        return
        
    # Resize template to match canvas size
    template = cv2.resize(template, (canvas_size, canvas_size), interpolation=cv2.INTER_AREA)
    
    if len(template.shape) == 2:
        template = cv2.cvtColor(template, cv2.COLOR_GRAY2BGRA)
    elif template.shape[2] == 3:
        alpha_channel = np.ones((template.shape[0], template.shape[1]), dtype=template.dtype) * 255
        template = cv2.merge([template[:, :, 0], template[:, :, 1], template[:, :, 2], alpha_channel])
        
    template_h, template_w, _ = template.shape
    
    # ─── Warping Pipelines ──────────────────────────────────────────────────
    print_area_config = {
        'TSHIRT': {'x': 150, 'y': 120, 'width': 200, 'height': 250},
        'MUG': {'x': 120, 'y': 100, 'width': 260, 'height': 220},
        'MEDAL': {'x': 150, 'y': 230, 'width': 200, 'height': 200},
        'BAG': {'x': 130, 'y': 160, 'width': 240, 'height': 220},
    }
    
    pa = print_area_config.get(product_type, {'x': 150, 'y': 120, 'width': 200, 'height': 250})
    
    if product_type == 'MUG':
        warped_design = warp_mug_cylinder(flat_design_np, pa)
    elif product_type in ['TSHIRT', 'BAG']:
        template_gray = cv2.cvtColor(template[:, :, :3], cv2.COLOR_BGR2GRAY)
        warped_design = apply_fabric_displacement(flat_design_np, template_gray)
    else:
        warped_design = flat_design_np.copy()
        
    # ─── Advanced Compositing & Blending Shaders ────────────────────────────
    # 1. Colorize the product template base body
    template_bgr = template[:, :, :3]
    template_alpha = template[:, :, 3] / 255.0
    
    color_bgr = hex_to_rgb(product_color_hex)
    
    # Multiply body base shading by product color
    colored_body = np.zeros_like(template_bgr)
    for c in range(3):
        colored_body[:, :, c] = (template_bgr[:, :, c].astype(float) * (color_bgr[c] / 255.0)).astype(np.uint8)
        
    # 2. Strict Lighting Layer Isolation (Highlights + Shadows)
    # Convert BGR template to grayscale to capture pure luminosity
    gray_shading = cv2.cvtColor(template_bgr, cv2.COLOR_BGR2GRAY)
    
    # Shadow map: values < 200 indicate shadows/ambient occlusions (0.0 to 1.0)
    shadow_map = np.clip(gray_shading.astype(float) / 200.0, 0.0, 1.0)
    
    # Highlight map: values > 200 indicate bright glossy reflections
    highlight_map = np.clip((gray_shading.astype(float) - 200.0) / 55.0, 0.0, 1.0)
    
    # Adjust gloss intensity depending on material properties
    gloss_config = {
        'MUG': 0.55,      # High-gloss ceramic reflection
        'MEDAL': 0.80,    # Highly reflective metallic shine
        'TSHIRT': 0.12,   # Subtle matte fabric gloss
        'BAG': 0.10       # Minimal fabric reflection
    }
    gloss_factor = gloss_config.get(product_type, 0.3)
    
    # 3. Apply isolated lighting shaders ON TOP of the warped design elements
    design_bgr = warped_design[:, :, :3]
    design_alpha = warped_design[:, :, 3] / 255.0
    
    # Multiply shadows onto design to darken it realistically
    shaded_design = np.zeros_like(design_bgr)
    for c in range(3):
        shaded_design[:, :, c] = (design_bgr[:, :, c].astype(float) * shadow_map).astype(np.uint8)
        
    # Screen (or add) specular highlights directly on top of the print
    highlight_offset = highlight_map * (255.0 * gloss_factor)
    final_design_layer = np.zeros_like(shaded_design)
    for c in range(3):
        final_design_layer[:, :, c] = np.clip(
            shaded_design[:, :, c].astype(float) + highlight_offset, 
            0, 255
        ).astype(np.uint8)
        
    # 4. Add highlights to the colorized product body itself for maximum realism
    for c in range(3):
        colored_body[:, :, c] = np.clip(
            colored_body[:, :, c].astype(float) + highlight_offset, 
            0, 255
        ).astype(np.uint8)
        
    # 5. Composite colored product body with final shaded print layer
    final_bgr = np.zeros_like(template_bgr)
    design_alpha_3d = np.expand_dims(design_alpha, axis=2)
    
    final_bgr = (colored_body * (1.0 - design_alpha_3d) + final_design_layer * design_alpha_3d).astype(np.uint8)
    
    # Preserve original template transparency boundary
    final_alpha = (template_alpha * 255.0).astype(np.uint8)
    final_mockup = cv2.merge([final_bgr[:, :, 0], final_bgr[:, :, 1], final_bgr[:, :, 2], final_alpha])
    
    # Save photorealistic mockup PNG
    cv2.imwrite(output_mockup_path, final_mockup)
