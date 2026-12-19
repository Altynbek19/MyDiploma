import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory


def transcribe_audio(audio_path):
    model_path = Path.home() / "whisper-models" / "ggml-small.en.bin"

    with TemporaryDirectory() as directory:
        wav_path = Path(directory) / "recording.wav"
        output_path = Path(directory) / "transcript"

        subprocess.run(
            [
                "ffmpeg", "-nostdin", "-loglevel", "error",
                "-i", str(audio_path), "-vn",
                "-ar", "16000", "-ac", "1",
                "-c:a", "pcm_s16le", str(wav_path),
            ],
            check=True,
            capture_output=True,
            timeout=120,
        )

        subprocess.run(
            [
                "whisper-cli", "-m", str(model_path),
                "-f", str(wav_path), "-l", "en",
                "-otxt", "-of", str(output_path),
            ],
            check=True,
            capture_output=True,
            timeout=180,
        )

        return output_path.with_suffix(".txt").read_text(encoding="utf-8").strip()