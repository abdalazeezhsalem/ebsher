import os
import shutil
import tempfile
from django.test import TestCase
from django.conf import settings
from . import cv_engine

class CvEngineTests(TestCase):
    def setUp(self):
        # Create a temporary directory for test media files
        self.test_dir = tempfile.mkdtemp()
        
        # Create a dummy solid image for testing quality audits
        import numpy as np
        import cv2
        
        # 1. High-resolution sharp image
        self.sharp_path = os.path.join(self.test_dir, "sharp.png")
        # Draw a sharp checkerboard pattern to ensure high Laplacian variance (sharpness)
        checkerboard = np.zeros((600, 600), dtype=np.uint8)
        checkerboard[0:300, 0:300] = 255
        checkerboard[300:600, 300:600] = 255
        cv2.imwrite(self.sharp_path, checkerboard)
        
        # 2. Low-resolution blurry image
        self.blurry_path = os.path.join(self.test_dir, "blurry.png")
        small_img = np.zeros((150, 150), dtype=np.uint8)
        # Apply intense Gaussian blur to guarantee a very low sharpness score
        blurry_img = cv2.GaussianBlur(small_img, (15, 15), 0)
        cv2.imwrite(self.blurry_path, blurry_img)

    def tearDown(self):
        # Clean up temporary test files
        shutil.rmtree(self.test_dir)

    def test_audit_sharp_high_res_image(self):
        """
        audit_image_quality should return a valid status with no warnings for a sharp, high-resolution image.
        """
        results = cv_engine.audit_image_quality(self.sharp_path)
        self.assertTrue(results["valid"])
        self.assertEqual(results["width"], 600)
        self.assertEqual(results["height"], 600)
        self.assertGreaterEqual(results["sharpness"], 80.0)
        self.assertEqual(len(results["warnings"]), 0)

    def test_audit_blurry_low_res_image(self):
        """
        audit_image_quality should flag low resolution and low sharpness.
        """
        results = cv_engine.audit_image_quality(self.blurry_path)
        self.assertFalse(results["valid"])
        self.assertEqual(results["width"], 150)
        self.assertEqual(results["height"], 150)
        self.assertLess(results["sharpness"], 80.0)
        # Should contain warnings about low dimensions and blur
        self.assertTrue(any("أبعاد" in w or "ابعاد" in w or "DPI" in w or "بكسل" in w for w in results["warnings"]))
        self.assertTrue(any("ضباب" in w or "وضوح" in w or "Blurry" in w for w in results["warnings"]))

    def test_warp_and_blend_tshirt_and_mug(self):
        """
        warp_and_blend_design should successfully compose mock designs on shirt and mug bases without raising exceptions.
        """
        mockup_out = os.path.join(self.test_dir, "mockup_output.png")
        design_out = os.path.join(self.test_dir, "design_output.png")
        
        elements = [
            {
                "type": "text",
                "text": "Absher Print",
                "x": 150,
                "y": 150,
                "width": 200,
                "height": 50,
                "rotation": 15,
                "fontFamily": "Arial",
                "fontSize": 20,
                "fontColor": "#7C3AED"
            }
        ]
        
        # Test Mug (cylindrical warping)
        cv_engine.warp_and_blend_design(
            product_type="MUG",
            product_color_hex="#FFFFFF",
            elements=elements,
            output_mockup_path=mockup_out,
            output_design_path=design_out
        )
        self.assertTrue(os.path.exists(mockup_out))
        self.assertTrue(os.path.exists(design_out))
        
        # Test TSHIRT (fabric wrinkling displacement map)
        cv_engine.warp_and_blend_design(
            product_type="TSHIRT",
            product_color_hex="#FF5733",
            elements=elements,
            output_mockup_path=mockup_out,
            output_design_path=design_out
        )
        self.assertTrue(os.path.exists(mockup_out))
        self.assertTrue(os.path.exists(design_out))
