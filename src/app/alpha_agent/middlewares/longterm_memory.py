import json
from langchain.tools import tool
from langchain.agents.middleware.types import AgentMiddleware

class LongTermMiddleware(AgentMiddleware):
    MEMORY_PATH = "src\\memory.json"

    def __init__(self):

        @tool
        def write_longterm(text : str):
            """Создать в долговременной памяти новую запись
            Args:
                text: Текст новой записи"""
            
            with open(self.MEMORY_PATH, "r", encoding="utf-8") as fp:
                data = json.load(fp)
            data.append(text)
            with open(self.MEMORY_PATH, "w", encoding="utf-8") as fp:
                json.dump(data, fp)

        @tool
        def edit_longterm(index : int, text : str):
            """Заменить текст записи в долговременной памяти
            Args:
                index: Индекс редактируемой записи (начинается с 0)
                text: Обновленный текст записи"""
            
            with open(self.MEMORY_PATH, "r", encoding="utf-8") as fp:
                data = json.load(fp)
            try:
                data[index] = text
            except IndexError:
                return "Некорректный индекс записи"
            with open(self.MEMORY_PATH, "w", encoding="utf-8") as fp:
                json.dump(data, fp)

        @tool
        def delete_longterm(index : int):
            """Удалить текст записи в долговременной памяти
            Args:
                index: Индекс удаляемой записи (начинается с 0)"""
            
            with open(self.MEMORY_PATH, "r", encoding="utf-8") as fp:
                data = json.load(fp)
            try:
                del data[index]
            except IndexError:
                return "Некорректный индекс записи"
            with open(self.MEMORY_PATH, "w", encoding="utf-8") as fp:
                json.dump(data, fp)

        self.write_longterm = write_longterm
        self.edit_longterm = edit_longterm
        self.delete_longterm = write_longterm
        self.tools = [write_longterm, edit_longterm, delete_longterm]

        super().__init__()

def get_longterm_memory():
    with open(LongTermMiddleware.MEMORY_PATH, "r", encoding="utf-8") as fp:
        data = json.load(fp)
    
    return "\n"+"\n".join([f"{i}. {data[i]}" for i in range(len(data))])