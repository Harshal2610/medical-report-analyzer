import re
import pandas as pd

# Enhanced test name patterns
TEST_PATTERNS = {
    'Hemoglobin': [
        r'(?i)h[ae]?emoglobin',
        r'(?i)\bHb\b',
        r'(?i)HEMOGLOBIN'
    ],
    'Total Leucocyte Count': [
        r'(?i)total\s+leucocyte\s+count',
        r'(?i)\bTLC\b',
        r'(?i)WBC',
        r'(?i)TOTAL\s+LEUCOCYTE'
    ],
    'RBC Count': [
        r'(?i)RBC\s+count',
        r'(?i)red\s+blood\s+cell',
        r'(?i)TOTAL\s+RBC'
    ],
    'Platelet Count': [
        r'(?i)platelet\s+count',
        r'(?i)\bPLT\b',
        r'(?i)PLATELET'
    ],
    'Neutrophils': [r'(?i)neutrophils?', r'(?i)NEUTROPHIL'],
    'Lymphocytes': [r'(?i)lymphocytes?', r'(?i)LYMPHOCYTE'],
    'Eosinophils': [r'(?i)eosinophils?', r'(?i)EOSINOPHIL'],
    'Monocytes': [r'(?i)monocytes?', r'(?i)MONOCYTE'],
    'Basophils': [r'(?i)basophils?', r'(?i)BASOPHIL'],
    'MCV': [
        r'(?i)\bMCV\b',
        r'(?i)mean\s+corpuscular\s+volume',
        r'(?i)MEAN\s+CORPUSCULAR\s+VOLUME'
    ],
    'MCH': [
        r'(?i)\bMCH\b(?!\s*C)',
        r'(?i)mean\s+cell\s+h[ae]?emoglobin\b(?!\s+conc)',
        r'(?i)MEAN\s+CELL\s+H[AE]?EMOGLOBIN\b(?!\s+CONC)'
    ],
    'MCHC': [
        r'(?i)\bMCHC\b',
        r'(?i)mean\s+cell\s+h[ae]?emoglobin\s+conc',
        r'(?i)MEAN\s+CELL\s+H[AE]?EMOGLOBIN\s+CONC'
    ],
    'Hct': [
        r'(?i)\bHCT\b',
        r'(?i)h[ae]?matocrit',
        r'(?i)H[AE]?MATOCRIT'
    ],
    'RDW': [
        r'(?i)\bRDW\b',
        r'(?i)RED\s+CELL\s+DISTRIBUTION'
    ],
    'PCT': [r'(?i)\bPCT\b', r'(?i)P\.C\.V', r'(?i)HAMATOCRIT'],
    'MPV': [r'(?i)\bMPV\b'],
    'PDW': [r'(?i)\bPDW\b'],
}

UNIT_PATTERNS = {
    'g/dL': r'g[/\s]*d[lL]|gm/dl',
    '/cumm': r'/cumm|/cu\.?mm|cumm',
    'million/µL': r'million[s/\s]*(?:cumm|cmm|/cmm)',
    '%': r'%',
    'fL': r'\bf[lL]\b',
    'pg': r'\bpg\b|Pg',
}

def clean_text(text):
    """Clean extracted text"""
    text = re.sub(r'[ \t]+', ' ', text)
    return text.strip()

def extract_value_and_range_single_line(line):
    """Extract from single line format: TestName Value Unit Range"""
    # Pattern: number(s) followed by range (e.g., "15  13-17" or "5.1  4.5-5.5")
    range_pattern = r'(\d+(?:\.\d+)?)\s*[-–—]\s*(\d+(?:\.\d+)?)'
    range_matches = list(re.finditer(range_pattern, line))
    
    if not range_matches:
        return None, None, None
    
    last_range = range_matches[-1]
    min_range = last_range.group(1)
    max_range = last_range.group(2)
    
    # Get value before range
    range_start_pos = last_range.start()
    line_before_range = line[:range_start_pos]
    values_before_range = re.findall(r'\d+(?:\.\d+)?', line_before_range)
    
    if not values_before_range:
        return None, None, None
    
    value = values_before_range[-1]
    return value, min_range, max_range

def extract_from_table_format(lines, start_idx):
    """
    Extract from table format where data spans multiple lines:
    TEST          VALUE  UNIT    REFERENCE
    Hemoglobin    15     g/dl    13-17
    """
    # Try to find value and range in next few lines
    test_line = lines[start_idx]
    
    # Look ahead up to 3 lines
    for offset in range(4):
        if start_idx + offset >= len(lines):
            break
        
        check_line = lines[start_idx + offset]
        
        # Look for a range pattern
        range_pattern = r'(\d+(?:\.\d+)?)\s*[-–—]\s*(\d+(?:\.\d+)?)'
        range_match = re.search(range_pattern, check_line)
        
        if range_match:
            min_range = range_match.group(1)
            max_range = range_match.group(2)
            
            # Find value - look for numbers in current and previous lines
            all_numbers = []
            for back_offset in range(offset + 1):
                line_to_check = lines[start_idx + back_offset]
                nums = re.findall(r'\b(\d+(?:\.\d+)?)\b', line_to_check)
                all_numbers.extend(nums)
            
            # Remove the range numbers
            all_numbers = [n for n in all_numbers if n != min_range and n != max_range]
            
            if all_numbers:
                # Take the last number before the range
                value = all_numbers[-1]
                return value, min_range, max_range
    
    return None, None, None

def extract_unit(line, test_name):
    """Extract unit from line"""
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
        'RDW': '%',
        'PCT': '%',
        'MPV': 'fL',
        'PDW': '%',
    }
    
    # Try to find unit in line
    for unit_name, pattern in UNIT_PATTERNS.items():
        if re.search(pattern, line, re.IGNORECASE):
            return unit_name
    
    return common_units.get(test_name, '')

def extract_test_data(text):
    """Extract test names, values, and ranges from OCR text"""
    test_data = []
    text = clean_text(text)
    lines = [line.strip() for line in text.split('\n') if line.strip()]
    
    print(f"🔍 Processing {len(lines)} lines...")
    
    processed_tests = set()
    
    for line_idx, line in enumerate(lines):
        if len(line) < 3:
            continue
        
        # Check each test pattern
        for test_name, patterns in TEST_PATTERNS.items():
            if test_name in processed_tests:
                continue
                
            matched = False
            for pattern in patterns:
                match = re.search(pattern, line)
                if match:
                    matched = True
                    print(f"   🎯 Found '{test_name}' in line {line_idx}: {line[:80]}")
                    
                    # Try single-line extraction first
                    value, min_range, max_range = extract_value_and_range_single_line(line)
                    
                    # If failed, try multi-line table format
                    if not all([value, min_range, max_range]):
                        print(f"      Trying multi-line extraction...")
                        value, min_range, max_range = extract_from_table_format(lines, line_idx)
                    
                    if value and min_range and max_range:
                        try:
                            val_float = float(value)
                            min_float = float(min_range)
                            max_float = float(max_range)
                            
                            # Sanity checks
                            if min_float >= max_float or min_float < 0:
                                print(f"      ❌ Invalid range: {min_float}-{max_float}")
                                continue
                            
                            # Reasonable deviation check
                            if val_float > max_float * 20:
                                print(f"      ⚠️  Value {val_float} too high for range {min_float}-{max_float}")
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
                            
                            processed_tests.add(test_name)
                            print(f"      ✓ Extracted: {test_name} = {value} {unit} (Range: {min_range}-{max_range})")
                            break
                            
                        except ValueError as e:
                            print(f"      ⚠️  Value error: {e}")
                            continue
                    else:
                        print(f"      ⚠️  Could not extract values")
                    
                    break
            
            if matched:
                break
    
    print(f"✅ Successfully extracted {len(test_data)} unique tests")
    return test_data