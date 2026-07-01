# Music Analyzer Telegram Bot 🎧🎹

Telegram bot that analyzes music tracks: it detects BPM, musical key, basic track character, and suggests chord progressions that match the song.

Send the bot an audio file or a voice message — it will reply with a structured analysis.

---

## Features

- 📥 Accepts:
  - standard audio files (`.mp3`, `.wav`, `.flac`, `.ogg`, `.m4a`)
  - voice messages
  - audio documents
- 📏 File size limit: **up to 20 MB**
- 🥁 Rhythm analysis:
  - estimates track tempo (BPM) using `librosa.beat.beat_track`
- 🎼 Key detection:
  - computes chroma features
  - compares them with major/minor key profiles (Krumhansl-style approach)
  - selects the most likely root note and mode
- 🎛 Basic “character” estimation:
  - simple heuristics based on tempo / beat density (e.g. calm vs energetic)
- 🎹 Chord progression suggestions:
  - builds diatonic triads from the detected key
  - generates common progressions for major/minor modes (e.g. I–V–vi–IV)
- ⚙️ Asynchronous processing:
  - heavy audio analysis runs in a separate thread (`asyncio.to_thread`), so the bot stays responsive
- 🧩 Configuration via environment variables (`.env`)

---

## Tech stack

- **Python** 3.10+
- **aiogram** 3.x — Telegram framework
- **librosa** — audio analysis
- **NumPy** — numerical computations
- **pydantic-settings** — configuration via environment variables
- **ffmpeg** — audio decoding backend (used indirectly by `librosa`)

---

## Project structure

Logical structure of the project (folder names may vary, but imports should remain consistent):

```text
.
├── main.py                 # Entry point: bot startup
├── config.py               # Settings (BOT_TOKEN, FFMPEG_BIN) via pydantic BaseSettings
├── analyzer.py             # High-level track analysis (BPM, key, character, report)
├── key_detection.py        # Key detection based on chroma + key profiles
├── chords.py               # Scales, triads and chord progression generation
└── common.py / audio.py    # Telegram handlers (start, audio input, etc.)
```

Key modules:

- `config.py`  
  - Reads environment variables using a `Settings` class (`BOT_TOKEN`, `FFMPEG_BIN`, etc.).
- `main.py`  
  - Creates `Bot` and `Dispatcher`, registers handlers and starts polling.
- `common.py`  
  - `/start` handler; explains what the bot does and how to use it.
- `audio.py`  
  - Accepts audio/voice/document messages, validates file size, downloads the file, sends it to the analyzer in a worker thread, and returns the text report back to the user.
- `analyzer.py`  
  - Loads audio via `librosa.load`.
  - Estimates tempo (BPM).
  - Calls `detect_key(...)` from `key_detection.py`.
  - Computes a simple “character” label.
  - Calls chord utilities from `chords.py`.
  - Assembles a human-readable text report.
- `key_detection.py`  
  - Computes chroma features for the track.
  - Compares them against major/minor profiles.
  - Returns `(root, mode, confidence)` of the detected key.
- `chords.py`  
  - Normalizes note names.
  - Builds major/minor scales and diatonic triads.
  - Generates a set of commonly used chord progressions for the detected mode.

---

## Installation

1. Clone the repository:

   ```bash
   git clone https://github.com/your-username/music-analyzer-bot.git
   cd music-analyzer-bot
   ```

2. Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   # Linux / macOS
   source .venv/bin/activate
   # Windows
   .venv\Scripts\activate
   ```

3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

   Example `requirements.txt` (adjust versions as needed):

   ```text
   aiogram>=3.0.0
   librosa>=0.10.0
   numpy>=1.24.0
   pydantic-settings>=2.0.0
   python-dotenv>=1.0.0
   ```

4. Install **ffmpeg** (if not already installed):

   - Linux: via your package manager (`apt`, `dnf`, `pacman`, etc.)
   - macOS: `brew install ffmpeg`
   - Windows: download a static build of ffmpeg and add its `bin` directory to your `PATH`.

---

## Configuration

The bot uses environment variables (via `pydantic-settings`) loaded from a `.env` file.

A template is provided at `app/.env.example`. Copy it to `app/.env` and fill in your real values:

```bash
cp app/.env.example app/.env
```

Then edit `app/.env`:

```env
BOT_TOKEN=123456789:YOUR_TELEGRAM_BOT_TOKEN
FFMPEG_BIN=ffmpeg
```

- `BOT_TOKEN` — your bot token from @BotFather.
- `FFMPEG_BIN` — binary name or full path to ffmpeg (`ffmpeg` by default).

> **Note:** `.env` is git-ignored and must never be committed — only `app/.env.example` (with placeholder values) is tracked. Keep your real `BOT_TOKEN` out of version control.

---

## Running the bot

After installing dependencies and configuring `.env`, run:

```bash
python main.py
```

or:

```bash
python -m main
```

Then:

1. Open your bot in Telegram.
2. Send `/start` to see the welcome message.
3. Send:
   - an audio file,
   - a voice message, or
   - an audio document (up to 20 MB).
4. Wait while the bot:
   - downloads the file,
   - analyzes it,
   - sends back a text report.

---

## How it works (high-level)

1. **Receive file**
   - aiogram handler receives a message with audio/voice/document.
   - Checks the file size (must be below the configured limit).
   - Downloads the file to a temporary directory.

2. **Audio analysis**
   - `librosa.load` decodes the audio to mono at a fixed sample rate.
   - `librosa.beat.beat_track` estimates tempo (BPM).
   - Chroma features are extracted for key detection.
   - A simple “character” label is computed based on tempo and beat density.

3. **Chords & progressions**
   - Based on the detected key, a major or minor scale is built.
   - Diatonic triads are constructed.
   - Common chord progression templates (e.g. I–V–vi–IV) are instantiated.
   - The result is formatted as a readable text suggestion.

4. **Respond to the user**
   - The bot edits the intermediate “analyzing…” message and replaces it with the final report.

---

## Limitations

- Key detection quality depends on:
  - recording quality,
  - length of the analyzed fragment,
  - amount of noise and effects.
- BPM estimation can be off by a factor of 2 (double/half tempo), which is typical for basic beat tracking.
- The chord progression generator is based on simple diatonic harmony and does not handle modal interchange, borrowed chords, etc. Use it as inspiration, not as a strict music theory engine.

---

## Possible improvements

- Analyze only a selected fragment of the track (e.g. first minute or user-defined range).
- Use a machine-learning model to infer a richer “mood” / “character” descriptor.
- Export reports as JSON or text files.
- Add a small web interface to browse the history of analyzed tracks.

---

## License

Specify your license here (e.g. MIT, Apache 2.0, etc.).
