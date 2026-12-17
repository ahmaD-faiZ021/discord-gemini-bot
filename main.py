import discord
from discord.ext import commands
import google.generativeai as genai 
import os
import logging
from dotenv import load_dotenv

# --- 1. CONFIGURATION & LOGGING ---
# Load environment variables from .env file
load_dotenv()
DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY") 


genai.configure(api_key=GEMINI_API_KEY) 
# Set up advanced logging (better than print statements for production)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s"
)
logger = logging.getLogger("MyAdvancedBot")

# --- 2. BOT INITIALIZATION ---


# Set up intents (permissions)
intents = discord.Intents.default()
intents.message_content = True # Required to read messages
intents.members = True # ADD THIS LINE to track when members join/leave
class AdvancedSupportBot(commands.Bot):
    def __init__(self):
        # Initialize bot with a command prefix and intents
        super().__init__(command_prefix="!", intents=intents)

    async def setup_hook(self):
        # 1. Load the cogs dynamically
        logger.info("Loading cogs...")
        await self.load_extension("cogs.core")
        await self.load_extension("cogs.fun")
        await self.load_extension("cogs.mod")
        await self.load_extension("cogs.logging")
        await self.load_extension("cogs.tickets")
        logger.info("Cogs loaded successfully.")

        # 2. Sync slash commands to Discord
        logger.info("Syncing slash commands...")
        await self.tree.sync()
        logger.info("Slash commands synced successfully.")

# Instantiate the bot
bot = AdvancedSupportBot()

# --- 3. MOCK DATABASE (Knowledge Base) ---
# In a real advanced bot, this would be a Vector Database like ChromaDB or Pinecone
KNOWLEDGE_BASE = {
    "rules": "Server rules: 1. Be respectful. 2. No spamming. 3. Use appropriate channels.",
    "support": "To open a support ticket, go to the #help-desk channel and click the 'Create Ticket' button.",
    "links": "Website: https://example.com | Twitter: @example"
}

def retrieve_context(query: str) -> str:
    """Basic mock retrieval system based on keywords."""
    query_lower = query.lower()
    if "rule" in query_lower:
        return KNOWLEDGE_BASE["rules"]
    elif "ticket" in query_lower or "support" in query_lower:
        return KNOWLEDGE_BASE["support"]
    elif "website" in query_lower or "twitter" in query_lower:
        return KNOWLEDGE_BASE["links"]
    return "No specific internal documentation found. Answer generally."

# --- 4. EVENTS & COMMANDS ---
@bot.event
async def on_ready():
    logger.info(f"Bot successfully logged in as {bot.user} (ID: {bot.user.id})")
    # Set bot status
    await bot.change_presence(activity=discord.Activity(type=discord.ActivityType.listening, name="your questions"))

@discord.app_commands.checks.cooldown(1, 30.0, key=lambda i: (i.user.id))
@bot.tree.command(name="ask", description="Ask the AI support agent a question.")
async def ask_command(interaction: discord.Interaction, question: str):
    """
    Advanced Slash Command utilizing Discord UI interactions.
    """
    # Defer the response because AI generation takes longer than Discord's 3-second limit
    await interaction.response.defer(thinking=True)

    try:
        # 1. Retrieve context
        context = retrieve_context(question)
        
        # 2. Build the System Prompt
        system_prompt = (
            "You are a helpful, concise Discord support bot. "
            f"Use the following server documentation to answer the user: {context}"
        )
        
        # 3. Set up the Gemini Model
        model = genai.GenerativeModel(
            # CHANGE THIS LINE to a current, active Google model:
            model_name='gemini-3.5-flash', 
            system_instruction=system_prompt
        )
        
        # 4. Generate the response asynchronously
        response = await model.generate_content_async(question)
        answer = response.text
        
        # 5. Reply to the user
        await interaction.followup.send(f"**Question:** {question}\n\n**Answer:** {answer}")
        
    except Exception as e:
        logger.error(f"Error generating AI response: {e}")
        await interaction.followup.send("Sorry, I encountered an error while processing your request.", ephemeral=True)


# --- 5. GLOBAL ERROR HANDLING ---
@bot.tree.error
async def on_app_command_error(interaction: discord.Interaction, error: discord.app_commands.AppCommandError):
    
    # 1. Catch Cooldown Errors
    if isinstance(error, discord.app_commands.CommandOnCooldown):
        await interaction.response.send_message(
            f"⏳ Slow down! You can use this command again in **{round(error.retry_after, 1)} seconds**.", 
            ephemeral=True
        )
        return
        
    # 2. Catch Missing Permissions Errors
    if isinstance(error, discord.app_commands.MissingPermissions):
        await interaction.response.send_message(
            "❌ You do not have permission to use this command.", 
            ephemeral=True
        )
        return

    # 3. Default Error Handler
    logger.error(f"Command error: {error}")
    if not interaction.response.is_done():
        await interaction.response.send_message("An unexpected error occurred.", ephemeral=True)

# --- 6. RUN THE BOT ---
if __name__ == "__main__":
    if not DISCORD_TOKEN or not GEMINI_API_KEY:
        logger.critical("Missing API Keys! Check your .env file.")
    else:
        bot.run(DISCORD_TOKEN)