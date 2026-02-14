"""
Test script for Medical Report Analyzer - Check intermediate results
Usage: python test_pipeline.py <image_path>
"""

import sys
import os
from ocr_processor import process_image
from nlp_processor import extract_test_data
import json

def print_separator(title):
    """Print a nice separator"""
    print("\n" + "="*80)
    print(f"  {title}")
    print("="*80 + "\n")

def test_ocr(image_path):
    """Test OCR processing"""
    print_separator("STEP 1: OCR PROCESSING")
    
    if not os.path.exists(image_path):
        print(f"❌ Error: Image file not found: {image_path}")
        return None
    
    print(f"📸 Processing image: {image_path}")
    extracted_text = process_image(image_path)
    
    if not extracted_text:
        print("❌ Failed to extract text from image")
        return None
    
    print(f"\n✅ Successfully extracted {len(extracted_text)} characters")
    print("\n📄 EXTRACTED TEXT:")
    print("-" * 80)
    print(extracted_text)
    print("-" * 80)
    
    # Save to file for reference
    output_file = "ocr_output.txt"
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(extracted_text)
    print(f"\n💾 Full OCR output saved to: {output_file}")
    
    return extracted_text

def test_nlp(extracted_text):
    """Test NLP processing"""
    print_separator("STEP 2: NLP PROCESSING")
    
    if not extracted_text:
        print("❌ No text to process")
        return None
    
    print("🔍 Extracting test data from text...")
    test_data = extract_test_data(extracted_text)
    
    if not test_data:
        print("❌ No valid test data found in text")
        return None
    
    print(f"\n✅ Successfully extracted {len(test_data)} tests")
    print("\n📊 EXTRACTED TEST DATA:")
    print("-" * 80)
    
    for idx, test in enumerate(test_data, 1):
        print(f"\nTest #{idx}:")
        print(f"  Name:         {test['test_name']}")
        print(f"  Value:        {test['value']} {test['unit']}")
        print(f"  Normal Range: {test['normal_range']}")
        print(f"  Min:          {test['min_range']}")
        print(f"  Max:          {test['max_range']}")
    
    print("-" * 80)
    
    # Save to JSON file
    output_file = "nlp_output.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(test_data, f, indent=2)
    print(f"\n💾 Test data saved to: {output_file}")
    
    return test_data

def test_classification(test_data):
    """Test classification logic"""
    print_separator("STEP 3: CLASSIFICATION")
    
    if not test_data:
        print("❌ No test data to classify")
        return
    
    print("🎯 Running rule-based classification...\n")
    
    results = []
    for test in test_data:
        try:
            value = float(test['value'])
            min_val = float(test['min_range'])
            max_val = float(test['max_range'])
            
            if value < min_val:
                category = 'Low'
                status = '⬇️'
            elif value > max_val:
                category = 'High'
                status = '⬆️'
            else:
                category = 'Normal'
                status = '✅'
            
            result = {
                'test_name': test['test_name'],
                'value': test['value'],
                'unit': test['unit'],
                'range': test['normal_range'],
                'category': category
            }
            results.append(result)
            
            print(f"{status} {test['test_name']:30s} {test['value']:8.2f} {test['unit']:12s} "
                  f"[{test['normal_range']}] → {category}")
            
        except Exception as e:
            print(f"❌ Error classifying {test['test_name']}: {str(e)}")
            continue
    
    # Statistics
    print("\n" + "-" * 80)
    total = len(results)
    normal = sum(1 for r in results if r['category'] == 'Normal')
    abnormal = total - normal
    
    print(f"\n📈 STATISTICS:")
    print(f"  Total Tests:     {total}")
    print(f"  Normal:          {normal} ({normal/total*100:.1f}%)")
    print(f"  Abnormal:        {abnormal} ({abnormal/total*100:.1f}%)")
    
    # Save results
    output_file = "classification_output.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump({
            'results': results,
            'statistics': {
                'total': total,
                'normal': normal,
                'abnormal': abnormal
            }
        }, f, indent=2)
    print(f"\n💾 Classification results saved to: {output_file}")

def main():
    """Main test function"""
    print("\n🧪 Medical Report Analyzer - Pipeline Testing Tool")
    print("=" * 80)
    
    # Check command line arguments
    if len(sys.argv) != 2:
        print("\nUsage: python test_pipeline.py <image_path>")
        print("\nExample:")
        print("  python test_pipeline.py uploads/blood_report.jpg")
        sys.exit(1)
    
    image_path = sys.argv[1]
    
    # Step 1: Test OCR
    extracted_text = test_ocr(image_path)
    if not extracted_text:
        print("\n❌ Pipeline stopped: OCR failed")
        sys.exit(1)
    
    # Step 2: Test NLP
    test_data = test_nlp(extracted_text)
    if not test_data:
        print("\n❌ Pipeline stopped: NLP extraction failed")
        sys.exit(1)
    
    # Step 3: Test Classification
    test_classification(test_data)
    
    print_separator("PIPELINE TEST COMPLETED")
    print("✅ All steps completed successfully!")
    print("\nGenerated files:")
    print("  - ocr_output.txt           (Raw OCR text)")
    print("  - nlp_output.json          (Extracted test data)")
    print("  - classification_output.json (Classification results)")
    print("\n")

if __name__ == "__main__":
    main()