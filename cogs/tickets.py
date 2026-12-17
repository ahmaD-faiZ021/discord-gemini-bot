import discord
from discord.ext import commands
from discord import app_commands

# ==========================================
# 1. VIEW INSIDE THE PRIVATE TICKET CHANNEL
# ==========================================
class TicketControlView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None) # timeout=None makes the button persistent

    @discord.ui.button(label="Close Ticket", style=discord.ButtonStyle.red, emoji="🔒", custom_id="close_ticket_btn")
    
    async def close_ticket(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_message("Closing this ticket in 5 seconds...", ephemeral=False)
        # Wait a brief moment so the user sees the confirmation message
        import asyncio
        await asyncio.sleep(5)
        await interaction.channel.delete(reason=f"Ticket closed by {interaction.user.name}")

# ==========================================
# 2. VIEW FOR THE MAIN SUPPORT PANEL BUTTON
# ==========================================
class TicketLaunchView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="Create Ticket", style=discord.ButtonStyle.green, emoji="📩", custom_id="create_ticket_btn")
    async def create_ticket(self, interaction: discord.Interaction, button: discord.ui.Button):
        # 1. DEFER IMMEDIATELY! This stops the 10062 timeout crash.
        await interaction.response.defer(ephemeral=True)

        guild = interaction.guild
        user = interaction.user

        # 2. Format the expected channel name safely (Discord forces lowercase and dashes)
        safe_username = user.name.lower().replace(" ", "-")
        expected_channel_name = f"ticket-{safe_username}"

        # 3. Check if this user already has an open ticket
        existing_channel = discord.utils.get(guild.text_channels, name=expected_channel_name)
        if existing_channel:
            # Notice we use `followup.send` here because we already deferred!
            await interaction.followup.send(f"⚠️ You already have an open ticket here: {existing_channel.mention}", ephemeral=True)
            return

        # 4. Set up permissions for the new ticket channel
        overwrites = {
            guild.default_role: discord.PermissionOverwrite(view_channel=False),
            user: discord.PermissionOverwrite(view_channel=True, send_messages=True, read_message_history=True),
            guild.me: discord.PermissionOverwrite(view_channel=True, send_messages=True, read_message_history=True)
        }

        # 5. Create the private text channel
        ticket_channel = await guild.create_text_channel(
            name=expected_channel_name,
            category=interaction.channel.category, 
            overwrites=overwrites,
            topic=f"Ticket for {user.name} (ID: {user.id})"
        )

        # 6. Send the welcome message inside the private ticket channel
        embed = discord.Embed(
            title=f"🎫 Ticket Opened",
            description=f"Hello {user.mention},\n\nSupport staff will be with you shortly. Please describe your issue in detail below.\n\nWhen your issue is resolved, click the button below to close this room.",
            color=discord.Color.green()
        )
        
        control_view = TicketControlView()
        await ticket_channel.send(content=f"{user.mention} | Support Team", embed=embed, view=control_view)

        # 7. Notify the user in the main room
        await interaction.followup.send(f"✅ Your ticket has been created: {ticket_channel.mention}", ephemeral=True)

# ==========================================
# 3. THE TICKET COG WITH SETUP COMMAND
# ==========================================
class TicketSystem(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @commands.Cog.listener()
    async def on_ready(self):
        print("Ticket System Cog is loaded and ready.")
        # Re-register views when bot restarts so existing buttons keep working
        self.bot.add_view(TicketLaunchView())
        self.bot.add_view(TicketControlView())

    @app_commands.command(name="setup_tickets", description="Deploys the permanent Support Ticket Panel.")
    @app_commands.default_permissions(manage_guild=True) # Only Admins/Managers can deploy the panel
    async def setup_tickets(self, interaction: discord.Interaction):
        """Deploys the permanent Support Ticket Panel embed in the current channel."""
        embed = discord.Embed(
            title="✨ Server Support Helpdesk",
            description=(
                "Need assistance, want to report a user, or have a general inquiry?\n\n"
                "Click the **Create Ticket** button below to open a completely private chat room "
                "with the Server Administration team."
            ),
            color=discord.Color.blue()
        )
        embed.set_footer(text="Please do not abuse the ticket creation tool.")
        
        view = TicketLaunchView()
        await interaction.response.send_message("Deploying ticket panel...", ephemeral=True)
        await interaction.channel.send(embed=embed, view=view)


async def setup(bot: commands.Bot):
    await bot.add_cog(TicketSystem(bot))