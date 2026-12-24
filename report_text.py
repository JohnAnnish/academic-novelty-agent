def normalize_report(content):
    """Return only readable final-report text, not internal provider blocks."""
    if isinstance(content, str):
        report = content.strip()
    elif isinstance(content, list):
        parts = []
        for block in content:
            if isinstance(block, str):
                text = block
            elif isinstance(block, dict) and block.get("type", "text") == "text":
                text = block.get("text")
            else:
                continue
            if isinstance(text, str) and text.strip():
                parts.append(text.strip())
        report = "\n\n".join(parts)
    else:
        report = ""
    if not report:
        raise ValueError("No readable report")
    return report
