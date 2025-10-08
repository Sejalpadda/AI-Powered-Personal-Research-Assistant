def clean_summary(summary_text):
    """
    Remove duplicate lines and extra spaces.
    """
    cleaned_summary = []
    seen = set()
    for line in summary_text.splitlines():
        line_strip = line.strip()
        if line_strip and line_strip not in seen:
            cleaned_summary.append(line_strip)
            seen.add(line_strip)
    return cleaned_summary
