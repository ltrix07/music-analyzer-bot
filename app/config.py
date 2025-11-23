from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    BOT_TOKEN: str
    FFMPEG_BIN: str = "ffmpeg"

    class Config:
        env_file = ".env"


settings = Settings()
