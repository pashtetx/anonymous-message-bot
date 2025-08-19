ESCAPE_CHARS = ["_", "*", "[", "]", "(", ")", "~", "`", ">", "#", "+", "-", "=", "|", "{", "}", ".", "!"]

def escape(content: str) -> str:
    for char in ESCAPE_CHARS:
        content = content.replace(char, "\\" + char)
    return content