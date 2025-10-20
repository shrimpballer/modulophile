#!/usr/bin/env python3

import re
from discord import HTTPException, Member, User, DMChannel, Intents
from discord.ext.commands import Bot, NoEntryPointError
from glob import glob
from utils.botlogger import logger

class Modulophile(Bot):
    def __init__(self, **kwargs):
        intents: Intents = kwargs.pop("intents", None)
        prefixes = kwargs.pop("prefixes", ":")
        allow_mention = kwargs.pop("allow_mention_prefix", False)
        self.db = kwargs.pop("db", None)  # Database handler

        command_prefix = prefixes if isinstance(prefixes, (list, tuple)) else [prefixes]
        if allow_mention:
            from discord.ext.commands import when_mentioned_or
            command_prefix = when_mentioned_or(*command_prefix)

        super().__init__(
            command_prefix=command_prefix,
            intents=intents,
            **kwargs,
        )

    async def setup_hook(self):
        for potential_cog in glob("cogs/**/*.py", recursive=True):
            module = re.sub(r"\\|/", ".", potential_cog).removesuffix(".py")

            try:
                await self.load_extension(module)
                logger.info(f"Loaded extension: {module}")

            # Skip non-cog files.
            except NoEntryPointError:
                logger.debug(f"Skipped non-cog file: {module}")

            except ModuleNotFoundError as e:
                logger.error(f"Failed to load {module}: {e}")

    async def can_dm(self, user: User | Member) -> bool:
        try:
            await user.send("")
        except HTTPException:
            return True
        else:
            return False

    def run(self, token: str, /):  # type: ignore # We add our own custom run functionality
        # Overriding will let us add custom runtime logic like redirecting logs.
        # This is for when TOML config is added.
        logger.info("Starting bot")
        super().run(token)

    async def on_ready(self):
        """Called when the bot is ready and connected."""
        user = getattr(self, "user", None)
        if user is None:
            logger.info("Logged in as <unknown user> (ID: unknown)")
        else:
            logger.info(f"Logged in as {user} (ID: {user.id})")
        logger.info(f"Connected to {len(self.guilds)} guilds")

    async def on_command_error(self, ctx, error):
        """Log command errors."""
        logger.error(f"Command error in {ctx.command}: {str(error)}")

    async def on_command(self, ctx):
        """Log command invocations."""
        logger.info(
            f"Command '{ctx.command}' invoked by {ctx.author} "
            f"in {'DMs' if isinstance(ctx.channel, DMChannel) else ctx.guild.name}"
        )
