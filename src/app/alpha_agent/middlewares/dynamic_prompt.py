from langchain.agents.middleware import dynamic_prompt
from app.config import Config
from .longterm_memory import get_longterm_memory
import datetime

WEEKDAYS = ["Понедельник","Вторник","Среда","Четверг","Пятница","Суббота","Воскресенье",]
config = Config()

@dynamic_prompt
def dynamic_system_prompt(a) -> str:
    d = datetime.datetime.now()
    prompt = config["alpha_agent"]["prompt"]["system_prompt"]
    static_data = config["alpha_agent"]["prompt"]["static_data"]
    system_prompt = f"{prompt}\n{static_data}\nДата: {d.strftime('%d/%m/%Y')}\nВремя: {d.strftime('%H:%M')}\nДень недели: {WEEKDAYS[d.weekday()]}\nДолговременная память:\n{get_longterm_memory()}"
    print(system_prompt)
    return system_prompt