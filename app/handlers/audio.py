import asyncio
import tempfile
from pathlib import Path

from aiogram import Router, F
from aiogram.types import Message

from services.analyzer import analyze_track

router = Router()

AUDIO_EXTENSIONS = (".wav", ".mp3", ".flac", ".ogg", ".m4a")
MAX_FILE_SIZE = 20 * 1024 * 1024


@router.message(F.audio | F.voice | F.document)
async def handle_audio(message: Message):
    """
    Handle audio, voice messages and audio files sent as documents.
    """
    bot = message.bot
    file_obj = None

    if message.audio:
        file_obj = message.audio

    elif message.voice:
        file_obj = message.voice

    elif message.document:
        doc = message.document
        is_audio_mime = doc.mime_type and doc.mime_type.startswith("audio/")
        is_audio_name = doc.file_name and doc.file_name.lower().endswith(AUDIO_EXTENSIONS)

        if not (is_audio_mime or is_audio_name):
            await message.answer(
                "Please send an audio file (mp3, wav, flac, ogg, m4a) "
                "or a voice message, not a regular document."
            )
            return

        file_obj = doc

    if not file_obj:
        await message.answer("Please send an audio file or a voice message.")
        return

    if getattr(file_obj, "file_size", None) and file_obj.file_size > MAX_FILE_SIZE:
        mb = file_obj.file_size / (1024 * 1024)
        await message.answer(
            f"Sorry, this file is too large ({mb:.1f} MB). "
            "Please send a shorter or compressed version (up to 20 MB)."
        )
        return

    wait_msg = await message.answer(
        "🎧 Downloading and analyzing the track...\nThis may take a few seconds."
    )

    file = await bot.get_file(file_obj.file_id)

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir) / "input"
        await bot.download_file(file.file_path, destination=tmp_path)

        report = await asyncio.to_thread(analyze_track, tmp_path)

    await wait_msg.edit_text(report)


def register_audio_handlers(dp):
    dp.include_router(router)
