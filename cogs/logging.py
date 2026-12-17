import discord
from discord.ext import commands
from datetime import datetime, timezone

class ServerLogs(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.log_channel_name = "bot-logs"

    # Helper function to find the log channel
    async def get_log_channel(self, guild: discord.Guild):
        return discord.utils.get(guild.text_channels, name=self.log_channel_name)

    # ==========================================
    # 1. MESSAGE LOGS (Deletes & Edits)
    # ==========================================
    @commands.Cog.listener()
    async def on_message_delete(self, message: discord.Message):
        if message.author.bot: return
        log_channel = await self.get_log_channel(message.guild)
        if not log_channel: return

        embed = discord.Embed(title="🗑️ Message Deleted", description=f"**Author:** {message.author.mention}\n**Channel:** {message.channel.mention}", color=discord.Color.red())
        embed.add_field(name="Content", value=message.content or "No text (possibly an image/embed)", inline=False)
        await log_channel.send(embed=embed)

    @commands.Cog.listener()
    async def on_message_edit(self, before: discord.Message, after: discord.Message):
        if before.author.bot or before.content == after.content: return
        log_channel = await self.get_log_channel(before.guild)
        if not log_channel: return

        embed = discord.Embed(title="✏️ Message Edited", description=f"**Author:** {before.author.mention}\n**Channel:** {before.channel.mention}\n[Jump to Message]({after.jump_url})", color=discord.Color.blue())
        embed.add_field(name="Before", value=before.content or "Empty", inline=False)
        embed.add_field(name="After", value=after.content or "Empty", inline=False)
        await log_channel.send(embed=embed)

    # ==========================================
    # 2. MEMBER LOGS (Leaves & Raid Protection)
    # ==========================================
    @commands.Cog.listener()
    async def on_member_remove(self, member: discord.Member):
        log_channel = await self.get_log_channel(member.guild)
        if not log_channel: return

        # Calculate how old their account is in days
        account_age = (datetime.now(timezone.utc) - member.created_at).days

        embed = discord.Embed(title="🚪 Member Left", description=f"{member.mention} has left the server.", color=discord.Color.orange())
        embed.add_field(name="Discord Account Age", value=f"{account_age} days old", inline=False)
        # If the account is less than 3 days old, flag it as suspicious
        if account_age < 3:
            embed.set_footer(text="⚠️ SUSPICIOUS: Brand new account.")
            
        await log_channel.send(embed=embed)

    # ==========================================
    # 3. SECURITY LOGS (Role Changes)
    # ==========================================
    @commands.Cog.listener()
    async def on_member_update(self, before: discord.Member, after: discord.Member):
        # Only run this if their roles actually changed
        if before.roles == after.roles: return
        log_channel = await self.get_log_channel(before.guild)
        if not log_channel: return

        # Figure out which roles were added or removed
        added_roles = [r.mention for r in after.roles if r not in before.roles]
        removed_roles = [r.mention for r in before.roles if r not in after.roles]

        embed = discord.Embed(title="🏷️ Role Update", description=f"**User:** {after.mention}", color=discord.Color.purple())
        if added_roles:
            embed.add_field(name="Roles Added", value=", ".join(added_roles), inline=False)
        if removed_roles:
            embed.add_field(name="Roles Removed", value=", ".join(removed_roles), inline=False)
            
        await log_channel.send(embed=embed)

    # ==========================================
    # 4. VOICE LOGS (Hit and Run Tracker)
    # ==========================================
    @commands.Cog.listener()
    async def on_voice_state_update(self, member: discord.Member, before: discord.VoiceState, after: discord.VoiceState):
        log_channel = await self.get_log_channel(member.guild)
        if not log_channel: return

        # They joined a channel
        if before.channel is None and after.channel is not None:
            embed = discord.Embed(title="🎤 Voice Join", description=f"{member.mention} joined {after.channel.mention}", color=discord.Color.green())
            await log_channel.send(embed=embed)
            
        # They left a channel
        elif before.channel is not None and after.channel is None:
            embed = discord.Embed(title="🔇 Voice Leave", description=f"{member.mention} left {before.channel.mention}", color=discord.Color.dark_gray())
            await log_channel.send(embed=embed)
            
        # They moved from one channel to another
        elif before.channel != after.channel:
            embed = discord.Embed(title="🔀 Voice Move", description=f"{member.mention} moved from {before.channel.mention} to {after.channel.mention}", color=discord.Color.gold())
            await log_channel.send(embed=embed)

    # ==========================================
    # 5. ANTI-NUKE LOGS (Deleted Channels)
    # ==========================================
    @commands.Cog.listener()
    async def on_guild_channel_delete(self, channel: discord.abc.GuildChannel):
        log_channel = await self.get_log_channel(channel.guild)
        if not log_channel: return

        embed = discord.Embed(title="💣 Channel Deleted", description=f"**Name:** #{channel.name}", color=discord.Color.dark_red())
        await log_channel.send(embed=embed)

async def setup(bot: commands.Bot):
    await bot.add_cog(ServerLogs(bot))