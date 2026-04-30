from voice_assistent_core.agents import Agent
from langchain.chat_models import init_chat_model
from .tools import TOOLS
from .middlewares import *


class AlphaAgent(Agent):
    """ИИ агент Альфа со всеми функциями"""

    def __init__(self, model : str, model_provider : str, checkpointer_path : str, debug_checkpointer = False):
        self.model = init_chat_model(model, model_provider=model_provider)
        
        super().__init__(
            model=self.model,
            checkpointer_path=checkpointer_path,
            deep=False,
            debug_checkpointer = debug_checkpointer,
            tools=TOOLS,
            middleware=[
                SummarizationMiddleware(
                    self.model,
                    trigger=("messages", 20),
                    keep = ("messages", 10)
                ),
                dynamic_system_prompt,
                LongTermMiddleware()
            ]
        )
        

    def ask_stream(self, text : str, chat_id : int):
        """Создает запрос к LLM и запускает функции"""
        
        stream = super()._ask_stream(text, chat_id)

        for chunk in stream:
            if "type" in chunk.keys() and chunk["type"] == "updates":
                yield chunk["data"]