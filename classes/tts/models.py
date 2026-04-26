from gtts import gTTS
from .player import play_mp3
import threading
import io

class Model:
    """Базовый класс модели TTS"""

    def __init__(self, name : str, description : str):
        self.name = name
        self.description = description
    
    def run(w):
        t = threading.Thread(target=w)
        t.start()

class GttsModel(Model):
    def __init__(self, name, description):
        super().__init__(name,description)
    
    def run(self, text : str, lang : str = "ru"):
        def w():
            b = io.BytesIO()
            gTTS(text, lang = lang).write_to_fp(b)
            b.seek(0)
            play_mp3(b)

        super().run(w)