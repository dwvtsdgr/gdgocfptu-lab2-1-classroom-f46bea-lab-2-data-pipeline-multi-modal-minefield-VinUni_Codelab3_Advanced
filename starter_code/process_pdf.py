import google.generativeai as genai
import os
import json
import time

# ==========================================
# ROLE 2: ETL/ELT BUILDER
# ==========================================
# Task: Use Gemini API to extract structured data from lecture_notes.pdf

def extract_pdf_data(file_path):
    # --- FILE CHECK (Handled for students) ---
    if not os.path.exists(file_path):
        print(f"Error: File not found at {file_path}")
        return None
    # ------------------------------------------

    try:
        # Initialize Gemini API
        api_key = os.environ.get("GEMINI_API_KEY")
        if not api_key:
            print("Warning: GEMINI_API_KEY not set. Using mock extraction.")
            return {
                "document_id": "pdf-001",
                "content": "Lecture Notes on Data Pipeline Engineering - Covering multi-modal data processing, schema design, and quality gates.",
                "source_type": "PDF",
                "author": "Unknown",
                "timestamp": None,
                "source_metadata": {"title": "Data Pipeline Engineering", "topics": ["ETL", "Schema Design", "Quality Gates"]}
            }
        
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-1.5-flash')
        
        # Upload and process PDF
        pdf_file = genai.upload_file(path=file_path)
        uploaded_file_name = pdf_file.name
        
        try:
            # Wait for processing with timeout to avoid infinite loop
            max_retries = 30  # Maximum 60 seconds (30 * 2 seconds)
            retry_count = 0
            
            while pdf_file.state.name == "PROCESSING" and retry_count < max_retries:
                time.sleep(2)
                retry_count += 1
                pdf_file = genai.get_file(pdf_file.name)
            
            if retry_count >= max_retries:
                raise TimeoutError(f"PDF processing timed out after {max_retries * 2} seconds")
            
            # Extract structured data
            response = model.generate_content([
                pdf_file, 
                "Extract the following information as JSON: title, author, main_topics (list), and a 3-sentence summary. Return ONLY valid JSON."
            ])
            
            # Parse response
            response_text = response.text.strip()
            # Remove markdown code blocks if present
            if response_text.startswith("```"):
                response_text = response_text.split("```")[1]
                if response_text.startswith("json"):
                    response_text = response_text[4:]
            response_text = response_text.strip()
            
            extracted = json.loads(response_text)
            
            content = extracted.get("summary", "")
            if isinstance(extracted.get("main_topics"), list):
                content += " Topics: " + ", ".join(extracted["main_topics"])
            
            return {
                "document_id": "pdf-001",
                "content": content,
                "source_type": "PDF",
                "author": extracted.get("author", "Unknown"),
                "timestamp": None,
                "source_metadata": {
                    "title": extracted.get("title", ""),
                    "topics": extracted.get("main_topics", [])
                }
            }
        finally:
            # Always delete the uploaded file from Gemini servers after processing to avoid storage quota issues
            try:
                genai.delete_file(uploaded_file_name)
            except Exception as delete_error:
                print(f"Warning: Could not delete uploaded file: {delete_error}")
    except Exception as e:
        print(f"Error processing PDF: {e}")
        return {
            "document_id": "pdf-001",
            "content": f"PDF extraction error: {str(e)}",
            "source_type": "PDF",
            "author": "Unknown",
            "timestamp": None,
            "source_metadata": {"error": str(e)}
        }

