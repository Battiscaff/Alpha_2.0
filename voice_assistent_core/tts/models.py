from gtts import gTTS
from .player import play_mp3
import threading
import io

class Model:
    """Базовый класс модели TTS"""
    
    def run(self, w):
        t = threading.Thread(target=w)
        t.start()

class GttsModel(Model):
    
    def run(self, text : str, lang : str = "ru"):
        def w():
            b = io.BytesIO()
            gTTS(text, lang = lang).write_to_fp(b)
            b.seek(0)
            play_mp3(b)

        super().run(w)

__BUILTIN_MODELS = {
    "gtts" : GttsModel
}
def init_tts_model(model_name : str) -> Model:
    return __BUILTIN_MODELS[model_name]()
