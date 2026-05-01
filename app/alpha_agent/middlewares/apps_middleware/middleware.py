from langchain.tools import tool
from langchain.agents.middleware.types import AgentMiddleware
from langchain.agents import create_agent
from langchain.chat_models import BaseChatModel
import os
from pydantic import BaseModel
from win32com.client import Dispatch
import psutil
import subprocess

class AppsResponce(BaseModel):
    index: int

class AppsMiddleware(AgentMiddleware):
    def __init__(self, model : BaseChatModel):
        self.agent = create_agent(
            system_prompt="Отвечай чётко индексом найденного совпадения, просто числом без других символов. Если совпадения не найдены, верни -1",
            model = model,
        )
        super().__init__()

        self.apps = self.find_all_apps()

        @tool
        def open_app(name : str):
            """Открыть приложение по примерному названию
            Args:
                name: Примерное название приложения"""
            
            appstext = "\n".join([f"{a}. {self.apps[a][0]}" for a in range(len(self.apps))])
            ai_prompt = f"Найди приложение по совпадению имени: {name}\nИз этих приложений: {appstext}"

            res = self.agent.invoke(
                {"messages": [{"role": "user", "content": ai_prompt}]}
            )

            answer = None
            for c in res["messages"][-1].content_blocks:
                if c["type"] == "text":
                    answer = c["text"]
                    print(answer)
            
            if not answer: return f"Программа {name} не найдена!"

            try:
                app_index = int(answer)
            except Exception as e:
                print(e)
                return f"Программа {name} не найдена!"
            if app_index != -1:
            
                try:
                    app = self.apps[app_index]
                except IndexError as e:
                    print(e)
                    return f"Программа {name} не найдена!"

                subprocess.Popen([app[1]])
                return f"Открыта программа: {app[0]}"
            else:
                return f"Программа {name} не найдена!"
        @tool
        def close_app(name : str):
            """Завершить процесс (программу) по примерному названию
            Args:
                name: Примерное название процесса
                """
            processes = self.find_all_processes()
            
            proctext = "\n".join([f"{p}. {processes[p].name()}" for p in range(len(processes))])
            ai_prompt = f"Найди процесс по совпадению имени: {name}\nИз этих процессов: {proctext}"

            res = self.agent.invoke(
                {"messages": [{"role": "user", "content": ai_prompt}]}
            )

            for c in res["messages"][-1].content_blocks:
                if c["type"] == "text":
                    answer = c["text"]
                    print(answer)
            
            if not answer: return f"Процесс {name} не найден!"

            try:
                pr_index = int(answer)
            except Exception as e:
                print(e)
                return f"Процесс {name} не найден!"
            
            try:
                process = processes[pr_index]
                process.terminate()
            except Exception as e:
                print(e)
                return f"Ошибка при закрытии процесса!"

        self.close_app = close_app
        self.open_app = open_app
        self.tools = [self.open_app, self.close_app]

    def before_agent(self, state, runtime):
        #Обновить список приложений
        self.apps = self.find_all_apps()
        return super().before_agent(state, runtime)

    def find_all_apps(self) -> list[tuple[str]]:
        shell = Dispatch("WScript.Shell")

        start_menu = [
            r"C:\ProgramData\Microsoft\Windows\Start Menu\Programs",
            os.path.expandvars(r"%APPDATA%\Microsoft\Windows\Start Menu\Programs")
        ]

        programs = []

        for folder in start_menu:
            for root, dirs, files in os.walk(folder):
                for file in files:
                    filename = file.split(".")[0]
                    if file.lower().endswith(".lnk"):
                        path = os.path.join(root, file)
                        shortcut = shell.CreateShortcut(path)
                        target = shortcut.Targetpath
                        
                        if target.lower().endswith(".exe"):
                            programs.append((filename, target))

        return sorted(programs, key = lambda i: i[0])

    def find_all_processes(self) -> list[psutil.Process]:
        processes = []
        # Итерируемся по всем запущенным процессам
        for proc in psutil.process_iter(['pid', 'name', 'username']):
            try:
                processes.append(proc)
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess) as e:
                print(e)
        return sorted(processes, key = lambda p: p.name())