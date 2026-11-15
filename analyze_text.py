def analyze_text(content):
    char_count = len(content)
    line_count = len(content.splitlines())
    unit_count = len(content.split())

    return char_count, line_count, unit_count