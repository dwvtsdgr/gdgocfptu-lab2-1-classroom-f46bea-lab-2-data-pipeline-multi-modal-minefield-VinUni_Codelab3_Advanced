# ==========================================
# ROLE 3: OBSERVABILITY & QA ENGINEER
# ==========================================
# Task: Implement quality gates to reject corrupt data or logic discrepancies.

def run_quality_gate(document_dict):
    # Check if document_dict is valid
    if not document_dict or not isinstance(document_dict, dict):
        return False
    
    # Reject documents with 'content' length < 20 characters
    content = document_dict.get('content', '')
    if len(content) < 20:
        print(f"[Quality Gate] Rejected: Content too short ({len(content)} chars)")
        return False
    
    # Reject documents containing toxic/error strings
    toxic_patterns = [
        'Null pointer exception',
        'null pointer',
        'error:',
        'exception:',
        'traceback',
        'undefined',
        'garbage in garbage out'
    ]
    
    content_lower = content.lower()
    for pattern in toxic_patterns:
        if pattern.lower() in content_lower:
            print(f"[Quality Gate] Rejected: Contains toxic pattern '{pattern}'")
            return False
    
    # Flag discrepancies (e.g., if tax calculation comment says 8% but code says 10%)
    # This is checked by examining source_metadata for warning comments
    source_metadata = document_dict.get('source_metadata', {})
    warning_comments = source_metadata.get('warning_comments', [])
    
    for comment in warning_comments:
        if 'discrepancy' in comment.lower() or ('tax' in comment.lower() and any(str(x) in comment for x in ['8%', '10%'])):
            print(f"[Quality Gate] Warning: Potential discrepancy found - {comment}")
            # We don't reject here, just flag it
    
    # All checks passed
    return True
