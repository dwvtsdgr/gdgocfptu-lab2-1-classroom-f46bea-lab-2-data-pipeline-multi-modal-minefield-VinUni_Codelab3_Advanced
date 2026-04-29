import re

# ==========================================
# ROLE 2: ETL/ELT BUILDER
# ==========================================
# Task: Clean the transcript text and extract key information.

def clean_transcript(file_path):
    # --- FILE READING (Handled for students) ---
    with open(file_path, 'r', encoding='utf-8') as f:
        text = f.read()
    # ------------------------------------------
    
    # Remove noise tokens
    noise_patterns = [r'\[Music\]', r'\[music\]', r'\[inaudible\]', r'\[Laughter\]', r'\[laughter\]']
    for pattern in noise_patterns:
        text = re.sub(pattern, '', text, flags=re.IGNORECASE)
    
    # Strip timestamps [00:00:00]
    text = re.sub(r'\[\d{2}:\d{2}:\d{2}\]', '', text)
    
    # Clean up extra whitespace
    text = re.sub(r'\s+', ' ', text).strip()
    
    # Extract Vietnamese price mentions
    detected_price_vnd = None
    vietnamese_numbers = {
        'năm trăm nghìn': 500000,
        'năm trăm ngàn': 500000,
        'một triệu': 1000000,
        'hai triệu': 2000000,
        'mười triệu': 10000000,
    }
    
    for vn_text, numeric_value in vietnamese_numbers.items():
        if vn_text in text.lower():
            detected_price_vnd = numeric_value
            break
    
    # Also check for explicit price mentions like "500,000 VND"
    price_match = re.search(r'(\d+[,\d]*)\s*(?:VND|vnd)', text)
    if price_match and detected_price_vnd is None:
        detected_price_vnd = int(price_match.group(1).replace(',', ''))
    
    return {
        "document_id": "transcript-001",
        "content": text,
        "source_type": "Transcript",
        "author": "Unknown",
        "timestamp": None,
        "source_metadata": {
            "detected_price_vnd": detected_price_vnd,
            "original_length": len(text)
        }
    }

