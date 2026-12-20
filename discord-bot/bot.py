import logging
import discord
from discord import app_commands
from discord.ext import commands
import config

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
log = logging.getLogger("beachpvp")
intents = discord.Intents.default()
intents.guilds = True
intents.members = True

class BeachPvPBot(commands.Bot):
    async def setup_hook(self):
        self.add_view(CommunityPanel())
        if config.GUILD_ID:
            guild = discord.Object(id=config.GUILD_ID)
            self.tree.copy_global_to(guild=guild)
            await self.tree.sync(guild=guild)
        else:
            await self.tree.sync()

bot = BeachPvPBot(command_prefix="!", intents=intents)

def themed_embed(title: str, description: str = "", *, secondary: bool = False):
    embed = discord.Embed(title=title, description=description,
        color=discord.Color(config.EMBED_SECONDARY if secondary else config.EMBED_PRIMARY))
    embed.set_footer(text=config.SERVER_NAME)
    return embed

async def create_private_channel(interaction: discord.Interaction, kind: str):
    guild = interaction.guild
    if guild is None:
        await interaction.response.send_message("Use this inside the server.", ephemeral=True)
        return None
    category = guild.get_channel(config.TICKET_CATEGORY_ID) if config.TICKET_CATEGORY_ID else None
    overwrites = {
        guild.default_role: discord.PermissionOverwrite(view_channel=False),
        interaction.user: discord.PermissionOverwrite(view_channel=True, send_messages=True, read_message_history=True),
    }
    if guild.me:
        overwrites[guild.me] = discord.PermissionOverwrite(view_channel=True, send_messages=True, manage_channels=True, read_message_history=True)
    staff = guild.get_role(config.STAFF_ROLE_ID) if config.STAFF_ROLE_ID else None
    if staff:
        overwrites[staff] = discord.PermissionOverwrite(view_channel=True, send_messages=True, read_message_history=True)
    name = f"{kind}-{interaction.user.name}".lower().replace(" ", "-")[:90]
    return await guild.create_text_channel(name, category=category if isinstance(category, discord.CategoryChannel) else None,
        overwrites=overwrites, topic=f"{kind.title()} opened by {interaction.user} ({interaction.user.id})")

async def deliver_review(interaction, channel_id: int, embed: discord.Embed):
    channel = interaction.guild.get_channel(channel_id) if interaction.guild and channel_id else None
    if isinstance(channel, discord.TextChannel):
        await channel.send(embed=embed)
    else:
        log.warning("Review channel %s is not configured or available", channel_id)

class ApplicationModal(discord.ui.Modal, title="BeachPvP Staff Application"):
    minecraft_name = discord.ui.TextInput(label="Minecraft username", max_length=16)
    age = discord.ui.TextInput(label="Age", max_length=3)
    role = discord.ui.TextInput(label="Role applying for", max_length=60)
    experience = discord.ui.TextInput(label="Why should we choose you?", style=discord.TextStyle.paragraph, max_length=1000)
    async def on_submit(self, interaction: discord.Interaction):
        embed = themed_embed("New staff application",
            f"**Applicant:** {interaction.user.mention}\n**Minecraft:** {self.minecraft_name}\n**Age:** {self.age}\n**Role:** {self.role}\n\n**Application**\n{self.experience}")
        await deliver_review(interaction, config.APPLICATIONS_CHANNEL_ID, embed)
        await interaction.response.send_message("Your application has been submitted.", ephemeral=True)

class PartnershipModal(discord.ui.Modal, title="BeachPvP Partnership Request"):
    server_name = discord.ui.TextInput(label="Server / community name", max_length=80)
    invite = discord.ui.TextInput(label="Permanent invite link", max_length=200)
    members = discord.ui.TextInput(label="Approximate member count", max_length=20)
    details = discord.ui.TextInput(label="Tell us about your community", style=discord.TextStyle.paragraph, max_length=800)
    async def on_submit(self, interaction: discord.Interaction):
        embed = themed_embed("New partnership request",
            f"**Submitted by:** {interaction.user.mention}\n**Community:** {self.server_name}\n**Invite:** {self.invite}\n**Members:** {self.members}\n\n{self.details}", secondary=True)
        await deliver_review(interaction, config.PARTNERSHIPS_CHANNEL_ID, embed)
        await interaction.response.send_message("Your partnership request has been submitted.", ephemeral=True)

class CommunityPanel(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
    @discord.ui.button(label="Open a ticket", style=discord.ButtonStyle.primary, emoji="🎫", custom_id="beachpvp:ticket")
    async def ticket(self, interaction: discord.Interaction, button: discord.ui.Button):
        channel = await create_private_channel(interaction, "ticket")
        if channel:
            await channel.send(f"{interaction.user.mention} Staff will be with you soon.",
                embed=themed_embed("Support ticket", "Explain what you need help with here."))
            await interaction.response.send_message(f"Your ticket is ready: {channel.mention}", ephemeral=True)
    @discord.ui.button(label="Apply for staff", style=discord.ButtonStyle.success, emoji="📝", custom_id="beachpvp:apply")
    async def apply(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(ApplicationModal())
    @discord.ui.button(label="Partnership", style=discord.ButtonStyle.secondary, emoji="🤝", custom_id="beachpvp:partner")
    async def partner(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(PartnershipModal())

@bot.event
async def on_ready():
    log.info("Logged in as %s (%s)", bot.user, bot.user.id)

@bot.tree.command(name="setup", description="Post the BeachPvP community panel.")
@app_commands.checks.has_permissions(manage_guild=True)
async def setup(interaction: discord.Interaction):
    embed = themed_embed("BeachPvP • Community",
        "Need help, want to join the staff team, or interested in partnering with us? Choose an option below.")
    await interaction.channel.send(embed=embed, view=CommunityPanel())
    await interaction.response.send_message("Community panel posted.", ephemeral=True)

@bot.tree.command(name="embed", description="Create a branded BeachPvP embed.")
@app_commands.checks.has_permissions(manage_messages=True)
@app_commands.describe(title="Embed title", description="Embed description", accent="Use the cyan accent colour")
async def embed_command(interaction: discord.Interaction, title: str, description: str, accent: bool = False):
    await interaction.response.send_message(embed=themed_embed(title[:256], description[:4000], secondary=accent))

@bot.tree.command(name="close", description="Close the current support ticket.")
async def close(interaction: discord.Interaction):
    channel = interaction.channel
    if not isinstance(channel, discord.TextChannel) or not channel.name.startswith("ticket-"):
        await interaction.response.send_message("This command only works inside a ticket channel.", ephemeral=True)
        return
    owner = channel.topic and f"({interaction.user.id})" in channel.topic
    if not (owner or interaction.user.guild_permissions.manage_channels):
        await interaction.response.send_message("Only the ticket creator or staff can close this ticket.", ephemeral=True)
        return
    await interaction.response.send_message("Closing this ticket.")
    await channel.delete(reason=f"Ticket closed by {interaction.user}")

@bot.tree.error
async def on_app_command_error(interaction: discord.Interaction, error: app_commands.AppCommandError):
    if isinstance(error, app_commands.MissingPermissions):
        message = "You do not have permission to use that command."
    else:
        log.error("Application command failed: %s", error)
        message = "Something went wrong while running that command."
    if interaction.response.is_done():
        await interaction.followup.send(message, ephemeral=True)
    else:
        await interaction.response.send_message(message, ephemeral=True)

if not config.DISCORD_TOKEN:
    raise RuntimeError("DISCORD_TOKEN is missing. Copy .env.example to .env and configure it.")
bot.run(config.DISCORD_TOKEN)
