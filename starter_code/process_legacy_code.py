import ast
import re

# ==========================================
# ROLE 2: ETL/ELT BUILDER
# ==========================================
# Task: Extract docstrings and comments from legacy Python code.

def extract_logic_from_code(file_path):
    # --- FILE READING (Handled for students) ---
    with open(file_path, 'r', encoding='utf-8') as f:
        source_code = f.read()
    # ------------------------------------------
    
    # Parse the AST
    tree = ast.parse(source_code)
    
    extracted_info = {
        "module_docstring": "",
        "functions": [],
        "business_rules": []
    }
    
    # Extract module-level docstring
    if ast.get_docstring(tree):
        extracted_info["module_docstring"] = ast.get_docstring(tree)
    
    # Find all function definitions and their docstrings
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef):
            func_info = {
                "name": node.name,
                "docstring": ast.get_docstring(node) or "",
                "args": [arg.arg for arg in node.args.args]
            }
            extracted_info["functions"].append(func_info)
    
    # Extract business rules from comments using regex
    business_rule_pattern = r'#\s*Business Logic Rule\s*\d+.*?(?=\n#|$)'
    matches = re.findall(business_rule_pattern, source_code, re.IGNORECASE | re.DOTALL)
    extracted_info["business_rules"] = [m.strip() for m in matches]
    
    # Also find any WARNING or IMPORTANT comments that might indicate discrepancies
    warning_comments = []
    for line in source_code.split('\n'):
        if '#' in line:
            comment = line.split('#', 1)[1].strip()
            if any(keyword in comment.upper() for keyword in ['WARNING', 'IMPORTANT', 'NOTE', 'DISCREPANCY']):
                warning_comments.append(comment)
    extracted_info["warning_comments"] = warning_comments
    
    # Build content string
    content_parts = []
    if extracted_info["module_docstring"]:
        content_parts.append(f"Module: {extracted_info['module_docstring'][:100]}...")
    
    for func in extracted_info["functions"]:
        if func["docstring"]:
            content_parts.append(f"Function '{func['name']}': {func['docstring'][:100]}...")
    
    for rule in extracted_info["business_rules"]:
        content_parts.append(rule)
    
    content = "\n\n".join(content_parts)
    
    return {
        "document_id": "legacy-code-001",
        "content": content,
        "source_type": "Code",
        "author": "Senior Dev (retired)",
        "timestamp": None,
        "source_metadata": extracted_info
    }

