import pytesseract
from PIL import Image
import cv2
import numpy as np
import os

# Configure Tesseract path if needed

def preprocess_image_method1(img):
    """Method 1: Grayscale + Adaptive Threshold"""
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    
    # Apply adaptive thresholding
    binary = cv2.adaptiveThreshold(
        gray, 255, 
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
        cv2.THRESH_BINARY, 
        11, 2
    )
    
    return binary

def preprocess_image_method2(img):
    """Method 2: Grayscale + Otsu's Threshold"""
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    
    # Apply Gaussian blur to reduce noise
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    
    # Apply Otsu's thresholding
    _, binary = cv2.threshold(
        blurred, 0, 255, 
        cv2.THRESH_BINARY + cv2.THRESH_OTSU
    )
    
    return binary

def preprocess_image_method3(img):
    """Method 3: Enhanced with morphology"""
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    
    # Increase contrast using CLAHE
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
    enhanced = clahe.apply(gray)
    
    # Denoise
    denoised = cv2.fastNlMeansDenoising(enhanced, None, 10, 7, 21)
    
    # Apply threshold
    _, binary = cv2.threshold(
        denoised, 0, 255, 
        cv2.THRESH_BINARY + cv2.THRESH_OTSU
    )
    
    # Morphological operations to clean up
    kernel = np.ones((1, 1), np.uint8)
    binary = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel)
    
    return binary

def preprocess_image_method4(img):
    """Method 4: High DPI scaling"""
    # Scale up image for better OCR
    scale_factor = 2
    width = int(img.shape[1] * scale_factor)
    height = int(img.shape[0] * scale_factor)
    scaled = cv2.resize(img, (width, height), interpolation=cv2.INTER_CUBIC)
    
    gray = cv2.cvtColor(scaled, cv2.COLOR_BGR2GRAY)
    
    # Sharpen
    kernel = np.array([[-1,-1,-1], 
                       [-1, 9,-1], 
                       [-1,-1,-1]])
    sharpened = cv2.filter2D(gray, -1, kernel)
    
    # Apply threshold
    _, binary = cv2.threshold(
        sharpened, 0, 255, 
        cv2.THRESH_BINARY + cv2.THRESH_OTSU
    )
    
    return binary

def save_debug_image(img, filename):
    """Save preprocessed image for debugging"""
    debug_dir = 'debug_images'
    os.makedirs(debug_dir, exist_ok=True)
    path = os.path.join(debug_dir, filename)
    cv2.imwrite(path, img)
    return path

def process_image(image_path):
    """Extract text from image using multiple OCR strategies"""
    try:
        # Read image
        img = cv2.imread(image_path)
        
        if img is None:
            print(f"❌ Failed to read image: {image_path}")
            return None
        
        print(f"📊 Original image size: {img.shape[1]}x{img.shape[0]}")
        
        # Try multiple preprocessing methods
        methods = [
            ("Original (no preprocessing)", img),
            ("Method 1: Adaptive Threshold", preprocess_image_method1(img.copy())),
            ("Method 2: Otsu's Threshold", preprocess_image_method2(img.copy())),
            ("Method 3: Enhanced + Morphology", preprocess_image_method3(img.copy())),
            ("Method 4: Scaled + Sharpened", preprocess_image_method4(img.copy())),
        ]
        
        best_text = ""
        best_method = ""
        max_length = 0
        
        for method_name, processed_img in methods:
            print(f"\n🔧 Trying {method_name}...")
            
            # Save debug image
            debug_path = save_debug_image(processed_img, f"{method_name.replace(' ', '_').replace(':', '')}.png")
            
            # Try different PSM modes
            psm_modes = [
                (6, "Uniform block of text"),
                (4, "Single column"),
                (3, "Fully automatic"),
            ]
            
            for psm, psm_desc in psm_modes:
                try:
                    # Convert to PIL Image if needed
                    if len(processed_img.shape) == 2:  # Grayscale
                        pil_img = Image.fromarray(processed_img)
                    else:  # Color
                        pil_img = Image.fromarray(cv2.cvtColor(processed_img, cv2.COLOR_BGR2RGB))
                    
                    # Perform OCR with specific config
                    custom_config = f'--oem 3 --psm {psm}'
                    text = pytesseract.image_to_string(pil_img, config=custom_config)
                    
                    text_length = len(text.strip())
                    
                    if text_length > max_length:
                        max_length = text_length
                        best_text = text
                        best_method = f"{method_name} (PSM {psm}: {psm_desc})"
                    
                    print(f"   PSM {psm} ({psm_desc}): {text_length} chars")
                    
                except Exception as e:
                    print(f"   ⚠️ PSM {psm} failed: {str(e)}")
                    continue
        
        if best_text.strip():
            print(f"\n✅ Best result: {best_method}")
            print(f"✅ Extracted {len(best_text)} characters")
            print(f"📄 Sample: {best_text[:200]}...")
            print(f"\n💡 Debug images saved to 'debug_images/' folder")
            return best_text
        else:
            print("❌ No text extracted from image")
            return None
        
    except Exception as e:
        print(f"❌ OCR Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return None

def extract_text_with_positions(image_path):
    """Extract text with position information (advanced feature)"""
    try:
        img = cv2.imread(image_path)
        processed_img = preprocess_image_method3(img)
        pil_img = Image.fromarray(processed_img)
        
        # Get detailed OCR data
        data = pytesseract.image_to_data(pil_img, output_type=pytesseract.Output.DICT)
        
        return data
        
    except Exception as e:
        print(f"❌ Position extraction error: {str(e)}")
        return None