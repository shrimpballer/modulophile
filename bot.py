#!/usr/bin/env python3

import re
from discord import HTTPException, Intents, Member, User
from discord.ext import commands
from glob import glob

class Modulophile(commands.Bot):
    def __init__(self, **kwargs):
        intents = Intents.default()
        intents.message_content = True

        super().__init__(
            command_prefix = ":", # Default prefix for now - up for debate
            intents = intents,
            **kwargs
        )

    async def setup_hook(self):
        for potential_cog in glob("cogs/**/*.py", recursive = True):
            with open(potential_cog) as f:
                content = f.read()

                if 'async def setup' not in content:
                    continue

                module = re.sub(r'\\|/', '.', potential_cog).removesuffix('.py')

                await self.load_extension(module)

    async def can_dm(self, user: User | Member) -> bool:
        try:
            await user.send("")
        except HTTPException:
            return True
        else:
            return False

    def run(self, token: str, /): # type: ignore # We add our own custom run functionality
        # Overriding will let us add custom runtime logic like redirecting logs.
        # This is for when TOML config is added.
        super().run(token)