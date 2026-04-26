import io
from pydub import AudioSegment
from pydub.playback import play


def play_mp3(b : io.BytesIO):
    song = AudioSegment.from_file(b, format="mp3")
    play(song)