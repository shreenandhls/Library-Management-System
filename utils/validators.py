"""Small input validation helpers."""


def validate_non_empty(*values: str) -> bool:
    return all(value.strip() for value in values)
