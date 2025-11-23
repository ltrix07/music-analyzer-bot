import numpy as np
import librosa


KEY_NAMES_MAJOR = ["C", "C#", "D", "D#", "E", "F",
                   "F#", "G", "G#", "A", "A#", "B"]
KEY_NAMES_MINOR = ["C", "C#", "D", "D#", "E", "F",
                   "F#", "G", "G#", "A", "A#", "B"]


_MAJOR_PROFILE = np.array([
    6.35, 2.23, 3.48, 2.33, 4.38, 4.09,
    2.52, 5.19, 2.39, 3.66, 2.29, 2.88
])

_MINOR_PROFILE = np.array([
    6.33, 2.68, 3.52, 5.38, 2.60, 3.53,
    2.54, 4.75, 3.98, 2.69, 3.34, 3.17
])


def _normalize(vec: np.ndarray) -> np.ndarray:
    """L2-normalize a vector to unit length."""
    norm = np.linalg.norm(vec)
    if norm == 0:
        return vec
    return vec / norm


def _build_key_profiles():
    """
    Build 24 key profiles (12 major + 12 minor),
    each is a rotated version of the base profile.
    """
    major_profiles = []
    minor_profiles = []

    base_major = _normalize(_MAJOR_PROFILE)
    base_minor = _normalize(_MINOR_PROFILE)

    for i in range(12):
        major_profiles.append(np.roll(base_major, i))
        minor_profiles.append(np.roll(base_minor, i))

    return np.array(major_profiles), np.array(minor_profiles)


_MAJOR_PROFILES, _MINOR_PROFILES = _build_key_profiles()


def detect_key(y, sr) -> tuple[str, str, float]:
    """
    Detect musical key of the given audio signal.

    Returns:
        (key_root, mode, confidence)
        key_root: e.g. "F#"
        mode: "major" or "minor"
        confidence: float in [0, 1] (rough indicator)
    """
    chroma = librosa.feature.chroma_cqt(y=y, sr=sr)
    chroma_mean = chroma.mean(axis=1)

    chroma_vec = _normalize(chroma_mean)

    major_scores = _MAJOR_PROFILES @ chroma_vec
    minor_scores = _MINOR_PROFILES @ chroma_vec

    best_major_idx = int(np.argmax(major_scores))
    best_minor_idx = int(np.argmax(minor_scores))

    best_major_score = float(major_scores[best_major_idx])
    best_minor_score = float(minor_scores[best_minor_idx])

    if best_major_score >= best_minor_score:
        key_root = KEY_NAMES_MAJOR[best_major_idx]
        mode = "major"
        best_score = best_major_score
        confidence = max(0.0, min(best_score, 1.0))
    else:
        key_root = KEY_NAMES_MINOR[best_minor_idx]
        mode = "minor"
        best_score = best_minor_score
        confidence = max(0.0, min(best_score, 1.0))

    return key_root, mode, confidence
