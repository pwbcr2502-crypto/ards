import re
from typing import Tuple, Optional
import sqlglot
from sqlglot.errors import ParseError
from app.core.exceptions import SQLValidationError

# Blacklisted keywords that indicate potentially dangerous SQL operations
BLACKLIST_KEYWORDS = [
    'DROP', 'TRUNCATE', 'ALTER', 'GRANT', 'REVOKE',
    'UPDATE', 'DELETE', 'INSERT', 'CREATE', 'REPLACE',
    'MERGE', 'RENAME', 'COMMENT', 'EXEC', 'EXECUTE',
    'CALL', 'DO', 'HANDLER', 'LOAD', 'IMPORT'
]


def validate_sql(sql: str) -> Tuple[bool, str]:
    """
    Validate SQL query to ensure it's read-only

    Args:
        sql: SQL query string to validate

    Returns:
        Tuple of (is_valid, error_message)
        - is_valid: True if SQL is valid, False otherwise
        - error_message: Error description if invalid, empty string if valid
    """
    if not sql or not sql.strip():
        return False, "SQL query cannot be empty"

    # Remove SQL comments
    sql_clean = remove_sql_comments(sql)

    # Convert to uppercase for keyword matching
    sql_upper = sql_clean.upper()

    # Check for blacklisted keywords
    for keyword in BLACKLIST_KEYWORDS:
        # Use word boundary to match whole words only
        pattern = r'\b' + re.escape(keyword) + r'\b'
        if re.search(pattern, sql_upper):
            return False, f"Forbidden keyword detected: {keyword}. Only SELECT queries are allowed."

    # Check if query starts with SELECT (after whitespace)
    sql_trimmed = sql_clean.strip().upper()
    if not sql_trimmed.startswith('SELECT') and not sql_trimmed.startswith('WITH'):
        return False, "Query must start with SELECT or WITH (for CTEs). Only read-only queries are allowed."

    # Check for multiple statements (simple check for semicolons)
    # Allow semicolon only at the end
    statements = sql_clean.strip().rstrip(';').split(';')
    if len(statements) > 1:
        return False, "Multiple SQL statements are not allowed"

    return True, ""


def remove_sql_comments(sql: str) -> str:
    """
    Remove SQL comments from query
    Handles both -- style and /* */ style comments
    """
    # Remove single-line comments (-- comment)
    sql = re.sub(r'--[^\n]*', '', sql)

    # Remove multi-line comments (/* comment */)
    sql = re.sub(r'/\*.*?\*/', '', sql, flags=re.DOTALL)

    return sql


def inject_limit(sql: str, max_rows: int, db_type: str) -> str:
    """
    Inject LIMIT clause into SQL query if not present

    Args:
        sql: Original SQL query
        max_rows: Maximum number of rows to return
        db_type: Database type ('mysql', 'postgresql', 'oracle', 'sqlserver')

    Returns:
        Modified SQL query with LIMIT clause
    """
    sql_clean = sql.strip().rstrip(';')
    sql_upper = sql_clean.upper()

    # Check if LIMIT/TOP/ROWNUM already exists
    if 'LIMIT' in sql_upper or 'TOP' in sql_upper or 'ROWNUM' in sql_upper or 'FETCH FIRST' in sql_upper:
        return sql_clean

    if db_type in ['mysql', 'postgresql']:
        # MySQL and PostgreSQL use LIMIT
        return f"{sql_clean} LIMIT {max_rows}"

    elif db_type == 'sqlserver':
        # SQL Server uses TOP (need to inject after SELECT)
        # This is a simple implementation; complex queries with CTEs may need different handling
        if sql_upper.startswith('SELECT'):
            # Find the position after SELECT keyword
            match = re.match(r'(SELECT\s+)(DISTINCT\s+)?', sql_clean, re.IGNORECASE)
            if match:
                prefix = match.group(0)
                rest = sql_clean[len(prefix):]
                return f"{prefix}TOP {max_rows} {rest}"
        return sql_clean

    elif db_type == 'oracle':
        # Oracle uses FETCH FIRST or ROWNUM
        # Using FETCH FIRST (Oracle 12c+) for better compatibility
        return f"{sql_clean} FETCH FIRST {max_rows} ROWS ONLY"

    else:
        # Default: just append LIMIT
        return f"{sql_clean} LIMIT {max_rows}"


def sanitize_sql(sql: str) -> str:
    """
    Sanitize SQL query by removing comments and extra whitespace
    """
    sql = remove_sql_comments(sql)
    # Replace multiple whitespaces with single space
    sql = re.sub(r'\s+', ' ', sql)
    return sql.strip()


# Map database types to sqlglot dialects
DIALECT_MAP = {
    'mysql': 'mysql',
    'postgresql': 'postgres',
    'oracle': 'oracle',
    'sqlserver': 'tsql',
}


def _check_trailing_comma_before_keyword(sql: str) -> Tuple[bool, Optional[str], Optional[dict]]:
    """
    Check for trailing comma before SQL keywords (common syntax error).
    sqlglot is lenient and auto-fixes this, but databases reject it.

    Returns:
        Tuple of (has_error, error_message, error_details)
    """
    # Remove comments first
    sql_clean = remove_sql_comments(sql)

    # Keywords that should not be preceded by a comma
    keywords = ['FROM', 'WHERE', 'GROUP', 'ORDER', 'HAVING', 'LIMIT', 'UNION', 'INTERSECT', 'EXCEPT']

    lines = sql_clean.split('\n')
    for line_num, line in enumerate(lines, 1):
        line_upper = line.upper().strip()
        for keyword in keywords:
            # Check if line starts with the keyword
            if line_upper.startswith(keyword):
                # Look at previous non-empty line to see if it ends with comma
                for prev_line_num in range(line_num - 2, -1, -1):
                    prev_line = lines[prev_line_num].strip()
                    if prev_line:
                        if prev_line.endswith(','):
                            return True, f"Trailing comma before {keyword}", {'line': prev_line_num + 1}
                        break

    # Also check for comma directly before keyword on same line
    # Pattern: ", FROM" or ",FROM" etc.
    pattern = r',\s*(' + '|'.join(keywords) + r')\b'
    match = re.search(pattern, sql_clean, re.IGNORECASE)
    if match:
        # Calculate line number
        pos = match.start()
        line_num = sql_clean[:pos].count('\n') + 1
        keyword = match.group(1)
        return True, f"Trailing comma before {keyword}", {'line': line_num}

    return False, None, None


def _check_unmatched_parentheses(sql: str) -> Tuple[bool, Optional[str], Optional[dict]]:
    """
    Check for unmatched parentheses.
    """
    sql_clean = remove_sql_comments(sql)

    # Remove string literals to avoid counting parentheses inside strings
    sql_no_strings = re.sub(r"'[^']*'", '', sql_clean)
    sql_no_strings = re.sub(r'"[^"]*"', '', sql_no_strings)

    open_count = sql_no_strings.count('(')
    close_count = sql_no_strings.count(')')

    if open_count > close_count:
        return True, f"Unmatched opening parenthesis ({open_count} open, {close_count} close)", None
    elif close_count > open_count:
        return True, f"Unmatched closing parenthesis ({open_count} open, {close_count} close)", None

    return False, None, None


def validate_sql_syntax(sql: str, db_type: str) -> Tuple[bool, Optional[str], Optional[dict]]:
    """
    Validate SQL syntax using sqlglot parser plus additional checks.
    Works completely offline without internet connection.

    Args:
        sql: SQL query string to validate
        db_type: Database type ('mysql', 'postgresql', 'oracle', 'sqlserver')

    Returns:
        Tuple of (is_valid, error_message, error_details)
        - is_valid: True if SQL syntax is valid
        - error_message: Human-readable error message if invalid
        - error_details: Dict with 'line', 'col', 'context' if available
    """
    if not sql or not sql.strip():
        return False, "SQL query cannot be empty", None

    # Step 1: Check for common syntax errors that sqlglot might miss
    # Check trailing comma before keywords
    has_error, error_msg, error_details = _check_trailing_comma_before_keyword(sql)
    if has_error:
        return False, error_msg, error_details

    # Check unmatched parentheses
    has_error, error_msg, error_details = _check_unmatched_parentheses(sql)
    if has_error:
        return False, error_msg, error_details

    # Step 2: Use sqlglot for more comprehensive parsing
    dialect = DIALECT_MAP.get(db_type.lower(), 'mysql')

    try:
        # Parse SQL using sqlglot
        parsed = sqlglot.parse(sql, dialect=dialect)

        # Check if parsing produced any statements
        if not parsed or all(stmt is None for stmt in parsed):
            return False, "Failed to parse SQL statement", None

        return True, None, None

    except ParseError as e:
        # Extract error details from sqlglot ParseError
        error_msg = str(e)
        error_details = None

        # Try to extract line/column information from error message
        # sqlglot error messages often include position info
        if hasattr(e, 'errors') and e.errors:
            first_error = e.errors[0]
            error_details = {
                'line': getattr(first_error, 'line', None),
                'col': getattr(first_error, 'col', None),
                'context': getattr(first_error, 'context', None),
            }

        return False, error_msg, error_details

    except Exception as e:
        # Catch any other parsing errors
        return False, f"SQL parsing error: {str(e)}", None
