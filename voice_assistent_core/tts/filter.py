def __delete_from_text(text : str, d : str):
    return text.replace(d, "")

def filter(text : str) -> str:
    text = __delete_from_text(text, '')
    return text