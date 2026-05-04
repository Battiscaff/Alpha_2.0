def delete_from_text(text : str, d : list[str]):
    for i in d:
        text = text.replace(i, "")

    return text

DELETE = [
    "`",
    "'",
    '"',
]
def filter(text : str) -> str:
    text = delete_from_text(text, DELETE)
    return text