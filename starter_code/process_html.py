from bs4 import BeautifulSoup
import re

# ==========================================
# ROLE 2: ETL/ELT BUILDER
# ==========================================
# Task: Extract product data from the HTML table, ignoring boilerplate.

def parse_html_catalog(file_path):
    # --- FILE READING (Handled for students) ---
    with open(file_path, 'r', encoding='utf-8') as f:
        soup = BeautifulSoup(f, 'html.parser')
    # ------------------------------------------
    
    # Find the main catalog table
    table = soup.find('table', {'id': 'main-catalog'})
    if not table:
        return []
    
    results = []
    doc_index = 0
    
    # Extract rows from tbody
    tbody = table.find('tbody')
    if tbody:
        rows = tbody.find_all('tr')
    else:
        rows = table.find_all('tr')[1:]  # Skip header row
    
    for row in rows:
        cells = row.find_all(['td', 'th'])
        if len(cells) >= 5:
            product_id = cells[0].get_text(strip=True)
            product_name = cells[1].get_text(strip=True)
            category = cells[2].get_text(strip=True)
            price_text = cells[3].get_text(strip=True)
            stock = cells[4].get_text(strip=True)
            rating = cells[5].get_text(strip=True) if len(cells) > 5 else "N/A"
            
            # Parse price - handle N/A, Liên hệ, and formatted numbers
            price_value = None
            if price_text not in ['N/A', 'Liên hệ', '']:
                # Remove currency symbols and commas
                price_clean = re.sub(r'[^\d]', '', price_text)
                if price_clean:
                    price_value = float(price_clean)
            
            # Parse stock - handle negative values
            stock_value = None
            if stock and stock != '':
                try:
                    stock_value = int(stock)
                except ValueError:
                    stock_value = 0
            
            content = f"Product: {product_name}, Category: {category}"
            if price_value is not None:
                content += f", Price: {price_value} VND"
            else:
                content += f", Price: {price_text}"
            
            results.append({
                "document_id": f"html-{doc_index:03d}",
                "content": content,
                "source_type": "HTML",
                "author": "VinShop",
                "timestamp": None,
                "source_metadata": {
                    "product_id": product_id,
                    "product_name": product_name,
                    "category": category,
                    "price_raw": price_text,
                    "price_numeric": price_value,
                    "stock": stock_value,
                    "rating": rating
                }
            })
            doc_index += 1
    
    return results

