import pandas as pd
import re
from datetime import datetime

# ==========================================
# ROLE 2: ETL/ELT BUILDER
# ==========================================
# Task: Process sales records, handling type traps and duplicates.

def process_sales_csv(file_path):
    # --- FILE READING (Handled for students) ---
    df = pd.read_csv(file_path)
    # ------------------------------------------
    
    # Remove duplicate rows based on 'id'
    df = df.drop_duplicates(subset=['id'], keep='first')
    
    results = []
    
    for idx, row in df.iterrows():
        # Clean price column
        price_value = None
        price_raw = str(row.get('price', ''))
        
        # Handle special cases
        if price_raw.lower() in ['n/a', 'null', 'liên hệ', '']:
            price_value = None
        elif price_raw.lower() == 'five dollars':
            price_value = 5.0
        else:
            # Check for negative sign before cleaning
            is_negative = '-' in price_raw
            # Remove $ and other non-numeric chars except digits, decimal point, and minus sign
            price_clean = re.sub(r'[^\d.-]', '', price_raw)
            if price_clean:
                try:
                    price_value = float(price_clean)
                    # Apply negative sign if detected but not preserved in the cleaned value
                    if is_negative and price_value is not None and price_value > 0:
                        price_value = -price_value
                except ValueError:
                    price_value = None
        
        # Normalize date format to YYYY-MM-DD
        date_normalized = None
        date_raw = str(row.get('date_of_sale', ''))
        
        # Try multiple date formats
        date_formats = [
            '%Y-%m-%d',      # 2026-01-15
            '%d/%m/%Y',      # 15/01/2026
            '%B %d %Y',      # January 16th 2026
            '%d-%m-%Y',      # 17-01-2026
            '%Y/%m/%d',      # 2026/01/19
            '%d %b %Y',      # 19 Jan 2026
            '%B %d %Y',      # January 22nd 2026 (need to handle ordinal)
        ]
        
        # Remove ordinal suffixes (st, nd, rd, th)
        date_clean = re.sub(r'(\d+)(st|nd|rd|th)', r'\1', date_raw, flags=re.IGNORECASE)
        
        for fmt in date_formats:
            try:
                parsed_date = datetime.strptime(date_clean, fmt)
                date_normalized = parsed_date.strftime('%Y-%m-%d')
                break
            except ValueError:
                continue
        
        # Build content string
        product_name = str(row.get('product_name', 'Unknown'))
        category = str(row.get('category', 'Unknown'))
        content = f"Sale: {product_name}, Category: {category}"
        if price_value is not None:
            content += f", Price: {price_value}"
        
        # Handle stock quantity
        stock_qty = row.get('stock_quantity')
        if pd.isna(stock_qty):
            stock_qty = None
        
        # Safely convert stock_quantity to int
        stock_quantity_value = None
        if stock_qty is not None and not pd.isna(stock_qty):
            try:
                stock_quantity_value = int(stock_qty)
            except (ValueError, TypeError):
                # Handle non-numeric strings like "Out of stock"
                stock_quantity_value = None
        
        results.append({
            "document_id": f"csv-{int(row['id']):03d}",
            "content": content,
            "source_type": "CSV",
            "author": str(row.get('seller_id', 'Unknown')),
            "timestamp": None,
            "source_metadata": {
                "product_name": product_name,
                "category": category,
                "price_raw": price_raw,
                "price_numeric": price_value,
                "currency": str(row.get('currency', 'USD')),
                "date_of_sale_raw": date_raw,
                "date_of_sale_normalized": date_normalized,
                "seller_id": str(row.get('seller_id', '')),
                "stock_quantity": stock_quantity_value
            }
        })
    
    return results

