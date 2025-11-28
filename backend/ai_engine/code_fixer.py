import sys
import json
import re
import ast

def fix_code(code, language):
    """Main function to detect syntax errors and fix code"""
    
    if language.lower() == 'python':
        return fix_python_code(code)
    elif language.lower() in ['javascript', 'js']:
        return fix_javascript_code(code)
    elif language.lower() == 'java':
        return fix_java_code(code)
    else:
        return {
            "originalCode": code,
            "fixedCode": code,
            "hasSyntaxError": False,
            "syntaxError": None,
            "improvements": [],
            "explanation": "Language not fully supported yet"
        }


def fix_python_code(code):
    """Fix Python code with aggressive syntax fixing"""
    improvements = []
    fixed_code = code
    has_syntax_error = False
    syntax_error_msg = None
    
    # Try parsing original code
    try:
        ast.parse(code)
        # No syntax error, just apply improvements
        fixed_code, code_improvements = improve_python_code(code)
        improvements.extend(code_improvements)
        
        return {
            "originalCode": code,
            "fixedCode": fixed_code,
            "hasSyntaxError": False,
            "syntaxError": None,
            "improvements": improvements,
            "explanation": generate_explanation(improvements) if improvements else "Code is already clean!"
        }
    except SyntaxError as e:
        has_syntax_error = True
        error_line = e.lineno if e.lineno else 0
        syntax_error_msg = {
            "line": error_line,
            "message": e.msg if e.msg else "Syntax error",
            "text": e.text.strip() if e.text else ""
        }
        
        # Apply multiple fixing strategies
        fixed_code = apply_all_python_fixes(code, e)
        
        # Verify the fix worked
        try:
            ast.parse(fixed_code)
            improvements.append(f"Fixed syntax error: {e.msg}")
        except:
            # If still broken, try more aggressive fixes
            fixed_code = aggressive_python_fix(code)
            try:
                ast.parse(fixed_code)
                improvements.append("Applied aggressive fixes to resolve syntax errors")
            except:
                # Still broken - at least show what we attempted
                improvements.append(f"Attempted to fix: {e.msg}")
    
    # Apply improvements to fixed code
    if improvements:
        try:
            fixed_code, extra_improvements = improve_python_code(fixed_code)
            improvements.extend(extra_improvements)
        except:
            pass  # If improvement fails, keep the fixed code as is
    
    return {
        "originalCode": code,
        "fixedCode": fixed_code,
        "hasSyntaxError": has_syntax_error,
        "syntaxError": syntax_error_msg,
        "improvements": improvements,
        "explanation": generate_explanation(improvements)
    }


def apply_all_python_fixes(code, error):
    """Apply all Python syntax fixes"""
    fixed = code
    
    # Fix 1: Unclosed strings
    if "EOL while scanning string" in str(error.msg) or "unterminated string" in str(error.msg).lower():
        fixed = fix_unclosed_strings(fixed)
    
    # Fix 2: Missing colons
    if "invalid syntax" in str(error.msg):
        fixed = fix_missing_colons(fixed)
    
    # Fix 3: Missing parentheses
    if "Missing parentheses" in str(error.msg) or "print" in fixed:
        fixed = fix_print_statements(fixed)
    
    # Fix 4: Unclosed parentheses/brackets
    fixed = fix_unclosed_brackets(fixed)
    
    # Fix 5: Invalid indentation
    fixed = fix_indentation(fixed)
    
    return fixed


def fix_unclosed_strings(code):
    """Fix unclosed string literals"""
    lines = code.split('\n')
    fixed_lines = []
    
    for line in lines:
        if not line.strip():
            fixed_lines.append(line)
            continue
        
        original_line = line
        
        # Count quotes (excluding escaped ones)
        temp = line.replace("\\'", "").replace('\\"', "")
        single_quotes = temp.count("'")
        double_quotes = temp.count('"')
        
        # Fix double quotes
        if double_quotes % 2 != 0:
            # Check if line ends with ), }, ] or other closing char
            stripped = line.rstrip()
            if stripped.endswith(')'):
                # Insert quote before closing paren
                line = stripped[:-1] + '")'
            elif stripped.endswith('}'):
                line = stripped[:-1] + '"}'
            elif stripped.endswith(']'):
                line = stripped[:-1] + '"]'
            elif stripped.endswith(','):
                line = stripped[:-1] + '",'
            else:
                line = stripped + '"'
        
        # Fix single quotes
        if single_quotes % 2 != 0:
            stripped = line.rstrip()
            if stripped.endswith(')'):
                line = stripped[:-1] + "')"
            elif stripped.endswith('}'):
                line = stripped[:-1] + "'}"
            elif stripped.endswith(']'):
                line = stripped[:-1] + "']"
            elif stripped.endswith(','):
                line = stripped[:-1] + "',"
            else:
                line = stripped + "'"
        
        fixed_lines.append(line)
    
    return '\n'.join(fixed_lines)


def fix_missing_colons(code):
    """Fix missing colons in Python structures"""
    lines = code.split('\n')
    fixed_lines = []
    
    for line in lines:
        stripped = line.strip()
        # Check if line starts with keywords that need colons
        if re.match(r'^\s*(def|if|elif|else|for|while|try|except|finally|class|with)\b', line):
            if not stripped.endswith(':') and not stripped.endswith('\\'):
                # Add colon at the end
                line = line.rstrip() + ':'
        
        fixed_lines.append(line)
    
    return '\n'.join(fixed_lines)


def fix_print_statements(code):
    """Fix Python 2 print statements to Python 3"""
    # Replace print x with print(x)
    fixed = re.sub(r'\bprint\s+([^\n(][^\n]*)', r'print(\1)', code)
    return fixed


def fix_unclosed_brackets(code):
    """Fix unclosed parentheses, brackets, and braces"""
    fixed = code
    
    # Count opening and closing
    open_paren = fixed.count('(')
    close_paren = fixed.count(')')
    open_bracket = fixed.count('[')
    close_bracket = fixed.count(']')
    open_brace = fixed.count('{')
    close_brace = fixed.count('}')
    
    # Add missing closing characters
    if open_paren > close_paren:
        fixed += ')' * (open_paren - close_paren)
    
    if open_bracket > close_bracket:
        fixed += ']' * (open_bracket - close_bracket)
    
    if open_brace > close_brace:
        fixed += '}' * (open_brace - close_brace)
    
    return fixed


def fix_indentation(code):
    """Fix indentation issues"""
    lines = code.split('\n')
    fixed_lines = []
    expected_indent = 0
    
    for line in lines:
        if not line.strip():
            fixed_lines.append(line)
            continue
        
        # Replace tabs with spaces
        line = line.replace('\t', '    ')
        
        stripped = line.strip()
        
        # Decrease indent for else, elif, except, finally
        if re.match(r'^(else|elif|except|finally):', stripped):
            expected_indent = max(0, expected_indent - 4)
        
        # Apply expected indentation
        fixed_line = ' ' * expected_indent + stripped
        fixed_lines.append(fixed_line)
        
        # Increase indent after colon
        if stripped.endswith(':'):
            expected_indent += 4
        
        # Decrease indent after return, break, continue, pass
        if re.match(r'^(return|break|continue|pass)(\s|$)', stripped):
            expected_indent = max(0, expected_indent - 4)
    
    return '\n'.join(fixed_lines)


def aggressive_python_fix(code):
    """Most aggressive Python fixing - last resort"""
    fixed = code
    
    # Fix all common issues at once
    fixed = fix_unclosed_strings(fixed)
    fixed = fix_missing_colons(fixed)
    fixed = fix_print_statements(fixed)
    fixed = fix_unclosed_brackets(fixed)
    fixed = fix_indentation(fixed)
    
    # Remove invalid characters
    fixed = re.sub(r'[^\x00-\x7F]+', '', fixed)
    
    # Ensure there's at least some valid Python
    if not fixed.strip():
        fixed = "# Empty file\npass"
    
    return fixed


def improve_python_code(code):
    """Apply code improvements"""
    improvements = []
    fixed = code
    
    # Add docstrings
    if 'def ' in fixed and '"""' not in fixed and "'''" not in fixed:
        pattern = r'(def\s+(\w+)\s*\([^)]*\):)'
        match = re.search(pattern, fixed)
        if match:
            func_name = match.group(2)
            indent = len(match.group(0)) - len(match.group(0).lstrip())
            docstring = f'\n{" " * (indent + 4)}"""Function: {func_name}"""'
            fixed = fixed.replace(match.group(0), match.group(0) + docstring, 1)
            improvements.append(f"Added docstring to '{func_name}'")
    
    # Replace bare except
    if re.search(r'except\s*:', fixed):
        fixed = re.sub(r'except\s*:', 'except Exception as e:', fixed)
        improvements.append("Replaced bare except with specific exception")
    
    # Remove trailing whitespace
    lines = [line.rstrip() for line in fixed.split('\n')]
    fixed = '\n'.join(lines)
    
    return fixed, improvements


def fix_javascript_code(code):
    """Fix JavaScript code"""
    improvements = []
    fixed_code = code
    has_syntax_error = False
    syntax_error_msg = None
    
    # Check and fix unclosed strings
    temp = code.replace("\\'", "").replace('\\"', "")
    single_quotes = temp.count("'")
    double_quotes = temp.count('"')
    
    if double_quotes % 2 != 0:
        has_syntax_error = True
        syntax_error_msg = {"message": "Unclosed double quote", "line": None, "text": ""}
        # Add closing quote before last closing char
        if code.rstrip().endswith(')'):
            fixed_code = code.rstrip()[:-1] + '")'
        elif code.rstrip().endswith('}'):
            fixed_code = code.rstrip()[:-1] + '"}'
        elif code.rstrip().endswith(';'):
            fixed_code = code.rstrip()[:-1] + '";'
        else:
            fixed_code = code.rstrip() + '"'
        improvements.append("Added missing closing double quote")
    
    if single_quotes % 2 != 0:
        has_syntax_error = True
        syntax_error_msg = {"message": "Unclosed single quote", "line": None, "text": ""}
        if fixed_code.rstrip().endswith(')'):
            fixed_code = fixed_code.rstrip()[:-1] + "')"
        elif fixed_code.rstrip().endswith('}'):
            fixed_code = fixed_code.rstrip()[:-1] + "'}"
        elif fixed_code.rstrip().endswith(';'):
            fixed_code = fixed_code.rstrip()[:-1] + "';"
        else:
            fixed_code = fixed_code.rstrip() + "'"
        improvements.append("Added missing closing single quote")
    
    # Fix missing braces
    open_braces = fixed_code.count('{')
    close_braces = fixed_code.count('}')
    if open_braces > close_braces:
        has_syntax_error = True
        missing = open_braces - close_braces
        syntax_error_msg = {"message": f"Missing {missing} closing brace(s)", "line": None, "text": ""}
        fixed_code = fixed_code + '\n' + '}' * missing
        improvements.append(f"Added {missing} missing closing brace(s)")
    
    # Fix missing parentheses
    open_parens = fixed_code.count('(')
    close_parens = fixed_code.count(')')
    if open_parens > close_parens:
        has_syntax_error = True
        missing = open_parens - close_parens
        if not syntax_error_msg:
            syntax_error_msg = {"message": f"Missing {missing} closing parenthesis", "line": None, "text": ""}
        fixed_code = fixed_code + ')' * missing
        improvements.append(f"Added {missing} missing closing parenthesis")
    
    # Apply improvements
    fixed_code, js_improvements = improve_javascript_code(fixed_code)
    improvements.extend(js_improvements)
    
    return {
        "originalCode": code,
        "fixedCode": fixed_code,
        "hasSyntaxError": has_syntax_error,
        "syntaxError": syntax_error_msg,
        "improvements": improvements,
        "explanation": generate_explanation(improvements)
    }


def improve_javascript_code(code):
    """Improve JavaScript code"""
    improvements = []
    fixed = code
    
    # Replace var with let
    if re.search(r'\bvar\b', fixed):
        fixed = re.sub(r'\bvar\b', 'let', fixed)
        improvements.append("Replaced 'var' with 'let'")
    
    # Replace == with ===
    if ' == ' in fixed:
        fixed = fixed.replace(' == ', ' === ')
        fixed = fixed.replace(' != ', ' !== ')
        improvements.append("Replaced '==' with '===' for strict equality")
    
    # Add semicolons
    lines = fixed.split('\n')
    fixed_lines = []
    semicolon_added = False
    
    for line in lines:
        stripped = line.rstrip()
        if stripped and not stripped.endswith((';', '{', '}', ':', '//', '/*', '*/')):
            if any(kw in stripped for kw in ['let ', 'const ', 'return ', 'var ', '=']):
                if not stripped.endswith(';'):
                    stripped += ';'
                    semicolon_added = True
        fixed_lines.append(stripped)
    
    if semicolon_added:
        fixed = '\n'.join(fixed_lines)
        improvements.append("Added missing semicolons")
    
    # Comment out console.log
    if 'console.log' in fixed:
        fixed = re.sub(r'console\.log\([^)]*\);?', '// console.log removed', fixed)
        improvements.append("Removed console.log statements")
    
    return fixed, improvements


def fix_java_code(code):
    """Fix Java code"""
    improvements = []
    fixed_code = code
    has_syntax_error = False
    syntax_error_msg = None
    
    # Fix missing braces
    open_braces = code.count('{')
    close_braces = code.count('}')
    if open_braces > close_braces:
        has_syntax_error = True
        missing = open_braces - close_braces
        syntax_error_msg = {"message": f"Missing {missing} closing brace(s)", "line": None, "text": ""}
        fixed_code = code + '\n' + '}' * missing
        improvements.append(f"Added {missing} missing closing brace(s)")
    
    # Fix missing semicolons
    lines = fixed_code.split('\n')
    fixed_lines = []
    for line in lines:
        stripped = line.rstrip()
        if stripped and not stripped.endswith((';', '{', '}', '//')):
            if any(kw in stripped for kw in ['int ', 'String ', 'return ', '=']):
                if not stripped.endswith(';'):
                    stripped += ';'
        fixed_lines.append(stripped)
    
    fixed_code = '\n'.join(fixed_lines)
    
    return {
        "originalCode": code,
        "fixedCode": fixed_code,
        "hasSyntaxError": has_syntax_error,
        "syntaxError": syntax_error_msg,
        "improvements": improvements,
        "explanation": generate_explanation(improvements)
    }


def generate_explanation(improvements):
    """Generate explanation"""
    if not improvements:
        return "Code looks good! No fixes needed."
    
    explanation = f"Applied {len(improvements)} fix(es):\n\n"
    for i, imp in enumerate(improvements, 1):
        explanation += f"{i}. {imp}\n"
    
    return explanation.strip()


def main():
    try:
        input_data = sys.stdin.read()
        data = json.loads(input_data)
        
        code = data.get('code', '')
        language = data.get('language', 'python')
        
        result = fix_code(code, language)
        print(json.dumps(result))
        sys.exit(0)
        
    except Exception as e:
        error_result = {
            "originalCode": "",
            "fixedCode": f"# Error during fixing: {str(e)}",
            "hasSyntaxError": True,
            "syntaxError": {"message": str(e), "line": None, "text": ""},
            "improvements": [],
            "explanation": f"Error: {str(e)}"
        }
        print(json.dumps(error_result))
        sys.exit(1)


if __name__ == "__main__":
    main()