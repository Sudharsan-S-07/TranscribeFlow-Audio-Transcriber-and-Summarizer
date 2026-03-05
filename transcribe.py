import whisper
import subprocess
model = whisper.load_model("base")

def transcribe_audio(file_path):
    result = model.transcribe(file_path, language="en")
    return result["text"]

def preprocess_audio(input_path, output_path):
    subprocess.call([
        "ffmpeg",
        "-y",
        "-i", input_path,
        "-vn",
        "-acodec", "pcm_s16le",
        "-ar", "16000",
        "-ac", "1",
        "-af", "loudnorm",
        output_path
    ])