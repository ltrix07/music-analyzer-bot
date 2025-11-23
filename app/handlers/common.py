from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.types import Message

router = Router()


@router.message(CommandStart())
async def cmd_start(message: Message):
    text = (
        "Hello! 👋\n\n"
        "I am a bot that analyzes music:\n"
        "• I determine BPM\n"
        "• I find the key\n"
        "• suggest chord progressions 🎹\n\n"
        "Just send me an audio file or voice message."
    )
    await message.answer(text)


def register_common_handlers(dp):
    dp.include_router(router)
