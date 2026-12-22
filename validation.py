"""Shared proposal bounds for HTTP and command-line entry points."""
MAX_ABSTRACT_CHARS = 20_000


def validate_abstract(value: str) -> str:
    if len(value) > MAX_ABSTRACT_CHARS:
        raise ValueError("Abstract exceeds 20,000 characters.")
    if not value.strip():
        raise ValueError("Enter a nonblank abstract.")
    return value.strip()
