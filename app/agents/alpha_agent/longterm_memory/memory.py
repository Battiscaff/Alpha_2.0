import json
from langchain.tools import tool
from pathlib import Path
import os

MEMORY_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "memory.json")

@tool
def write_longterm(text : str):
    """Создать в долговременной памяти новую запись
    Args:
        text: Текст новой записи"""
    
    with open(MEMORY_PATH, "w+t", encoding="utf-8") as fp:
        data = json.load(fp)
        data.append(text)
        json.dump(data, fp)

@tool
def edit_longterm(index : int, text : str):
    """Заменить текст записи в долговременной памяти
    Args:
        index: Индекс редактируемой записи (начинается с 0)
        text: Обновленный текст записи"""
    
    with open(MEMORY_PATH, "w+t", encoding="utf-8") as fp:
        data = json.load(fp)
        try:
            data[index] = text
        except IndexError:
            return "Некорректный индекс записи"
        json.dump(data, fp)

@tool
def delete_longterm(index : int):
    """Удалить текст записи в долговременной памяти
    Args:
        index: Индекс удаляемой записи (начинается с 0)"""
    
    with open(MEMORY_PATH, "w+t", encoding="utf-8") as fp:
        data = json.load(fp)
        try:
            del data[index]
        except IndexError:
            return "Некорректный индекс записи"
        json.dump(data, fp)

def get_longterm_memory():
    with open(MEMORY_PATH, "r", encoding="utf-8") as fp:
        data = json.load(fp)
    
    return "\n"+"\n".join([f"{i}. {data[i]}" for i in data])