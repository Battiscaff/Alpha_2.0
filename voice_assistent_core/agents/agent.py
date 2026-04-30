import sqlite3

from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.checkpoint.memory import InMemorySaver
from langchain_core.runnables import RunnableConfig

from langchain.agents import create_agent
from deepagents import create_deep_agent
from langchain.chat_models import BaseChatModel


class Agent:
    """ИИ агент со всеми функциями"""

    def __init__(self, model : BaseChatModel, checkpointer_path : str, deep : bool = False, debug_checkpointer = False, **kwargs):

        if deep:
            self._agent = create_deep_agent(
            model=model,
            **kwargs
            )
        else:
            self._agent = create_agent(
            model=model,
            **kwargs
            )
        if not debug_checkpointer:
            self._conn = sqlite3.connect(checkpointer_path, check_same_thread=False)
            self._checkpointer = SqliteSaver(self._conn)
        else:
            self._checkpointer = InMemorySaver()
        self._agent.checkpointer = self._checkpointer

    def _ask_stream(self, text : str, chat_id : int):
        """Создает запрос к LLM и запускает функции"""
        
        config: RunnableConfig = {"configurable": {"thread_id": str(chat_id)}}
        stream = self._agent.stream(
            {"messages" : [{"role" : "user", "content" : text}]},
            config,
            stream_mode="updates",
            version="v2",
        )

        for chunk in stream:
            yield chunk

    def __delete__(self, instance):
        self._conn.close()