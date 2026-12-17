import vosk
from os import path
import sounddevice as sd
from queue import Queue
import json

class VoskModel:
    """Распознаёт речь с помощью vosk
    Args:
        model_path: Путь к модели Vosk"""
    def __init__(self, wakeword : str, model_path : str):
        """
        Args:
            model_path: Путь к модели Vosk"""
        self.__q = Queue()
        self.wakeword = wakeword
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

        result = None
        with self.__init_stream():
            while True:
                data = self.__q.get()
                if not self.rec.AcceptWaveform(data):
                    result = json.loads(self.rec.PartialResult())["partial"]
                    print(1)
                    if result == "": result = None
                    yield "partial", result
                elif result and self.wakeword.lower() in result:
                    print(2)
                    yield "full", result
                    result = None
                    self.rec.Reset()
                    break
                elif result:
                    print(3)
                    result = None
                    self.rec.Reset()
__BUILTIN_MODELS = {
    "vosk" : VoskModel
}
def init_reco_model(name : str, kwargs : dict[str:any]):
    """Инициализирует модель по названию.

    Список моделей:
        'vosk' - VoskModel"""
    return __BUILTIN_MODELS[name](**kwargs)