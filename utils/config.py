from pathlib import Path
from typing import Any, Literal
from discord import Intents
from pydantic import BaseModel, field_validator

class LoggingConfig(BaseModel):
    level: Literal["trace", "debug", "info", "warning", "error", "critical"]
    file: Path


class BotConfig(BaseModel, arbitrary_types_allowed = True):
    token: str
    status: str | None = None
    bio: str | None = None
    prefixes: list[str]
    allow_mention_prefix: bool = False
    logging: LoggingConfig
    intents: Intents

    @field_validator('intents', mode = 'before')
    @classmethod
    def convert_intents(cls, raw: dict[str, bool]) -> Intents:
        intent_lookup = Intents.VALID_FLAGS

        intents = Intents.default()

        for intent, enabled in raw.items():
            if intent not in intent_lookup:
                raise ValueError(
                    f"{intent!r} is not a valid discord.py intent.\n"
                    "See https://discordpy.readthedocs.io/en/latest/api.html#discord.Intents for more."
                )
            
            if enabled:
                intents.value |= intent_lookup[intent]
            else:
                intents.value &= ~intent_lookup[intent]
        
        return intents


class RootConfig(BaseModel):
    bot: BotConfig