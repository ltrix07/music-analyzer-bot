from typing import List

NOTE_NAMES_SHARP = ["C", "C#", "D", "D#", "E", "F",
                    "F#", "G", "G#", "A", "A#", "B"]


MAJOR_SCALE_STEPS = [0, 2, 4, 5, 7, 9, 11]
MINOR_SCALE_STEPS = [0, 2, 3, 5, 7, 8, 10]


def _normalize_note_name(name: str) -> str:
    """Simple normalizer: capitalize and unify flats to sharps where possible."""
    name = name.strip().upper().replace("♯", "#").replace("BEMOL", "B")

    flat_to_sharp = {
        "DB": "C#",
        "EB": "D#",
        "GB": "F#",
        "AB": "G#",
        "BB": "A#",
    }
    if name in flat_to_sharp:
        return flat_to_sharp[name]
    return name


def _note_index(root: str) -> int:
    root_norm = _normalize_note_name(root)
    if root_norm not in NOTE_NAMES_SHARP:
        return 0
    return NOTE_NAMES_SHARP.index(root_norm)


def build_scale(root: str, mode: str) -> List[str]:
    """
    Build diatonic scale (7 notes) for given root and mode.
    mode: "major" or "minor"
    """
    idx = _note_index(root)
    if mode.lower() == "major":
        steps = MAJOR_SCALE_STEPS
    else:
        steps = MINOR_SCALE_STEPS

    scale = []
    for s in steps:
        note_idx = (idx + s) % 12
        scale.append(NOTE_NAMES_SHARP[note_idx])
    return scale


def _build_triads(scale: List[str], mode: str) -> List[str]:
    """
    Build simple triads (chord names) from scale degrees.
    Return list of length 7: I..VII or i..vii°
    """
    chords = []

    if mode.lower() == "major":
        # I   ii   iii  IV   V   vi   vii°
        qualities = ["", "m", "m", "", "", "m", "dim"]
    else:
        # natural minor (simplified)
        # i  ii°  III  iv   v   VI   VII
        qualities = ["m", "dim", "", "m", "m", "", ""]

    for i, note in enumerate(scale):
        q = qualities[i]
        if q == "dim":
            # Для упрощения: будем писать просто m(b5) like Bm(b5)
            chords.append(f"{note}m(b5)")
        elif q == "m":
            chords.append(f"{note}m")
        else:
            chords.append(note)

    return chords


def _roman_to_degree(roman: str, mode: str) -> int:
    """
    Convert roman numeral to scale degree index (0-based).
    Supports I..VII / i..vii.
    """
    roman = roman.strip()

    mapping = {
        "I": 0, "II": 1, "III": 2, "IV": 3,
        "V": 4, "VI": 5, "VII": 6,
        "i": 0, "ii": 1, "iii": 2, "iv": 3,
        "v": 4, "vi": 5, "vii": 6,
    }

    base = roman.replace("°", "").replace("dim", "")

    if base not in mapping:
        # fallback на тонику
        return 0

    return mapping[base]


def _get_progression_templates(mode: str) -> List[str]:
    """
    Return a list of roman numeral progressions for the given mode.
    """
    mode = mode.lower()
    if mode == "major":
        return [
            "I-V-vi-IV",
            "vi-IV-I-V",
            "I-vi-IV-V",
            "I-IV-V-IV",
            "ii-V-I",
        ]
    else:
        # minor
        return [
            "i-VI-III-VII",
            "i-iv-VI-V",
            "i-VII-VI-V",
            "i-iv-v",
            "i-VI-VII",
        ]


def make_progressions(root: str, mode: str, limit: int = 3) -> List[str]:
    """
    Generate chord progressions for given key (root + mode).

    Args:
        root: e.g. "F#", "C", "A"
        mode: "major" or "minor"
        limit: how many progressions to return

    Returns:
        List of strings, e.g. ["F#m - D - A - E", ...]
    """
    scale = build_scale(root, mode)
    triads = _build_triads(scale, mode)

    templates = _get_progression_templates(mode)
    if limit < len(templates):
        templates = templates[:limit]

    result = []
    for tmpl in templates:
        roman_chords = tmpl.split("-")
        chord_names = []
        for r in roman_chords:
            degree = _roman_to_degree(r, mode)
            chord_names.append(triads[degree])
        result.append(" - ".join(chord_names))

    return result
