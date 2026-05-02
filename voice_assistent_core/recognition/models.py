import vosk
from os import path
import sounddevice as sd
from queue import Queue
import json

class VoskModel:
    """Распознаёт речь с помощью vosk
    Args:
        model_path: Путь к модели Vosk"""
    def __init__(self, model_path : str):
        """
        Args:
            model_path: Путь к модели Vosk"""
        self.__q = Queue()

        self.model = vosk.Model(model_path)
        self.rec = vosk.KaldiRecognizer(self.model, 16000)

    def __callback(self, indata, frames, time, status):
        self.__q.put(bytes(indata))

    def __init_stream(self):
        return sd.RawInputStream(samplerate=16000, blocksize=8000, device=None, dtype='int16',
                        channels=1, callback=self.__callback)
    
    def listen(self):
        """
        Запускает стрим и преобразует аудио в текст.
        Returns:
            Возвращает generator текста.
        """
        result = ""
        with self.__init_stream():
            while True:
                data = self.__q.get()
                if not self.rec.AcceptWaveform(data):
                    partial = json.loads(self.rec.PartialResult())["partial"]
                    result += partial
                    yield partial, result
                else:
                    return

__BUILTIN_MODELS = {
    "vosk" : VoskModel
}
def init_reco_model(name : str, *args, **kwargs):
    """Инициализирует модель по названию.

    Список моделей:
        'vosk' - VoskModel"""
    return __BUILTIN_MODELS[name](*args, **kwargs)