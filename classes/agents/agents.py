import sqlite3

from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph.state import CompiledStateGraph
from langchain_core.runnables import RunnableConfig

class Agent:
    """ИИ агент со всеми функциями"""

    def __init__(self, name : str, description : str, instructions : str, langchain_agent : CompiledStateGraph, checkpointer_path : str):

        self.name = name
        self.descripton = description

        self._agent = langchain_agent

        self.instructions = instructions

        self._conn = sqlite3.connect(checkpointer_path, check_same_thread=False)
        self._checkpointer = SqliteSaver(self._conn)
        langchain_agent.checkpointer = self._checkpointer

        self.chats = []
    
    def create_chat(self, name : str):
        if not name in self.chats:
            self.chats.append(name)
        return self.chats.index(name)

    def _ask_stream(self, text : str, chat_name : str):
        """Создает запрос к LLM и запускает функции"""
        chat_id = self.create_chat(chat_name)
        
        config: RunnableConfig = {"configurable": {"thread_id": str(chat_id+1)}}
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