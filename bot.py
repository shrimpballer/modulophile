#!/usr/bin/env python3

import re
from discord import HTTPException, Intents, Member, User
from discord.ext.commands import Bot, NoEntryPointError
from glob import glob

class Modulophile(Bot):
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
            module = re.sub(r'\\|/', '.', potential_cog).removesuffix('.py')

            try:
                await self.load_extension(module)
            
            # Skip non-cog files.
            except NoEntryPointError:
                pass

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