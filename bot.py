#!/usr/bin/env python3

from discord.ext import commands
import discord

try:
    import config
except ModuleNotFoundError:
    with open("config.py", "w") as f:
        print(
            "Hey there, seems like there's no configuration file, making one for you now..."
        )
        token = input("What's your bot token?\n> ")
        prefix = input("What do you want your prefix to be?\n> ")
        f.write(f"""token = '{token}'
prefix = '{prefix}'
cogs = [] # fill this with your cogs!
""")
        print(
            "I've created 'config.py'. Please add your cogs to the `cogs` list and press Enter to continue."
        )
        input()

import config  # this is just a way to give pylance a pacifier for unbound variables


class Modulophile(commands.Bot):
    def __init__(self, intents: discord.Intents, **kwargs):
        super().__init__(
            command_prefix=commands.when_mentioned_or(config.prefix),
            intents=intents,
            **kwargs,
        )

    async def setup_hook(self):
        for cog in config.cogs:
            try:
                await self.load_extension(cog)
            except Exception as exc:
                print(
                    f"Could not load extension {cog} due to {exc.__class__.__name__}: {exc}"
                )

    async def on_ready(self):
        print(f"Logged on as {self.user} (ID: {self.user.id})")  # type: ignore
        _ = 0  # guild count
        async for guild in self.fetch_guilds():
            _ += 1
        print(f"Connected to {_} guild{'s' if _ > 1 else ''}.")  # pedantry exists

    async def on_message(self, message: discord.Message):
        if message.author == self.user:
            return
        await self.process_commands(message)
        # "Without this coroutine, none of the commands will be triggered." my ass brother


intents = discord.Intents.default()
intents.message_content = True
bot = Modulophile(intents=intents, owner_id=1370138886310858803)

try:
    bot.run(config.token)
except Exception:
    print(
        """
oops! your connection to the Discord servers had an error!
maybe your ISP is having issues or your connection is slow?
"""
    )
