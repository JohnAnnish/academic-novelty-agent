MAX_REPORT_BLOCKS = 100
MAX_REPORT_CHARS = 100_000


def normalize_report(content):
    """Return only readable final-report text, not internal provider blocks."""
    if isinstance(content, str):
        report = content.strip()
    elif isinstance(content, list):
        if len(content) > MAX_REPORT_BLOCKS:
            raise ValueError("Report contains too many content blocks")
        parts = []
        total_chars = 0
        for block in content:
            if isinstance(block, str):
                text = block
            elif isinstance(block, dict) and block.get("type", "text") == "text":
                text = block.get("text")
            else:
                continue
            if isinstance(text, str) and text:
                # Bound raw provider text before strip() can allocate a copy.
                if len(text) > MAX_REPORT_CHARS:
                    raise ValueError("Report exceeds the maximum supported length")
                part = text.strip()
                added_chars = len(part) + (2 if parts else 0)
                if total_chars + added_chars > MAX_REPORT_CHARS:
                    raise ValueError("Report exceeds the maximum supported length")
                parts.append(part)
                total_chars += added_chars
        report = "\n\n".join(parts)
    else:
        report = ""
    if not report:
        raise ValueError("No readable report")
    if len(report) > MAX_REPORT_CHARS:
        raise ValueError("Report exceeds the maximum supported length")
    return report
