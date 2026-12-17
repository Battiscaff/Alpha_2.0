from voice_assistent_core.agents import Agent
from langchain.chat_models import init_chat_model
from langgraph.types import Command
from .tools import TOOLS
from .middlewares import *
from ..config import Config

config = Config()


class AlphaAgent(Agent):
    """ИИ агент Альфа со всеми функциями
    Args:
        model: Название модели провайдера (model_provider)
        model_provider: Провайдер модели
        checkpointer_path: Путь к памяти модели
        weak_model (optional):  Название слабой модели (для Middleware)
        weak_provider (optional): Провайдер слабой модели
        debug_checkpointer (optional): Если True, память модели сохраняется в ОЗУ. Полезно для дебаггинга."""

    def __init__(self, model : str, model_provider : str,  checkpointer_path : str, weak_model : str | None = None, weak_provider : str | None = None, debug_checkpointer = False):
        """
        Args:
            model: Название модели провайдера (model_provider)
            model_provider: Провайдер модели
            checkpointer_path: Путь к памяти модели
            weak_model (optional):  Название слабой модели (для Middleware)
            weak_provider (optional): Провайдер слабой модели
            debug_checkpointer (optional): Если True, память модели сохраняется в ОЗУ. Полезно для дебаггинга."""
            
        self.model = init_chat_model(model, model_provider=model_provider)

        if weak_model is None or weak_provider is None:
            weak_model = model
            weak_provider = model_provider
        self.weak_model = init_chat_model(weak_model, model_provider=weak_provider)
        
        super().__init__(
            model=self.model,
            checkpointer_path=checkpointer_path,
            deep=False,
            debug_checkpointer = debug_checkpointer,
            tools=TOOLS,
            middleware=[
                SummarizationMiddleware(
                    self.weak_model,
                    trigger=("messages", 20),
                    keep = ("messages", 10)
                ),
                dynamic_system_prompt,
                LongTermMiddleware(), 
                AppsMiddleware(
                    self.weak_model
                ),
                HumanInTheLoopMiddleware(
                    config["alpha_agent"]["interrupt"][config["app"]["agent"]["interrupt_mode"]]
                ),
                WebsearchMiddleware(
                    self.weak_model
                )
            ]
        )

    def ask_stream(self, content : str | Command, chat_id : str):
        """Создает запрос к LLM и запускает функции
        Args:
            content: Текст запроса или команда Langgraph (https://reference.langchain.com/python/langgraph/types/Command)
            chat_id: Название чата с LLM"""
        
        stream = super()._ask_stream(content, chat_id)

        for chunk in stream:
            if "type" in chunk.keys() and chunk["type"] == "updates":
                data = chunk["data"]
                yield data

                if "__interrupt__" in data.keys():
                    for i in data["__interrupt__"]:
                        print(i.value["action_requests"][0]["description"])
                        action = input("A (approve) / r (reject): ")
                        if action == "A":
                            s = self.ask_stream(
                                Command(resume={"decisions": [{"type": "approve"}]}),
                                chat_id
                            )
                            for c in s:
                                yield c
                        elif action.lower() == "r":
                            message = input("Введите текст исправления")
                            s = self.ask_stream(
                                Command(resume={"decisions": [{
                                    "type": "reject",
                                    "message" : message
                                }]}),
                                chat_id
                            )
                            for c in s:
                                yield c



