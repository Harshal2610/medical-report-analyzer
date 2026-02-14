"""
Standalone test script to debug OCR and NLP extraction
Usage: python test_image3.py path/to/image3.png
"""

import sys
from ocr_processor import process_image
from nlp_processor import extract_test_data

def test_image(image_path):
    print("="*80)
    print("🔬 MEDICAL REPORT ANALYZER - DEBUG MODE")
    print("="*80)
    
    print(f"\n📁 Testing image: {image_path}\n")
    
    # Step 1: OCR
    print("🔸 STEP 1: OCR EXTRACTION")
    print("-"*80)
    extracted_text = process_image(image_path)
    
    if not extracted_text:
        print("❌ OCR failed to extract any text!")
        return
    
    print(f"\n✅ Extracted {len(extracted_text)} characters")
    print("\n📝 Full extracted text:")
    print("-"*80)
    print(extracted_text)
    print("-"*80)
    
    # Step 2: NLP
    print("\n🔸 STEP 2: NLP PROCESSING")
    print("-"*80)
    test_data = extract_test_data(extracted_text)
    
    print(f"\n📊 RESULTS:")
    print("-"*80)
    
    if not test_data:
        print("❌ NO TESTS EXTRACTED!")
        print("\n🔍 Troubleshooting:")
        print("   1. Check if test names in the image match patterns in TEST_PATTERNS")
        print("   2. Check if values and ranges are on the same line")
        print("   3. Look for the pattern: TestName | Value | Unit | Range")
        print("\n   Try manually searching for patterns in the extracted text above.")
    else:
        print(f"✅ Successfully extracted {len(test_data)} tests:\n")
        for i, test in enumerate(test_data, 1):
            print(f"{i}. {test['test_name']}")
            print(f"   Value: {test['value']} {test['unit']}")
            print(f"   Range: {test['normal_range']} (min: {test['min_range']}, max: {test['max_range']})")
            print()
    
    print("="*80)
    
    return test_data

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python test_image3.py <path_to_image>")
        print("Example: python test_image3.py uploads/image3.png")
        sys.exit(1)
    
    image_path = sys.argv[1]
    test_image(image_path)