import librosa
import numpy as np

from services.key_detection import detect_key
from utils.chords import make_progressions


def analyze_track(path) -> str:
    # Load audio
    y, sr = librosa.load(path, sr=44100, mono=True)

    # BPM
    tempo, _ = librosa.beat.beat_track(y=y, sr=sr)

    # tempo может быть float или np.ndarray → приводим к float
    if isinstance(tempo, (np.ndarray, list)):
        try:
            tempo_val = float(tempo.item())
        except Exception:
            tempo_val = float(tempo[0])
    else:
        tempo_val = float(tempo)

    duration = librosa.get_duration(y=y, sr=sr)
    minutes = int(duration // 60)
    seconds = int(duration % 60)

    key_root, mode, confidence = detect_key(y, sr)

    progressions = make_progressions(key_root, mode)

    if tempo_val < 80:
        character = "Slow, suitable for ballads or ambient styles"
    elif tempo_val < 120:
        character = "Moderate, suitable for pop or hip-hop"
    else:
        character = "Energetic, suitable for dance or electronic styles"

    lines = [
        "🎼 Track Analysis",
        "",
        f"• Duration: {minutes}:{seconds:02d}",
        f"• Estimated Tempo: <b>{round(tempo_val)} BPM</b>",
        f"• Key (approx): <b>{key_root} {mode}</b>",
        f"• Key confidence: {confidence:.2f}",
        "",
        "🔁 Track Character:",
        f"• {character}",
        "",
        "🎹 Suggested Chord Progressions:",
    ]

    for i, prog in enumerate(progressions, start=1):
        lines.append(f"{i}) {prog}")

    lines.append("")
    lines.append("Send me another track if you want to analyze more!")

    return "\n".join(lines)
