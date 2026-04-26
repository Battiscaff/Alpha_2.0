from langchain.chat_models import init_chat_model, BaseChatModel

__all__ = [
    "Model",
]

class Model:
    """Основной класс модели LLM"""
    def __init__(self, name : str, description : str, model : str | BaseChatModel):
        self.name = name
        self.description = description

        print(f"Инициализирована модель gpt\nИмя: {name}\nОписание: {description}")

        self.model = init_chat_model(model) if type(model) == str else model
