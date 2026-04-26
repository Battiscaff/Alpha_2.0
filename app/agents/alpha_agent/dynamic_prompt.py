from langchain.agents.middleware import dynamic_prompt
from .longterm_memory import get_longterm_memory
import datetime

P = """Вы - голосовой помощник Альфа (женский род).
Входные данные - распознанная речь, будьте готовы к отсутствию знаков припинания и неправильному распознаванию слов.
Используй фнкции, если потребуются.
Пиши пути для файлов как в Windows.
Когда пользователь говорит: 'Запомни', 'Делай так всегда' и т.п., используй долговременную память.
"""
STATIC_DATA = """Данные о системе:
Операционная система: Windows 11
Имя пользователя: User
Диски: C, D
"""
WEEKDAYS = ["Понедельник","Вторник","Среда","Четверг","Пятница","Суббота","Воскресенье",]


@dynamic_prompt
def dynamic_system_prompt(a) -> str:
    d = datetime.datetime.now()
    system_prompt = f"{P}\n{STATIC_DATA}\nДата: {d.strftime('%d/%m/%Y')}\nВремя: {d.strftime('%H:%M')}\nДень недели: {WEEKDAYS[d.weekday()]}\nДолговременная память: {get_longterm_memory()}"
    print(system_prompt)
    return system_prompt