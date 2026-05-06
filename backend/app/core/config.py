from typing import Optional
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import field_validator


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    openai_api_key: str = ""
    anthropic_api_key: str = ""

    openai_model: str = "gpt-4o"
    anthropic_model: str = "claude-sonnet-4-6"

    @field_validator("openai_api_key")
    @classmethod
    def openai_key_required(cls, v: str) -> str:
        if not v:
            raise ValueError("OPENAI_API_KEY is required. Set it in your .env file.")
        return v

    @field_validator("anthropic_api_key")
    @classmethod
    def anthropic_key_required(cls, v: str) -> str:
        if not v:
            raise ValueError("ANTHROPIC_API_KEY is required. Set it in your .env file.")
        return v


_settings: Optional[Settings] = None


def get_settings() -> Settings:
    global _settings
    if _settings is None:
        _settings = Settings()
    return _settings
