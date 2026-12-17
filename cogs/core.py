import discord
from discord.ext import commands
from discord import app_commands

class Core(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @app_commands.checks.cooldown(1, 30.0, key=lambda i: (i.user.id))

    # --- LISTENER EXAMPLE ---
    @commands.Cog.listener()
    async def on_ready(self):
        # This will print to your console when the cog is successfully loaded
        print("Core Cog is loaded and ready.")
        # --- LISTENER: WELCOME NEW MEMBERS ---
    # --- LISTENER: WELCOME & AUTO-ROLE ---
    @commands.Cog.listener()
    async def on_member_join(self, member: discord.Member):
        

        # 2. Try to find the exact role
        role_name = "Member"
        role = discord.utils.get(member.guild.roles, name=role_name)

        if role is None:
            # This prints a list of every role the bot CAN see, so we can check for typos!
            role_list = [r.name for r in member.guild.roles]
            return # Stop the function here


        # 3. Attempt to assign the role
        try:
            print("DEBUG: Executing add_roles command...")
            
            # THE CRITICAL LINE: Make sure 'await' is here!
            await member.add_roles(role) 
            
            print("✅ DEBUG: Role was assigned successfully!")
        except discord.Forbidden:
            print("❌ PERMISSION ERROR: Discord blocked me! My role is either too low, or I lack 'Manage Roles'.")
        except Exception as e:
            print(f"❌ UNEXPECTED ERROR: {e}")

    # --- COMMAND: /ping ---
    @app_commands.command(name="ping", description="Check the bot's network latency.")
    async def ping(self, interaction: discord.Interaction):
        # Calculate latency in milliseconds
        latency = round(self.bot.latency * 1000)
        await interaction.response.send_message(f"🏓 Pong! Latency is `{latency}ms`.", ephemeral=True)

    # --- COMMAND: /serverinfo ---
    @app_commands.command(name="serverinfo", description="Display information about the current server.")
    async def serverinfo(self, interaction: discord.Interaction):
        guild = interaction.guild
        
        # Create a rich embed for a professional look
        embed = discord.Embed(
            title=f"Server Info: {guild.name}",
            color=discord.Color.blue(),
            description=f"Welcome to **{guild.name}**!"
        )
        
        # Add server statistics
        embed.add_field(name="Server ID", value=guild.id, inline=True)
        embed.add_field(name="Member Count", value=guild.member_count, inline=True)
        embed.add_field(name="Created On", value=guild.created_at.strftime("%B %d, %Y"), inline=False)
        
        if guild.icon:
            embed.set_thumbnail(url=guild.icon.url)
            
        await interaction.response.send_message(embed=embed)

# --- SETUP FUNCTION ---
# This is required at the bottom of every cog file so main.py can load it
async def setup(bot: commands.Bot):
    await bot.add_cog(Core(bot))