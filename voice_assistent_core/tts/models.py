from gtts import gTTS
from .player import play_mp3
from .filter import filter
import threading
import io

class Model:
    """Базовый класс модели TTS"""
    
    def run(self, w):
        """Запускает поток для воспроизведения аудио
        Args:
            w: Target функция потока"""
        t = threading.Thread(target=w)
        t.start()

class GttsModel(Model):
    """Воспроизводит текст с помощью gTTS"""
    
    def run(self, text : str, lang : str = "ru"):
        """Воспроизводит текст с помощью gTTS
        Args:
            text: Воспроизводимый текст
            lang (optional): Язык текста (По умолчанию ru)"""
        def w():
            b = io.BytesIO()
            gTTS(filter(text), lang = lang).write_to_fp(b)
            b.seek(0)
            play_mp3(b)

        super().run(w)

__BUILTIN_MODELS = {
    "gtts" : GttsModel
}
def init_tts_model(model_name : str) -> Model:
    """Инициализирует модель по названию.

    Список моделей:
        'gtts' - GttsModel"""
    return __BUILTIN_MODELS[model_name]()
