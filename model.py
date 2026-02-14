import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from xgboost import XGBClassifier
from sklearn.metrics import classification_report, accuracy_score, confusion_matrix
import pickle
import os

# Create necessary directories
os.makedirs('models', exist_ok=True)
os.makedirs('data', exist_ok=True)

def prepare_training_data(csv_path='data/reference_data.csv'):
    """
    Prepare training data from the provided CSV
    Expected columns: Test Name, Unit, Category, Normal Range, Explanation, Recommendation
    """
    print("📊 Loading training data...")
    
    try:
        df = pd.read_csv(csv_path)
        print(f"✅ Loaded {len(df)} records")
        print(f"Columns: {df.columns.tolist()}")
        
        # Parse normal range to extract min and max values
        def parse_range(range_str):
            """Parse range string like '13-17' or '4.2–5.9 (M), 3.8–5.2 (F)'"""
            try:
                # Handle gender-specific ranges - use first range
                if '(' in str(range_str):
                    range_str = str(range_str).split('(')[0].strip()
                
                # Handle different separators
                range_str = str(range_str).replace('–', '-').replace('—', '-')
                
                # Extract numbers
                if '-' in range_str:
                    parts = range_str.split('-')
                    min_val = float(parts[0].strip())
                    max_val = float(parts[1].strip())
                    return min_val, max_val
                elif '<' in range_str:
                    # Handle cases like '<5'
                    val = float(range_str.replace('<', '').strip())
                    return 0, val
                elif '>' in range_str:
                    # Handle cases like '>15'
                    val = float(range_str.replace('>', '').strip())
                    return val, val * 2
                else:
                    # Single value
                    val = float(range_str)
                    return val * 0.8, val * 1.2
            except:
                return np.nan, np.nan
        
        # Parse normal ranges
        df[['Min_Range', 'Max_Range']] = df['Normal Range'].apply(
            lambda x: pd.Series(parse_range(x))
        )
        
        # Drop rows with invalid ranges
        df = df.dropna(subset=['Min_Range', 'Max_Range'])
        
        # Create synthetic values for training
        # For 'Normal' category: generate values within range
        # For 'Low' category: generate values below range
        # For 'High' category: generate values above range
        
        synthetic_data = []
        
        for _, row in df.iterrows():
            test_name = row['Test Name']
            category = row['Category']
            min_range = row['Min_Range']
            max_range = row['Max_Range']
            
            # Generate multiple samples per test
            num_samples = 5
            
            for _ in range(num_samples):
                if category == 'Normal':
                    # Value within range
                    value = np.random.uniform(min_range, max_range)
                elif category == 'Low':
                    # Value below range (50-99% of min)
                    value = np.random.uniform(min_range * 0.5, min_range * 0.99)
                elif category == 'High':
                    # Value above range (101-150% of max)
                    value = np.random.uniform(max_range * 1.01, max_range * 1.5)
                else:
                    continue
                
                synthetic_data.append({
                    'Test Name': test_name,
                    'Value': value,
                    'Min_Range': min_range,
                    'Max_Range': max_range,
                    'Category': category
                })
        
        # Create synthetic dataset
        synthetic_df = pd.DataFrame(synthetic_data)
        
        print(f"✅ Created {len(synthetic_df)} synthetic training samples")
        print(f"Category distribution:\n{synthetic_df['Category'].value_counts()}")
        
        return synthetic_df
        
    except FileNotFoundError:
        print(f"❌ Training data file not found: {csv_path}")
        print("Creating sample training data...")
        return create_sample_data()

def create_sample_data():
    """Create sample training data if CSV is not available"""
    samples = []
    
    # Sample test ranges
    tests = {
        'Hemoglobin': {'min': 13.5, 'max': 17.5, 'unit': 'g/dL'},
        'Total Leucocyte Count': {'min': 4000, 'max': 11000, 'unit': '/cumm'},
        'RBC Count': {'min': 4.2, 'max': 5.9, 'unit': 'million/µL'},
        'Platelet Count': {'min': 150000, 'max': 450000, 'unit': '/cumm'},
        'Neutrophils': {'min': 40, 'max': 70, 'unit': '%'},
        'Lymphocytes': {'min': 20, 'max': 40, 'unit': '%'},
        'MCV': {'min': 80, 'max': 100, 'unit': 'fL'},
        'MCH': {'min': 27, 'max': 33, 'unit': 'pg'},
    }
    
    for test_name, ranges in tests.items():
        min_r = ranges['min']
        max_r = ranges['max']
        
        # Generate samples for each category
        for _ in range(20):
            # Normal
            samples.append({
                'Test Name': test_name,
                'Value': np.random.uniform(min_r, max_r),
                'Min_Range': min_r,
                'Max_Range': max_r,
                'Category': 'Normal'
            })
            
            # Low
            samples.append({
                'Test Name': test_name,
                'Value': np.random.uniform(min_r * 0.5, min_r * 0.99),
                'Min_Range': min_r,
                'Max_Range': max_r,
                'Category': 'Low'
            })
            
            # High
            samples.append({
                'Test Name': test_name,
                'Value': np.random.uniform(max_r * 1.01, max_r * 1.5),
                'Min_Range': min_r,
                'Max_Range': max_r,
                'Category': 'High'
            })
    
    df = pd.DataFrame(samples)
    print(f"✅ Created {len(df)} sample records")
    return df

def train_model(df):
    """Train XGBoost model"""
    print("\n🤖 Training XGBoost model...")
    
    # Prepare features and target
    # We'll use: Test Name (encoded), Value, Min_Range, Max_Range
    # Target: Category
    
    # Encode test names
    le_test = LabelEncoder()
    df['Test_Encoded'] = le_test.fit_transform(df['Test Name'])
    
    # Prepare feature matrix
    X = df[['Test_Encoded', 'Value', 'Min_Range', 'Max_Range']]
    
    # Encode target
    le_category = LabelEncoder()
    y = le_category.fit_transform(df['Category'])
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    print(f"Training set: {len(X_train)} samples")
    print(f"Test set: {len(X_test)} samples")
    
    # Train XGBoost model
    model = XGBClassifier(
        n_estimators=100,
        max_depth=5,
        learning_rate=0.1,
        random_state=42,
        eval_metric='mlogloss'
    )
    
    print("Training in progress...")
    model.fit(X_train, y_train)
    
    # Evaluate
    y_pred = model.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    
    print(f"\n✅ Model trained successfully!")
    print(f"Accuracy: {accuracy:.2%}")
    
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred, target_names=le_category.classes_))
    
    print("\nConfusion Matrix:")
    print(confusion_matrix(y_test, y_pred))
    
    # Save model and encoders
    with open('models/xgboost_model.pkl', 'wb') as f:
        pickle.dump(model, f)
    
    with open('models/label_encoder.pkl', 'wb') as f:
        pickle.dump(le_category, f)
    
    with open('models/test_encoder.pkl', 'wb') as f:
        pickle.dump(le_test, f)
    
    print("\n💾 Model saved to 'models/' directory")
    
    return model, le_category, le_test

def main():
    """Main training pipeline"""
    print("=" * 60)
    print("🏥 Medical Report Analyzer - Model Training")
    print("=" * 60)
    
    # Check if reference data exists
    csv_path = 'data/reference_data.csv'
    
    if not os.path.exists(csv_path):
        print(f"⚠️ Reference data not found at {csv_path}")
        print("Creating sample training data...")
        df = create_sample_data()
    else:
        df = prepare_training_data(csv_path)
    
    # Train model
    model, label_encoder, test_encoder = train_model(df)
    
    print("\n" + "=" * 60)
    print("✅ Training complete!")
    print("You can now run the Flask API with: python app.py")
    print("=" * 60)

if __name__ == '__main__':
    main()