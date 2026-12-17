import discord
from discord.ext import commands
from discord import app_commands

class Moderation(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @commands.Cog.listener()
    async def on_ready(self):
        print("Moderation Cog is loaded and ready.")

    # --- LISTENER: AUTO-MODERATION ---
    @commands.Cog.listener()
    async def on_message(self, message: discord.Message):
        # 1. Ignore messages sent by the bot itself to prevent infinite loops
        if message.author == self.bot.user:
            return

        # 2. Safety Check: Ignore Admins and Moderators! 
        # (So you don't accidentally kick yourself while testing)
        if message.author.guild_permissions.manage_messages:
            return

        # 3. Your Blacklist of abusive words (Keep them all lowercase)
        bad_words = ["nigga", "nigger", "fuck", "kalaya"]

        # 4. Check if any bad word is inside the message
        message_content = message.content.lower()
        
        # This checks if any of the bad words are present in the sentence
        if any(word in message_content for word in bad_words):
            try:
                # A. Delete the abusive message instantly
                await message.delete()

                # B. Try to DM the user to tell them why they are being kicked
                try:
                    await message.author.send(f"You were kicked from **{message.guild.name}** for using prohibited language.")
                except discord.Forbidden:
                    pass # Ignore if they have their DMs closed

                # C. Kick the user
                await message.author.kick(reason="Auto-Mod: Abusive Language")

                # D. Alert the server (Optional, but good to let the community know the bot is working)
                await message.channel.send(f"🚨 **{message.author.name}** was automatically kicked for using prohibited language.")

            except discord.Forbidden:
                print(f"Error: I couldn't delete the message or kick {message.author.name}. Check my role hierarchy!")
            except Exception as e:
                print(f"Auto-Mod error: {e}")

    # --- COMMAND: /purge ---
    @app_commands.command(name="purge", description="Delete multiple messages at once.")
    @app_commands.describe(amount="The number of messages to delete (max 100).")
    @app_commands.default_permissions(manage_messages=True) # Only admins/mods can see this
    async def purge(self, interaction: discord.Interaction, amount: int):
        if amount > 100 or amount < 1:
            await interaction.response.send_message("Please choose a number between 1 and 100.", ephemeral=True)
            return
            
        # Defer response since deleting takes time
        await interaction.response.defer(ephemeral=True)
        
        # Delete the messages
        deleted = await interaction.channel.purge(limit=amount)
        await interaction.followup.send(f"✅ Successfully deleted {len(deleted)} messages.")

    # --- COMMAND: /kick ---
    @app_commands.command(name="kick", description="Kick a user from the server.")
    @app_commands.describe(user="The user to kick", reason="Why are they being kicked?")
    @app_commands.default_permissions(kick_members=True) # Only admins/mods can see this
    async def kick(self, interaction: discord.Interaction, user: discord.Member, reason: str = "No reason provided."):
        # Check if the bot is trying to kick an admin or server owner
        if user.top_role >= interaction.user.top_role:
            await interaction.response.send_message("❌ You cannot kick someone with a higher or equal role to you.", ephemeral=True)
            return

        try:
            # Try to send a DM to the user before kicking them
            await user.send(f"You have been kicked from **{interaction.guild.name}**. Reason: {reason}")
        except discord.Forbidden:
            pass # Ignore if their DMs are closed

        # Perform the kick
        await user.kick(reason=reason)
        await interaction.response.send_message(f"✅ **{user.name}** has been kicked. Reason: *{reason}*")

# --- SETUP FUNCTION ---
async def setup(bot: commands.Bot):
    await bot.add_cog(Moderation(bot))