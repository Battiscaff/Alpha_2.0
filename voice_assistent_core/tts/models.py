from gtts import gTTS
from .player import play_mp3
from .filter import filter
import threading
import io
from elevenlabs.client import ElevenLabs
from elevenlabs.play import play
import os
import dotenv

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

class ElevenLabsModel(Model):
    """TTS с помощью Elevenlabs"""
    def __init__(self, voice_id : str, model_id : str ="eleven_v3"):
        self.voice_id = voice_id
        self.model_id = model_id
        self.elevenlabs = ElevenLabs(
        api_key=os.getenv("ELEVENLABS_API_KEY"),
        )

        super().__init__()
    
    def run(self, text : str):
        def w():
            audio = self.elevenlabs.text_to_speech.convert(
            text=text,
            voice_id=self.voice_id, 
            model_id=self.model_id,
            output_format="mp3_44100_128",
            )

            play(audio)
        
        super().run(w)

__BUILTIN_MODELS = {
    "gtts" : GttsModel,
    "elevenlabs" : ElevenLabsModel
}
def init_tts_model(model_name : str, kwargs : dict[str:any]) -> Model:
    """Инициализирует модель по названию.

    Список моделей:
        'gtts' - GttsModel
        'elevenlabs' - ElevenLabsModel"""
    return __BUILTIN_MODELS[model_name](**kwargs)