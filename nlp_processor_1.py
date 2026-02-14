import re
import pandas as pd

# Common test name patterns from medical reports
TEST_PATTERNS = {
    'Hemoglobin': [r'(?i)h[ae]emoglobin', r'(?i)\bHb\b'],
    'Total Leucocyte Count': [r'(?i)total\s+leucocyte\s+count', r'(?i)\bTLC\b', r'(?i)WBC\s+count'],
    'RBC Count': [r'(?i)RBC\s+count', r'(?i)red\s+blood\s+cell\s+count'],
    'Platelet Count': [r'(?i)platelet\s+count', r'(?i)\bPLT\b'],
    'Neutrophils': [r'(?i)neutrophils?'],
    'Lymphocytes': [r'(?i)lymphocytes?'],
    'Eosinophils': [r'(?i)eosinophils?'],
    'Monocytes': [r'(?i)monocytes?'],
    'Basophils': [r'(?i)basophils?'],
    'MCV': [r'(?i)\bMCV\b', r'(?i)mean\s+corpuscular\s+volume'],
    'MCH': [r'(?i)\bMCH\b', r'(?i)mean\s+corpuscular\s+hemoglobin'],
    'MCHC': [r'(?i)\bMCHC\b'],
    'Hct': [r'(?i)\bHct\b', r'(?i)hematocrit'],
    'RDW': [r'(?i)\bRDW\b'],
    'PCT': [r'(?i)\bPCT\b'],
    'MPV': [r'(?i)\bMPV\b'],
    'PDW': [r'(?i)\bPDW\b'],
}

# Unit patterns
UNIT_PATTERNS = {
    'g/dL': r'g/dL',
    'cells/µL': r'cells?/[µu]L|/cumm',
    'million/µL': r'million/[µu]L|Mil/[µu]L',
    '%': r'%',
    'fL': r'\bfL\b',
    'pg': r'\bpg\b',
}

def clean_text(text):
    """Clean extracted text"""
    # Remove excessive whitespace
    text = re.sub(r'\s+', ' ', text)
    # Remove special characters that might interfere
    text = re.sub(r'[^\w\s\-\.\,\(\)\%\/\:]', '', text)
    return text.strip()

def extract_value_and_range(line):
    """Extract numerical value and range from a line"""
    # Pattern to match: value followed by range (e.g., "15  13-17" or "15 (13-17)")
    
    # Try to find all numbers
    numbers = re.findall(r'\d+\.?\d*', line)
    
    if len(numbers) < 3:
        return None, None, None
    
    # First number is likely the value
    value = numbers[0]
    
    # Look for range pattern (two consecutive numbers with dash/hyphen)
    range_match = re.search(r'(\d+\.?\d*)\s*[-–]\s*(\d+\.?\d*)', line)
    
    if range_match:
        min_range = range_match.group(1)
        max_range = range_match.group(2)
        return value, min_range, max_range
    
    # Alternative: next two numbers are range
    if len(numbers) >= 3:
        return numbers[0], numbers[1], numbers[2]
    
    return None, None, None

def extract_unit(line, test_name):
    """Extract unit from line"""
    # Common units based on test type
    common_units = {
        'Hemoglobin': 'g/dL',
        'Total Leucocyte Count': '/cumm',
        'RBC Count': 'million/µL',
        'Platelet Count': '/cumm',
        'Neutrophils': '%',
        'Lymphocytes': '%',
        'Eosinophils': '%',
        'Monocytes': '%',
        'Basophils': '%',
        'MCV': 'fL',
        'MCH': 'pg',
        'MCHC': 'g/dL',
        'Hct': '%',
    }
    
    # Try to find unit in line
    for unit_name, pattern in UNIT_PATTERNS.items():
        if re.search(pattern, line):
            return unit_name
    
    # Return default unit for test
    return common_units.get(test_name, '')

def extract_test_data(text):
    """Extract test names, values, and ranges from OCR text"""
    test_data = []
    
    # Clean text
    text = clean_text(text)
    
    # Split into lines
    lines = text.split('\n')
    
    # Also try splitting by common delimiters
    if len(lines) < 5:
        lines = re.split(r'[\n\r]+', text)
    
    print(f"📝 Processing {len(lines)} lines...")
    
    for line_idx, line in enumerate(lines):
        line = line.strip()
        if not line or len(line) < 5:
            continue
        
        # Check each test pattern
        for test_name, patterns in TEST_PATTERNS.items():
            for pattern in patterns:
                if re.search(pattern, line):
                    # Extract value and range
                    value, min_range, max_range = extract_value_and_range(line)
                    
                    if value and min_range and max_range:
                        try:
                            # Convert to float to validate
                            val_float = float(value)
                            min_float = float(min_range)
                            max_float = float(max_range)
                            
                            # Sanity check: range should be reasonable
                            if min_float >= max_float or min_float < 0:
                                continue
                            
                            # Extract unit
                            unit = extract_unit(line, test_name)
                            
                            test_data.append({
                                'test_name': test_name,
                                'value': val_float,
                                'unit': unit,
                                'normal_range': f"{min_range}-{max_range}",
                                'min_range': min_float,
                                'max_range': max_float
                            })
                            
                            print(f"✓ Extracted: {test_name} = {value} {unit} (Range: {min_range}-{max_range})")
                            break  # Found match, move to next line
                            
                        except ValueError:
                            continue
    
    # Remove duplicates (keep first occurrence)
    seen_tests = set()
    unique_data = []
    for item in test_data:
        if item['test_name'] not in seen_tests:
            seen_tests.add(item['test_name'])
            unique_data.append(item)
    
    print(f"✅ Successfully extracted {len(unique_data)} unique tests")
    return unique_data

def extract_test_data_advanced(text):
    """Advanced extraction using table structure detection"""
    # This is a more sophisticated approach that tries to detect table structure
    test_data = []
    
    lines = text.split('\n')
    
    # Try to identify header line
    header_idx = -1
    for idx, line in enumerate(lines):
        if re.search(r'(?i)test|parameter|investigation', line, re.IGNORECASE):
            header_idx = idx
            break
    
    # Process lines after header
    if header_idx >= 0:
        for line in lines[header_idx+1:]:
            # Use tabular extraction logic
            pass
    
    return test_data