```python
def html_escape(string: str) -> str:
    replacements = {
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#039;"
    }
    return "".join(replacements.get(char, char) for char in string)
```