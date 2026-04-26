from langchain.tools import tool
import os
from pathlib import Path

@tool
def math(math : str) -> None:
    """Выполняет математическое действие
    Args:
        math: строка с математической задачей"""
    return eval(math)

@tool
def writefile(path : str, content : str) -> str:
    """Создать файл по указанному пути и записать в него текст. Если файл существует, заменить текст внутри на указанный
    Args:
        path: Абсолютный путь к файлу
        content: Текст, записываемый в файл"""
    try:
        with open(path, "w", encoding="utf-8") as fp:
            fp.write(content)
        return f"Файл записан по пути: {path}"
    except Exception as e:
        return f"Произошла ошибка: {e}"

@tool
def readfile(path : str) -> str:
    """Показать содержимое файла
    Args:
        path: Абсолютный путь к файлу
    Returns:
        Содержимое файла"""
    try:
        with open(path, "r", encoding="utf-8") as fp:
            content = fp.read()
        return content
    except Exception as e:
        return f"Произошла ошибка: {e}"

@tool
def editfile(path : str, old : str, new : str, replace_all : bool = False) -> str:
    """Заменить текст в файле на другой
    Args:
        path: Абсолютный путь к файлу
        old: Текст в файле, который нужно заменить
        new: Текст, на который заменяется старый текст
        replace_all (optional): Если True, заменяет все совпадения в файле, иначе первое найденное. По умолчанию False."""
    try:
        with open(path, "w+t", encoding="utf-8") as fp:
            data = fp.read()
            old_count = data.count(new)
            data = data.replace(old, new, -1 if replace_all else 1)
            new_count = data.count(new)
            count = new_count - old_count
            fp.write(data)
        return f"Заменено {count} совпадений"
    except Exception as e:
        return f"Произошла ошибка: {e}"

@tool
def ls(path : str) -> str:
    """Посмотреть все файлы и директории в данной директории (не рекурсивно)
    Args:
        path: Абсолютный путь к директории
    Returns:
        Список файлов и директорий в директории.
    """
    try:
        return "\n".join(os.listdir(path))
    except Exception as e:
        return f"Произошла ошибка: {e}"
    
@tool
def glob(pattern : str, root : str | None = None) -> str:
    """Ищет файлы по заданному паттерну в файловой системе
    Args:
        pattern: Паттерн для поиска. Может быть названием файла (text.txt) или glob паттерном (exm/**/*.txt и др.)
        root (optional): Абсолютный путь к начальной директории поиска
    Returns:
        Список абсолютных путей к найденным файлам."""
    
    if root:
        path = Path(root)
    else:
        path = Path.home()
    
    result = []
    for i in path.glob(pattern):
        if i and i.is_file():
            result.append(str(i.absolute()))
    
    return "\n".join(result)

@tool
def grep(pattern : str, base_path : str, include: str | None) -> str:
    """Ищет файлы или директории по заданному паттерну в файловой системе
    Args:
        pattern: Текст для поиска, может содержать regex паттерны.
        base_path: Абсолютный путь к файлу или начальной директории поиска
        include (optional): Паттерн для фильтрации по названию файла (как в glob)"""
    
    cmd = ["rg", "--json"]

    if include:
        # Convert glob pattern to ripgrep glob
        cmd.extend(["--glob", include])

    cmd.extend(["--", pattern, base_path])