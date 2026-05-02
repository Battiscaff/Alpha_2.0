import sqlite3

from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.checkpoint.memory import InMemorySaver
from langchain_core.runnables import RunnableConfig
from langgraph.types import Command

from langchain.agents import create_agent
from deepagents import create_deep_agent
from langchain.chat_models import BaseChatModel


class Agent:
    """ИИ агент со всеми функциями
    Args:
        model: Модель для запросов (init_model)
        checkpointer_path: Путь к файлу для сохранения памяти агента
        deep (optional): Если True, создает агента с доп-функциями. Подробнее здесь: https://docs.langchain.com/oss/python/deepagents/overview
        debug_ckeckpointer: Если True, память агента сохраняется в оперативку. Полезно при дебаггинге без затраты токенов на память.
        **kwargs: Аргументы create_agent из langchain, подробнее здесь: https://docs.langchain.com/oss/python/langchain/agents"""

    def __init__(self, model : BaseChatModel, checkpointer_path : str, deep : bool = False, debug_checkpointer = False, **kwargs):
        """
        Args:
            model: Модель для запросов (init_model)
            checkpointer_path: Путь к файлу для сохранения памяти агента
            deep (optional): Если True, создает агента с доп-функциями. Подробнее здесь: https://docs.langchain.com/oss/python/deepagents/overview
            debug_ckeckpointer: Если True, память агента сохраняется в оперативку. Полезно при дебаггинге без затраты токенов на память.
            **kwargs: Аргументы create_agent из langchain, подробнее здесь: https://docs.langchain.com/oss/python/langchain/agents"""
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

    def _ask_stream(self, input : str | Command, chat_id : str):
        """Создает запрос к LLM и запускает функции
        Args:
            input: Текст запроса к LLM, или Langgraph комманда (https://reference.langchain.com/python/langgraph/types/Command)
            chat_id: Название чата с LLM"""
        if isinstance(input, str):
            content = {"messages" : [{"role" : "user", "content" : input}]}
        elif isinstance(input, Command):
            content = input
        
        config: RunnableConfig = {"configurable": {"thread_id": chat_id}}
        stream = self._agent.stream(
            content,
            config,
            stream_mode="updates",
            version="v2",
        )

        for chunk in stream:
            yield chunk