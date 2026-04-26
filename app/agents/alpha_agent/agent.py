from classes.agents.models import Model
from classes.agents import Agent
from langchain.agents import create_agent
from deepagents import create_deep_agent
from langchain.agents.middleware import SummarizationMiddleware

from .dynamic_prompt import dynamic_system_prompt


class AlphaAgent(Agent):
    """ИИ агент Альфа со всеми функциями"""

    def __init__(self, name : str, description : str, instructions : str, model : Model, tools : list, deep = False):

        self.name = name
        self.instructions = instructions
        self.model = model

        if deep:
            agent = create_deep_agent(
            model=model.model,
            name = name,
            tools=tools,
            middleware=[dynamic_system_prompt, 
            SummarizationMiddleware(
                model = model.model,
                trigger=("messages", 20),
                keep=("messages", 10),
            )]
            )
        else:
            agent = create_agent(
            model=model.model,
            name = name,
            tools=tools,
            middleware=[dynamic_system_prompt, 
            SummarizationMiddleware(
                model = model.model,
                trigger=("messages", 20),
                keep=("messages", 10),
            )]
            )
        
        super().__init__(name, description, instructions, agent, f"{name}.db")
        

    def ask_stream(self, text : str, chat_name : str):
        """Создает запрос к LLM и запускает функции"""
        
        stream = super()._ask_stream(text, chat_name)

        for chunk in stream:
            if "type" in chunk.keys() and chunk["type"] == "updates":
                yield chunk["data"]