from faster_whisper import WhisperModel
from pathlib import Path

def transcribe_file(model: WhisperModel, file_path: Path) -> str:
    segments, _ = model.transcribe(
        str(file_path),
        beam_size=5,
        language=None,
        vad_filter=True,
        temperature=0.0
    )
    return "\n".join(seg.text.strip() for seg in segments)
