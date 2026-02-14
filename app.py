from flask import Flask, request, jsonify
from flask_cors import CORS
import os
from werkzeug.utils import secure_filename
from ocr_processor import process_image
from nlp_processor import extract_test_data
import pickle
import pandas as pd

app = Flask(__name__)

# Updated CORS configuration for React frontend
CORS(app, resources={
    r"/api/*": {
        "origins": ["http://localhost:3000", "http://127.0.0.1:3000"],
        "methods": ["GET", "POST", "OPTIONS"],
        "allow_headers": ["Content-Type"],
        "supports_credentials": True
    }
})

UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max

# Load trained model
try:
    with open('models/xgboost_model.pkl', 'rb') as f:
        model = pickle.load(f)
    with open('models/label_encoder.pkl', 'rb') as f:
        label_encoder = pickle.load(f)
    with open('models/test_encoder.pkl', 'rb') as f:
        test_encoder = pickle.load(f)
    print("✅ Model loaded successfully")
except Exception as e:
    model = None
    label_encoder = None
    test_encoder = None
    print(f"⚠️ Model not found: {str(e)}. Using rule-based classification.")

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def get_interpretation(test_name, value, normal_range, category):
    """Get interpretation based on category"""
    
    # Special interpretations for specific tests
    special_interpretations = {
        'Hemoglobin': {
            'Low': {
                'explanation': 'Low hemoglobin suggests anemia, blood loss, or nutritional deficiency.',
                'recommendation': 'Consult your physician for evaluation. May need iron supplementation or further testing.'
            },
            'High': {
                'explanation': 'High hemoglobin may indicate dehydration, high altitude adaptation, or rarely polycythemia.',
                'recommendation': 'Consult your physician for follow-up and possible treatment.'
            }
        },
        'Total Leucocyte Count': {
            'Low': {
                'explanation': 'Low WBC count may indicate immune suppression or bone marrow disorder increasing infection risk.',
                'recommendation': 'Consult your physician for evaluation. Avoid exposure to infections.'
            },
            'High': {
                'explanation': 'High WBC usually suggests infection, inflammation, or response to stress/medication.',
                'recommendation': 'Consult your physician for follow-up and possible treatment.'
            }
        }
    }
    
    # Check for special interpretation
    if test_name in special_interpretations and category in special_interpretations[test_name]:
        return special_interpretations[test_name][category]
    
    # Default interpretations
    interpretations = {
        'Normal': {
            'explanation': f'{test_name} within expected range.',
            'recommendation': 'No action needed; maintain healthy lifestyle.'
        },
        'Low': {
            'explanation': f'Low {test_name} may indicate decreased function, deficiency, or an underlying condition.',
            'recommendation': 'Consult your physician for evaluation.'
        },
        'High': {
            'explanation': f'High {test_name} may indicate increased activity, overload, inflammation, or disease.',
            'recommendation': 'Consult your physician for follow-up and possible treatment.'
        }
    }
    return interpretations.get(category, interpretations['Normal'])

def classify_with_model(test_name, value, min_range, max_range):
    """Classify using trained model"""
    try:
        # Encode test name
        test_encoded = test_encoder.transform([test_name])[0]
        
        # Prepare features (numerical only)
        features = pd.DataFrame({
            'Test_Encoded': [test_encoded],
            'Value': [float(value)],
            'Min_Range': [float(min_range)],
            'Max_Range': [float(max_range)]
        })
        
        # Make prediction
        prediction = model.predict(features)[0]
        category = label_encoder.inverse_transform([prediction])[0]
        
        return category
    except Exception as e:
        print(f"Model prediction error: {str(e)}")
        return None

def classify_rule_based(value, min_range, max_range):
    """Rule-based classification fallback"""
    try:
        value = float(value)
        min_val = float(min_range)
        max_val = float(max_range)
        
        if value < min_val:
            return 'Low'
        elif value > max_val:
            return 'High'
        else:
            return 'Normal'
    except:
        return 'Normal'

@app.route('/api/analyze', methods=['POST'])
def analyze_report():
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file uploaded'}), 400
        
        file = request.files['file']
        
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': 'Invalid file type. Use PNG, JPG, or JPEG'}), 400
        
        # Save uploaded file
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        print(f"\n{'='*60}")
        print(f"📄 Processing file: {filename}")
        print(f"{'='*60}")
        
        # Step 1: OCR Processing
        print("\n🔸 STEP 1: OCR Processing...")
        extracted_text = process_image(filepath)
        
        if not extracted_text:
            os.remove(filepath)
            return jsonify({'error': 'Failed to extract text from image'}), 400
        
        print(f"\n📝 Extracted text preview (first 500 chars):")
        print("-" * 60)
        print(extracted_text[:500])
        print("-" * 60)
        
        # Step 2: NLP Processing
        print("\n🔸 STEP 2: NLP Processing...")
        test_data = extract_test_data(extracted_text)
        
        print(f"\n📊 Extraction Results:")
        print(f"   - Tests found: {len(test_data)}")
        
        if test_data:
            print(f"\n   Extracted tests:")
            for i, test in enumerate(test_data, 1):
                print(f"   {i}. {test['test_name']}: {test['value']} {test['unit']} (Range: {test['normal_range']})")
        else:
            print("   ⚠️ No tests extracted!")
            print("\n   Debugging info:")
            print("   - Check if test names match patterns in nlp_processor.py")
            print("   - Check if values and ranges are being parsed correctly")
            print(f"\n   Full extracted text:\n{extracted_text}")
        
        if not test_data:
            os.remove(filepath)
            return jsonify({
                'error': 'No valid test data found in report',
                'debug_info': {
                    'extracted_text': extracted_text[:1000],
                    'message': 'The OCR extracted text, but no test patterns were matched. Check the nlp_processor.py patterns.'
                }
            }), 400
        
        # Step 3: Classification
        print("\n🔸 STEP 3: Classification...")
        results = []
        
        for test in test_data:
            try:
                # Try model prediction first
                category = None
                if model and label_encoder and test_encoder:
                    try:
                        category = classify_with_model(
                            test['test_name'],
                            test['value'],
                            test['min_range'],
                            test['max_range']
                        )
                    except Exception as e:
                        print(f"   ⚠️ Model failed for {test['test_name']}: {str(e)}")
                
                # Fallback to rule-based if model fails
                if category is None:
                    category = classify_rule_based(
                        test['value'],
                        test['min_range'],
                        test['max_range']
                    )
                    print(f"   ℹ️ Used rule-based for {test['test_name']}")
                
                interpretation = get_interpretation(
                    test['test_name'],
                    test['value'],
                    test['normal_range'],
                    category
                )
                
                results.append({
                    'test_name': test['test_name'],
                    'value': test['value'],
                    'unit': test['unit'],
                    'normal_range': test['normal_range'],
                    'category': category,
                    'explanation': interpretation['explanation'],
                    'recommendation': interpretation['recommendation']
                })
                
                print(f"   ✓ {test['test_name']}: {test['value']} → {category}")
                
            except Exception as e:
                print(f"   ❌ Error processing {test.get('test_name', 'unknown')}: {str(e)}")
                continue
        
        # Clean up
        os.remove(filepath)
        
        if not results:
            return jsonify({'error': 'Could not analyze any test results'}), 400
        
        # Calculate statistics
        total_tests = len(results)
        normal_count = sum(1 for r in results if r['category'] == 'Normal')
        abnormal_count = total_tests - normal_count
        
        print(f"\n✅ Analysis complete!")
        print(f"   Total tests: {total_tests}")
        print(f"   Normal: {normal_count}")
        print(f"   Abnormal: {abnormal_count}")
        print(f"{'='*60}\n")
        
        return jsonify({
            'success': True,
            'results': results,
            'statistics': {
                'total_tests': total_tests,
                'normal': normal_count,
                'abnormal': abnormal_count
            },
            'extracted_text': extracted_text[:500]
        })
        
    except Exception as e:
        print(f"\n❌ FATAL ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': f'Server error: {str(e)}'}), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({
        'status': 'healthy',
        'model_loaded': model is not None
    })

if __name__ == '__main__':
    print("🚀 Starting Medical Report Analyzer API...")
    print("🌐 Server running on http://localhost:5001")
    print("⚠️  Make sure Tesseract OCR is installed on your system")
    if model is None:
        print("⚠️  Using rule-based classification (model not loaded)")
    print("\n" + "="*60)
    print("Ready to receive requests!")
    print("="*60 + "\n")
    app.run(debug=True, host='0.0.0.0', port=5001)