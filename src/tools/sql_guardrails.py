import re

def validate_select_only(sql: str) -> str | None:
    """
    Returns None if OK, otherwise returns a human-readable error message.
    Stronger than the MCP server's checks (defense in depth).
    """
    if not sql or not sql.strip():
        return "SQL is empty."

    s = sql.strip().lower()

    if not (s.startswith("select") or s.startswith("with")):
        return "Only SELECT queries are allowed (must start with SELECT or WITH)."

    if ";" in s:
        return "Multiple statements are not allowed (remove ';')."

    # Block DDL/DML keywords as whole words
    blocked = r"\b(insert|update|delete|drop|alter|create|truncate|grant|revoke)\b"
    if re.search(blocked, s):
        return "Query contains a blocked keyword (DDL/DML is not allowed)."

    return None
