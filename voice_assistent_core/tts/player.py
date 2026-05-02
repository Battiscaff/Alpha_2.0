import io
from pydub import AudioSegment
from pydub.playback import play


def play_mp3(b : io.BytesIO):
    """Воспроизводит mp3 файл из BytesIo
    Args:
        b: BytesIo объект для воспроизведения"""
    song = AudioSegment.from_file(b, format="mp3")
    play(song)