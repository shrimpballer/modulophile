from bot import Modulophile
from discord import (
    Colour,
    Embed,
    Member
)
from discord.ext.commands import (
    command,
    has_permissions,
    Cog,
    Context
)

class Moderation(Cog):
    def __init__(self, bot: Modulophile):
        self.bot = bot

    @command()
    @has_permissions(ban_members = True)
    async def ban(self, ctx: Context, member: Member, *, reason: str = "No reason provided."):
        "Bans the mentioned user with the specified reason. Logged and sent."

        if not ctx.guild:
            await ctx.reply("You need to be in a guild to use this command.")
            return
        
        # From the docs about message_id: "This can be None when this message
        # reference was retrieved from a system message [...]"
        # 
        # For safety, we'll handle this just in case.
        if not (ctx.message.reference and ctx.message.reference.message_id):
            await ctx.reply("You must reply to a user's message to use this command.")
            return

        await member.ban(
            delete_message_days = 30,
            reason = reason
        ) 
        
        embed = Embed(
            title = "Banned",
            color = Colour.red(),
            timestamp = ctx.message.created_at
        )

        embed.add_field(
            name = "Banned from",
            value = ctx.guild.name
        ) 
        
        embed.add_field(
            name = "Reason",
            value = f"> {reason}",
            inline = False,
        )
        
        embed.add_field(
            name = "Banned by",
            value = ctx.author.mention,
            inline = False
        )
        
        proof = await ctx.channel.fetch_message(ctx.message.reference.message_id)

        embed.add_field(
            name = "Proof",
            value = f"> {proof.content}",
            inline = False
        )
        
        if self.bot.can_dm(member):
            await member.send(embed = embed) 
        
        await ctx.reply(f":incoming_envelope: Banned {member.display_name} ({member.id})")

    @command()
    @has_permissions(kick_members = True)
    async def kick(self, ctx: Context, member: Member, *, reason: str = "No reason provided."):
        "Kicks the mentioned user with the specified reason. Logged and sent."

        if not ctx.guild:
            await ctx.reply("You need to be in a server to use this command.")
            return
        
        if not (ctx.message.reference and ctx.message.reference.message_id):
            await ctx.reply("You must reply to a user's message to use this command.")
            return

        await member.kick(reason = reason)

        embed = Embed(
            title = "Kicked",
            color = Colour.orange(),
            timestamp = ctx.message.created_at
        )

        embed.add_field(
            name = "Kicked from",
            value = ctx.guild.name
        )

        embed.add_field(
            name = "Reason",
            value = reason,
            inline = False
        )

        embed.add_field(
            name = "Kicked by",
            value = ctx.author.mention,
            inline = False
        )

        
        proof = await ctx.channel.fetch_message(ctx.message.reference.message_id) 
        
        embed.add_field(
            name = "Proof",
            value = f"> {proof.content}",
            inline = False
        )
        
        if self.bot.can_dm(member):
            await member.send(embed = embed)

        await ctx.reply(f":incoming_envelope: Kicked {member.display_name} (global name: {member.name})" )

    @command()
    @has_permissions(kick_members = True)
    async def warn(self, ctx: Context, member: Member, *, reason: str = "No reason provided."):
        "Warns the mentioned user with the specified reason. Logged and sent."

        if not ctx.guild:
            await ctx.reply("You need to be in a server to use this command.")
            return

        if not (ctx.message.reference and ctx.message.reference.message_id):
            await ctx.reply("You must reply to a user's message to use this command.")
            return
        
        embed = Embed(
            title = "Warned",
            color = Colour.yellow(),
            timestamp = ctx.message.created_at,
        )

        embed.add_field(
            name = "Warned in",
            value = ctx.guild.name
        ) 
        
        embed.add_field(
            name = "Reason",
            value = f"> {reason}",
            inline = False,
        )

        embed.add_field(
            name = "Warned by",
            value = ctx.author.mention,
            inline = False
        )
        
        proof = await ctx.channel.fetch_message(ctx.message.reference.message_id)

        embed.add_field(
            name = "Proof",
            value = f"> {proof.content}",
            inline = False
        )

        if self.bot.can_dm(member):
            await member.send(embed = embed)
        
        await ctx.reply(f":incoming_envelope: Warned {member.display_name} ({member.id})")

async def setup(bot: Modulophile):
    await bot.add_cog(Moderation(bot))
