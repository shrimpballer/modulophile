from discord.ext import commands
import discord


class Moderation(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @commands.command(
        name="ban",
        help="Bans the mentioned user with the specified reason. Logged and sent.",
    )
    @commands.has_permissions(ban_members=True)
    async def ban(
        self,
        ctx: commands.Context,
        member: discord.Member | None = None,
        *,
        reason: str | None = None,
    ):
        if not ctx.message.reference:
            await ctx.reply("You must reply to a message to use this command.")
            return

        # await member.ban(30, reason=reason) # type: ignore
        embed = discord.Embed(
            title="Banned", color=discord.Colour.red(), timestamp=ctx.message.created_at
        )
        embed.add_field(name="Banned from", value=ctx.guild.name) # type: ignore
        embed.add_field(
            name="Reason",
            value=f"> {reason}" if reason else "No reason provided",
            inline=False,
        )
        embed.add_field(name="Banned by", value=ctx.author.mention, inline=False)
        if ctx.message.reference:
            proof = await ctx.channel.fetch_message(ctx.message.reference.message_id) # type: ignore
            embed.add_field(
                name="Proof", value=f"> {proof.content}", inline=False
            )
        else: return  # noqa: E701, please stfu ruff
        await member.send(embed=embed) # type: ignore
        await ctx.reply(
            f":incoming_envelope: Banned {member.display_name} ({member.id})" # type: ignore
        )

    @commands.command(
        name="kick",
        help="Kicks the mentioned user with the specified reason. Logged and sent.",
    )
    @commands.has_permissions(kick_members=True)
    async def kick(
        self,
        ctx: commands.Context,
        member: discord.Member | None = None,
        reason: str | None = None,
    ):
        # await member.kick(reason=reason) # type: ignore
        embed = discord.Embed(
            title="Kicked",
            color=discord.Colour.orange(),
            timestamp=ctx.message.created_at,
        )
        embed.add_field(name="Kicked from", value=ctx.guild.name) # type: ignore
        embed.add_field(
            name="Reason",
            value=reason if reason else "No reason provided",
            inline=False,
        )
        embed.add_field(name="Kicked by", value=ctx.author.mention, inline=False)
        if ctx.message.reference:
            proof = await ctx.channel.fetch_message(ctx.message.reference.message_id) # type: ignore
            embed.add_field(
                name="Proof", value=f"> {proof.content}", inline=False
            )
        else: return  # noqa: E701
        await member.send(embed=embed)  # type: ignore
        await ctx.reply(
            f":incoming_envelope: Kicked {member.display_name} (global name: {member.name})" # type: ignore
        )

    @commands.command(
        name="warn",
        help="Warns the mentioned user with the specified reason. Logged and sent."
    )
    @commands.has_permissions(kick_members=True)
    async def warn(
        self,
        ctx: commands.Context,
        member: discord.Member | None = None,
        *,
        reason: str | None = None,
    ):
        if not ctx.message.reference:
            await ctx.reply("You must reply to a message to use this command.")
            return
        
        embed = discord.Embed(
            title="Warned",
            color=discord.Colour.yellow(),
            timestamp=ctx.message.created_at,
        )
        embed.add_field(name="Warned in", value=ctx.guild.name) # type: ignore
        embed.add_field(
            name="Reason",
            value=f"> {reason}" if reason else "No reason provided",
            inline=False,
        )
        embed.add_field(name="Warned by", value=ctx.author.mention, inline=False)
        proof = await ctx.channel.fetch_message(ctx.message.reference.message_id) # type: ignore
        embed.add_field(
            name="Proof", value=f"> {proof.content}", inline=False
        )
        await member.send(embed=embed)  # type: ignore
        await ctx.reply(
            f":incoming_envelope: Warned {member.display_name} ({member.id})" # type: ignore
        )

async def setup(bot: commands.Bot):
    await bot.add_cog(Moderation(bot))
