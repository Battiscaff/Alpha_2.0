from langchain.tools import tool
from langchain.agents.middleware.types import AgentMiddleware
from langchain.agents import create_agent
from langchain.chat_models import BaseChatModel

from ddgs import DDGS
import requests
from bs4 import BeautifulSoup

#TODO Решить проблему с лимитом токенов
class WebsearchMiddleware(AgentMiddleware):
    def invoke_model(self, request : str, text : str) -> str:
        res = self.agent.invoke(
                {"messages": [{"role": "user", "content": f"Запрос: {request}\n\nТекст сайта:\n{text}"}]}
            )

        answer = None
        for c in res["messages"][-1].content_blocks:
            if c["type"] == "text":
                answer = c["text"]
        
        return answer
    
    def parse_web_text(self, content : bytes) -> str | None:
        soup = BeautifulSoup(content, "html.parser")
        
        text = soup.text

        if len(text) > 30000:
            return None

        return text
        

    def __init__(self, model : BaseChatModel):
        self.duck = DDGS()
        self.agent = create_agent(
            model,
            system_prompt="""Найди в тексте сайта основную информацию, что упоминается в запросе."""
        )
        @tool
        def websearch(request : str, max_results : int = 5) -> str:
            """Найти в интернете информацию по запросу. Используйте, когда информация нужна вам (для размышлений), а не пользователю.
            Args: 
                request: Текст запроса
                max_results (optional): Максимальное кол-во результатов поиска (по умолчанию 5)
            Returns:
                Найденная информация"""
            
            results = self.duck.text(request, max_results=max_results)
            ai_input = []

            for r in results:
                try:
                    res = requests.get(r["href"], timeout=1)
                except Exception as e:
                    print(e)
                    continue
                except:
                    continue
                
                text = self.parse_web_text(res.content)

                if text == None: continue
                
                try:
                    answer = self.invoke_model(request, text)
                except Exception as e:
                    print(e)
                    continue
                
                if answer==None: continue

                ai_input.append(f"{r['href']}:\n{answer}")
            
            return "\n\n".join(ai_input)


                

        self.websearch = websearch
        self.tools = [websearch]

        super().__init__()