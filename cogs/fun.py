import discord
from discord.ext import commands
from discord import app_commands
import random

class Fun(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @commands.Cog.listener()
    async def on_ready(self):
        print("Fun Cog is loaded and ready.")

    # --- COMMAND: /8ball ---
    @app_commands.command(name="8ball", description="Ask the magic 8-ball a question.")
    @app_commands.describe(question="The yes/no question you want to ask.")
    async def eight_ball(self, interaction: discord.Interaction, question: str):
        responses = [
            "It is certain.", "Without a doubt.", "You may rely on it.",
            "Reply hazy, try again.", "Ask again later.", "Better not tell you now.",
            "Don't count on it.", "My reply is no.", "My sources say no."
        ]
        answer = random.choice(responses)
        
        # Format the output clearly
        await interaction.response.send_message(f"🎱 **Question:** {question}\n💬 **Answer:** {answer}")

    # --- COMMAND: /roll ---
    @app_commands.command(name="roll", description="Roll a multi-sided dice.")
    @app_commands.describe(sides="Number of sides on the dice (default is 6).")
    async def roll(self, interaction: discord.Interaction, sides: int = 6):
        if sides < 2:
            await interaction.response.send_message("A dice must have at least 2 sides!", ephemeral=True)
            return
            
        result = random.randint(1, sides)
        await interaction.response.send_message(f"🎲 You rolled a **d{sides}** and got a **{result}**!")

# --- SETUP FUNCTION ---
async def setup(bot: commands.Bot):
    await bot.add_cog(Fun(bot))