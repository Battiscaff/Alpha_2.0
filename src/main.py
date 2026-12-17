from voice_assistent_core.recognition import init_reco_model
from dotenv import load_dotenv
from app.alpha_agent import AlphaAgent
from app.config import Config
from voice_assistent_core.tts import init_tts_model
import flet as ft
import threading
import asyncio
from queue import Queue

config = Config()
stop_event = threading.Event()
def alpha_main_thread(q: Queue):
    q.put(("loading", "start"))
    agent = AlphaAgent(model=config["app"]["agent"]["model"],
                            model_provider=config["app"]["agent"]["model_provider"],
                            checkpointer_path=config["app"]["agent"]["checkpointer_path"],
                            weak_model=config["app"]["agent"]["weak_model"],
                            weak_provider=config["app"]["agent"]["weak_provider"],
                            debug_checkpointer=True)
        
    recognizer = init_reco_model(config["app"]["reco"]["model"], config["app"]["reco"]["args"])
    
    tts = init_tts_model(config["app"]["tts"]["model"], config["app"]["tts"]["args"])
    q.put(("loading", "finish"))

    while not stop_event.is_set():
            print("Слушаю:")
            q.put(("info", "alpha_listen"))
            reco_result = None
            for type, reco_result in recognizer.listen():
                if reco_result:
                    print(reco_result)
                    q.put(("reco_result", (type, reco_result)))
                if stop_event.is_set():
                    q.put(None)
                    return

            q.put(("info", "alpha_stream"))
            stream = agent.ask_stream(reco_result, config["app"]["agent"]["chat_id"])
            for chunk in stream:
                if "model" in chunk.keys():
                    for m in chunk["model"]["messages"]:
                        if m.content != "":
                            q.put(("message", m))
                            print(m.content)
                        for call in m.tool_calls:
                            q.put(("tool", call))
                            print(f"Вызвана функция: {call['name']}({call['args']})")
                if "tools" in chunk.keys():
                    for m in chunk["tools"]["messages"]:
                        q.put(("tool_result", m))
                        print(f"Результат функции {m.name}: {m.content}")

            if stop_event.is_set():
                q.put(None)
                return
            
            agent_result = m.content
    
            tts.run(agent_result)
    q.put(None)


BG = "#212121"
SIDEBAR = "#171717"
CARD = "#2B2B2B"
HOVER = "#353535"
TEXT = "#ECECEC"
MUTED = "#999999"
ACCENT = "#10A37F"


def main(page: ft.Page):
    page.title = "Alpha"
    #safe window closing
    
    async def window_event(e: ft.WindowEvent):
        if e.type == ft.WindowEventType.CLOSE:
            print("Приложение закрывается!")

            stop_event.set()

            await page.window.destroy()

    page.window.prevent_close = True
    page.window.on_event = window_event

    async def drain(q: Queue, worker: threading.Thread):
        """
        Читает очередь, не блокируя event loop Flet.
        Все изменения UI и page.update() выполняются в event loop.
        """
        while True:
            # queue.get() блокирующий, поэтому выполняем его в отдельном потоке.
            value = await asyncio.to_thread(q.get)

            if value is None:
                break

            event_type, content = value

            if event_type == "loading":
                print(f"loading {content}")

            elif event_type == "info":
                print(content)
                if content == "alpha_listen":
                    set_voice_state()
                elif content == "alpha_stream":
                    set_voice_state(responding=True)

            elif event_type == "reco_result":
                reco_type, transcript = content
                print(f"reco: {content}")

                if reco_type == "partial":
                    set_voice_state(transcript=transcript)
                else:
                    recognized_text.value = ""
                    chats[config["app"]["agent"]["chat_id"]]["messages"].append(
                        ("user", transcript)
                    )
                    render_messages()
                    set_voice_state(responding=True)

            elif event_type == "message":
                print(content.content)
                chats[config["app"]["agent"]["chat_id"]]["messages"].append(
                    ("assistant", content.content)
                )
                set_voice_state(responding=True)
                render_messages()

            # Важно: этот вызов выполняется в event loop, а не в worker thread.
            page.update()

        print("drain stops")
        await asyncio.to_thread(worker.join)
        page.update()

    #gui

    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = BG
    page.padding = 0
    page.spacing = 0
    page.window.width = 1200
    page.window.height = 800
    page.window.min_width = 700
    page.window.min_height = 500

    # -------------------------------
    # Данные для демонстрации интерфейса
    # -------------------------------

    chats = {
        config["app"]["agent"]["chat_id"] : {"title": "Новый голосовой ассистент", "messages": []}
    }

    # -------------------------------
    # Основные элементы
    # -------------------------------

    chat_messages = ft.Column(
        spacing=22,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
        horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
    )

    chat_title = ft.Text(
        chats[config["app"]["agent"]["chat_id"]]["title"],
        size=17,
        weight=ft.FontWeight.W_500,
        color=TEXT,
    )

    chat_list = ft.Column(spacing=4, scroll=ft.ScrollMode.AUTO, expand=True)

    content_area = ft.Container(expand=True)

    input_field = ft.Text(
        value="",
        bgcolor="transparent",
        color=TEXT,
        max_lines=5,
        expand=True,
        size=15,
    )

    # -------------------------------
    # Голосовой индикатор
    # -------------------------------

    recognized_text = ft.Text(
        "Говорите — я слушаю",
        color=MUTED,
        size=14,
        text_align=ft.TextAlign.CENTER,
    )
    voice_orb_size = 142

    voice_orb = ft.Container(
        content=ft.Icon(ft.Icons.MIC, size=48, color=TEXT),
        width=voice_orb_size,
        height=voice_orb_size,
        bgcolor=ACCENT,
        border_radius=1000,
        alignment=ft.Alignment.CENTER,
        animate=ft.Animation(420, ft.AnimationCurve.EASE_IN_OUT),
        shadow=ft.BoxShadow(
            blur_radius=28,
            spread_radius=2,
            color="#3310A37F",
            offset=ft.Offset(0, 5),
        ),
    )

    voice_overlay = ft.Container(
        content=ft.Column(
            [voice_orb, recognized_text],
            spacing=16,
            tight=True,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        expand=True,
        alignment=ft.Alignment.CENTER,
        padding=20,
        animate=ft.Animation(520, ft.AnimationCurve.EASE_IN_OUT),
    )

    def set_voice_state(transcript=None, responding=False):
        nonlocal voice_orb_size

        if responding:
            # Во время ответа освобождаем центр для текста диалога.
            voice_overlay.alignment = ft.Alignment(1, -1)
            voice_overlay.padding = ft.Padding.only(top=14, right=22)
            voice_orb_size = 76
            recognized_text.value = ""
        else:
            voice_overlay.alignment = ft.Alignment.CENTER
            voice_overlay.padding = 20
            if transcript:
                voice_orb_size = 166
                voice_orb.width = voice_orb_size
                voice_orb.height = voice_orb_size
                voice_orb.update()

                voice_orb_size = 142
                voice_orb.width = voice_orb_size
                voice_orb.height = voice_orb_size
                voice_orb.update()

                recognized_text.value = transcript
            else:
                voice_orb_size = 142
                recognized_text.value = "Говорите — я слушаю"

        voice_orb.width = voice_orb_size
        voice_orb.height = voice_orb_size
        voice_orb.content.size = 32 if responding else 48

    # -------------------------------
    # Отображение сообщений
    # -------------------------------

    def message_widget(role, message):
        is_user = role == "user"

        return ft.Row(
            alignment=(
                ft.MainAxisAlignment.END
                if is_user
                else ft.MainAxisAlignment.START
            ),
            controls=[
                ft.Container(
                    content=ft.Text(
                        message,
                        color=TEXT,
                        size=15,
                    ),
                    bgcolor=CARD,
                    padding=ft.Padding.symmetric(
                        horizontal=18,
                        vertical=12,
                    ),
                    border_radius=18,
                    width=None,
                )
            ],
        )

    def render_messages():
        chat_messages.controls.clear()

        for role, message in chats[config["app"]["agent"]["chat_id"]]["messages"]:
            chat_messages.controls.append(
                message_widget(role, message)
            )

        # Обновление страницы выполняет вызывающий код (в event loop).

    # -------------------------------
    # История чатов
    # -------------------------------

    def select_chat(index):
        config.set("app.agent.chat", index)
        
        chat_title.value = chats[index]["title"]

        render_messages()
        render_chat_list()

    def render_chat_list():
        chat_list.controls.clear()

        for chat_id, chat in chats.items():
            selected = chat_id == config["app"]["agent"]["chat_id"]

            chat_list.controls.append(
                ft.Container(
                    content=ft.Row(
                        controls=[
                            ft.Icon(
                                ft.Icons.CHAT_BUBBLE_OUTLINE,
                                size=17,
                                color=TEXT,
                            ),
                            ft.Text(
                                chat["title"],
                                size=13,
                                color=TEXT,
                                max_lines=1,
                                overflow=ft.TextOverflow.ELLIPSIS,
                                expand=True,
                            ),
                        ],
                        spacing=10,
                    ),
                    padding=12,
                    border_radius=9,
                    bgcolor=CARD if selected else "transparent",
                    on_click=lambda e, idx=chat_id: select_chat(idx),
                    ink=True,
                )
            )

        page.update()

    # -------------------------------
    # Создание нового чата
    # -------------------------------

    def new_chat(e):

        chats.insert(
            0,
            {"title": "Новый чат", "messages": []}
        )

        config.set("app.agent.chat_id", "yuguj")
        chat_title.value = "Новый чат"

        render_messages()
        render_chat_list()

    # -------------------------------
    # Отправка сообщения (демо UI)
    # -------------------------------

    def send_message(e=None):
        text = input_field.value.strip()

        if not text:
            return

        chats[config["app"]["agent"]["chat_id"]]["messages"].append(
            ("user", text)
        )

        if chats[config["app"]["agent"]["chat_id"]]["title"] == "Новый чат":
            chats[config["app"]["agent"]["chat_id"]]["title"] = text[:25]
            chat_title.value = text[:25]

        input_field.value = ""

        render_messages()
        render_chat_list()

    # -------------------------------
    # Переключение вкладок
    # -------------------------------

    # -------------------------------
    # Экран чата
    # -------------------------------

    def chat_screen():
        render_messages()

        return ft.Column(
            spacing=0,
            expand=True,
            controls=[
                ft.Container(
                    content=ft.Row(
                        controls=[
                            chat_title,
                            ft.Row(
                                controls=[
                                    ft.IconButton(
                                        ft.Icons.MORE_VERT,
                                        icon_color=MUTED,
                                        tooltip="Дополнительно",
                                    ),
                                ],
                            ),
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    ),
                    padding=ft.Padding.symmetric(horizontal=30, vertical=15),
                    border=ft.Border(
                        bottom=ft.BorderSide(1, "#333333")
                    ),
                ),

                ft.Container(
                    content=ft.Stack(
                        controls=[
                            ft.Container(
                                content=chat_messages,
                                width=760,
                                expand=True,
                                alignment=ft.Alignment.CENTER,
                            ),
                            voice_overlay,
                        ],
                        expand=True,
                    ),
                    expand=True,
                    padding=20,
                ),
            ],
        )

    # -------------------------------
    # Экран голосового ассистента
    # -------------------------------

    def voice_screen():
        return ft.Column(
            alignment=ft.MainAxisAlignment.CENTER,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            expand=True,
            spacing=25,
            controls=[
                ft.Text(
                    "Голосовой ассистент",
                    size=28,
                    weight=ft.FontWeight.BOLD,
                    color=TEXT,
                ),
                ft.Text(
                    "Общайтесь с ассистентом голосом",
                    color=MUTED,
                    size=14,
                ),
                ft.Container(
                    content=ft.Icon(
                        ft.Icons.MIC,
                        size=45,
                        color=TEXT,
                    ),
                    width=130,
                    height=130,
                    bgcolor=ACCENT,
                    border_radius=100,
                    alignment=ft.Alignment.CENTER,
                ),
                ft.Text(
                    "Ассистент готов к работе",
                    color=TEXT,
                    size=16,
                ),
                ft.Text(
                    "Здесь будет отображаться распознанная речь",
                    color=MUTED,
                    size=12,
                ),
                ft.Row(
                    alignment=ft.MainAxisAlignment.CENTER,
                    controls=[
                        ft.FilledButton(
                            "Начать прослушивание",
                            icon=ft.Icons.MIC,
                            style=ft.ButtonStyle(
                                bgcolor=ACCENT,
                                color="white",
                                padding=18,
                            ),
                        ),
                        ft.OutlinedButton(
                            "Остановить",
                            icon=ft.Icons.STOP,
                        ),
                    ],
                ),
            ],
        )

    # -------------------------------
    # Экран настроек
    # -------------------------------

    def settings_screen():
        return ft.Column(
            expand=True,
            scroll=ft.ScrollMode.AUTO,
            controls=[
                ft.Container(
                    content=ft.Column(
                        spacing=25,
                        controls=[
                            ft.Text(
                                "Настройки",
                                size=28,
                                weight=ft.FontWeight.BOLD,
                            ),

                            ft.Divider(color="#383838"),

                            ft.Text(
                                "Внешний вид",
                                size=18,
                                weight=ft.FontWeight.W_500,
                            ),

                            ft.Switch(
                                label="Тёмная тема",
                                value=True,
                                active_color=ACCENT,
                            ),

                            ft.Divider(color="#383838"),

                            ft.Text(
                                "Голосовой ассистент",
                                size=18,
                                weight=ft.FontWeight.W_500,
                            ),

                            ft.Dropdown(
                                label="Голос ассистента",
                                width=300,
                                value="default",
                                options=[
                                    ft.dropdown.Option(
                                        "default", "По умолчанию"
                                    ),
                                    ft.dropdown.Option(
                                        "voice1", "Голос 1"
                                    ),
                                    ft.dropdown.Option(
                                        "voice2", "Голос 2"
                                    ),
                                ],
                            ),

                            ft.Slider(
                                label="Громкость",
                                min=0,
                                max=100,
                                value=70,
                                divisions=10,
                                active_color=ACCENT,
                            ),

                            ft.Divider(color="#383838"),

                            ft.Text(
                                "О приложении",
                                size=18,
                                weight=ft.FontWeight.W_500,
                            ),

                            ft.Text(
                                "My AI Assistant\nВерсия 1.0.0",
                                color=MUTED,
                            ),
                        ],
                    ),
                    width=650,
                    padding=35,
                )
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        )

    # -------------------------------
    # Боковая панель
    # -------------------------------

    sidebar = ft.Container(
        width=260,
        bgcolor=SIDEBAR,
        padding=12,
        content=ft.Column(
            spacing=15,
            controls=[
                ft.Row(
                    controls=[
                        ft.Icon(
                            ft.Icons.AUTO_AWESOME,
                            color=ACCENT,
                            size=25,
                        ),
                        ft.Text(
                            "My Assistant",
                            size=18,
                            weight=ft.FontWeight.BOLD,
                            color=TEXT,
                        ),
                    ],
                    spacing=10,
                ),

                ft.Container(height=5),

                ft.OutlinedButton(
                    "Новый чат",
                    icon=ft.Icons.ADD,
                    on_click=new_chat,
                    style=ft.ButtonStyle(
                        color=TEXT,
                        side=ft.BorderSide(1, "#444444"),
                        padding=13,
                        shape=ft.RoundedRectangleBorder(radius=9),
                    ),
                    width=235,
                ),

                ft.Divider(color="#333333"),

                ft.Text(
                    "ИСТОРИЯ ЧАТОВ",
                    size=10,
                    color=MUTED,
                    weight=ft.FontWeight.BOLD,
                ),

                chat_list,

                ft.Divider(color="#333333"),

                ft.Container(
                    content=ft.Row(
                        controls=[
                            ft.CircleAvatar(
                                content=ft.Text("U", color="white"),
                                bgcolor=ACCENT,
                                radius=18,
                            ),
                            ft.Column(
                                controls=[
                                    ft.Text(
                                        "Пользователь",
                                        size=13,
                                        color=TEXT,
                                    ),
                                    ft.Text(
                                        "Личный ассистент",
                                        size=10,
                                        color=MUTED,
                                    ),
                                ],
                                spacing=2,
                            ),
                            ft.Container(expand=True),
                            ft.Icon(
                                ft.Icons.MORE_HORIZ,
                                color=MUTED,
                            ),
                        ],
                    ),
                    padding=8,
                ),
            ],
        ),
    )

    # -------------------------------
    # Запуск интерфейса
    # -------------------------------

    content_area.content = chat_screen()
    render_chat_list()

    page.add(
        ft.Row(
            controls=[
                sidebar,
                ft.Container(
                    content=content_area,
                    expand=True,
                    bgcolor=BG,
                ),
            ],
            spacing=0,
            expand=True,
        )
    )

    # Запускаем распознавание только после создания всех UI-контролов.
    queue = Queue()
    worker = threading.Thread(
        target=alpha_main_thread,
        args=(queue,),
        daemon=True,
    )
    worker.start()
    page.run_task(drain, queue, worker)


if __name__ == "__main__":
    load_dotenv()
    try:
        ft.run(main)
    except KeyboardInterrupt:
        print("Exit")
"""
def main():
    agent = AlphaAgent(model=config["app"]["agent"]["model"],
                       model_provider=config["app"]["agent"]["model_provider"],
                       checkpointer_path=config["app"]["agent"]["checkpointer_path"],
                       weak_model=config["app"]["agent"]["weak_model"],
                       weak_provider=config["app"]["agent"]["weak_provider"],
                       debug_checkpointer=True)

    recognizer = init_reco_model(config["app"]["reco"]["model"], config["app"]["reco"]["args"])

    tts = init_tts_model(config["app"]["tts"]["model"], config["app"]["tts"]["args"])

    while True:
        print("Слушаю:")
        reco_result = None
        for reco_result in recognizer.listen():
            #if reco_result:
            #    print(reco_result, flush=True)
            pass

        stream = agent.ask_stream(reco_result, config["app"]["agent"]["chat_id"])
        for chunk in stream:
            if "model" in chunk.keys():
                for m in chunk["model"]["messages"]:
                    if m.content != "":
                        print(m.content)
                    for call in m.tool_calls:
                        print(f"Вызвана функция: {call['name']}({call['args']})")
            if "tools" in chunk.keys():
                for m in chunk["tools"]["messages"]:
                    print(f"Результат функции {m.name}: {m.content}")
        
        agent_result = m.content

        #tts.run(agent_result)

    

if __name__ == "__main__":
    load_dotenv()
    try:
        main()
    except KeyboardInterrupt:
        print("Exit")
"""