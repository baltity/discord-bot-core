import io
import logging
from datetime import timedelta
import aiosqlite
import discord
from discord import app_commands
from discord.ext import commands
import config

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
log = logging.getLogger("beachpvp")
intents = discord.Intents.default()
intents.members = True
intents.message_content = True
DB = config.DATABASE_PATH

async def execute(sql, args=()):
    async with aiosqlite.connect(DB) as db:
        cur = await db.execute(sql, args)
        await db.commit()
        return cur.lastrowid

async def query(sql, args=()):
    async with aiosqlite.connect(DB) as db:
        db.row_factory = aiosqlite.Row
        cur = await db.execute(sql, args)
        return await cur.fetchall()

async def init_db():
    async with aiosqlite.connect(DB) as db:
        await db.executescript("""
        CREATE TABLE IF NOT EXISTS tickets(channel_id INTEGER PRIMARY KEY, guild_id INTEGER, owner_id INTEGER, kind TEXT);
        CREATE TABLE IF NOT EXISTS warnings(id INTEGER PRIMARY KEY AUTOINCREMENT, guild_id INTEGER, user_id INTEGER, moderator_id INTEGER, reason TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
        CREATE TABLE IF NOT EXISTS suggestions(message_id INTEGER PRIMARY KEY, guild_id INTEGER, author_id INTEGER, status TEXT DEFAULT 'pending');
        """)
        await db.commit()

def embed(title, description="", cyan=False):
    e = discord.Embed(title=title[:256], description=description[:4000],
        color=discord.Color(config.EMBED_SECONDARY if cyan else config.EMBED_PRIMARY),
        timestamp=discord.utils.utcnow())
    e.set_footer(text=config.SERVER_NAME)
    return e

def is_staff(member):
    role = member.guild.get_role(config.STAFF_ROLE_ID) if config.STAFF_ROLE_ID else None
    return member.guild_permissions.manage_guild or member.guild_permissions.administrator or bool(role and role in member.roles)

async def log_to(guild, e):
    channel = guild.get_channel(config.LOG_CHANNEL_ID) if guild and config.LOG_CHANNEL_ID else None
    if isinstance(channel, discord.TextChannel):
        await channel.send(embed=e)

async def open_ticket(interaction, kind="ticket"):
    guild = interaction.guild
    if not guild:
        await interaction.response.send_message("Use this in the BeachPvP server.", ephemeral=True)
        return
    old = await query("SELECT channel_id FROM tickets WHERE guild_id=? AND owner_id=? AND kind=?", (guild.id, interaction.user.id, kind))
    if old:
        ch = guild.get_channel(old[0]["channel_id"])
        if ch:
            await interaction.response.send_message("You already have an open ticket: " + ch.mention, ephemeral=True)
            return
    category = guild.get_channel(config.TICKET_CATEGORY_ID) if config.TICKET_CATEGORY_ID else None
    perms = {guild.default_role: discord.PermissionOverwrite(view_channel=False),
             interaction.user: discord.PermissionOverwrite(view_channel=True, send_messages=True, read_message_history=True, attach_files=True)}
    if guild.me:
        perms[guild.me] = discord.PermissionOverwrite(view_channel=True, send_messages=True, manage_channels=True, read_message_history=True)
    staff = guild.get_role(config.STAFF_ROLE_ID) if config.STAFF_ROLE_ID else None
    if staff:
        perms[staff] = discord.PermissionOverwrite(view_channel=True, send_messages=True, read_message_history=True)
    username = "".join(c for c in interaction.user.name.lower() if c.isalnum() or c == "-")[:30]
    ch = await guild.create_text_channel(kind + "-" + (username or str(interaction.user.id)),
        category=category if isinstance(category, discord.CategoryChannel) else None, overwrites=perms,
        topic="owner_id=" + str(interaction.user.id))
    await execute("INSERT OR REPLACE INTO tickets VALUES(?,?,?,?)", (ch.id, guild.id, interaction.user.id, kind))
    await ch.send(interaction.user.mention + " Staff will be with you soon.", embed=embed("BeachPvP • " + kind.title(), "Describe what you need help with."), view=TicketControls())
    await interaction.response.send_message("Your private channel is ready: " + ch.mention, ephemeral=True)

async def close_ticket(interaction):
    ch = interaction.channel
    if not isinstance(ch, discord.TextChannel):
        await interaction.response.send_message("This is not a registered ticket.", ephemeral=True)
        return
    rows = await query("SELECT owner_id FROM tickets WHERE channel_id=?", (ch.id,))
    if not rows:
        await interaction.response.send_message("This is not a registered ticket.", ephemeral=True)
        return
    owner = rows[0]["owner_id"]
    if interaction.user.id != owner and not is_staff(interaction.user):
        await interaction.response.send_message("Only the ticket creator or staff can close it.", ephemeral=True)
        return
    await interaction.response.defer(ephemeral=True)
    lines = []
    async for m in ch.history(limit=500, oldest_first=True):
        lines.append("[" + m.created_at.isoformat() + "] " + str(m.author) + ": " + (m.content or "") + " " + " ".join(a.url for a in m.attachments))
    data = "\n".join(lines).encode()
    logch = interaction.guild.get_channel(config.LOG_CHANNEL_ID) if config.LOG_CHANNEL_ID else None
    if isinstance(logch, discord.TextChannel):
        await logch.send(embed=embed("Ticket closed", "Channel: **" + ch.name + "**\nClosed by: " + interaction.user.mention),
                         file=discord.File(io.BytesIO(data), filename=ch.name + "-transcript.txt"))
    await execute("DELETE FROM tickets WHERE channel_id=?", (ch.id,))
    await interaction.followup.send("Ticket closed.", ephemeral=True)
    await ch.delete(reason="Ticket closed by " + str(interaction.user))

class TicketControls(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
    @discord.ui.button(label="Close ticket", style=discord.ButtonStyle.danger, emoji="🔒", custom_id="beachpvp:close")
    async def close(self, interaction, button):
        await close_ticket(interaction)

class ApplicationModal(discord.ui.Modal, title="BeachPvP Staff Application"):
    mc = discord.ui.TextInput(label="Minecraft username", max_length=16)
    age = discord.ui.TextInput(label="Age", max_length=3)
    role = discord.ui.TextInput(label="Role applying for", max_length=60)
    why = discord.ui.TextInput(label="Why should we choose you?", style=discord.TextStyle.paragraph, max_length=900)
    async def on_submit(self, interaction):
        ch = interaction.guild.get_channel(config.APPLICATIONS_CHANNEL_ID) if config.APPLICATIONS_CHANNEL_ID else None
        if isinstance(ch, discord.TextChannel):
            await ch.send(embed=embed("New staff application", "Applicant: " + interaction.user.mention + "\nMinecraft: " + str(self.mc) + "\nAge: " + str(self.age) + "\nRole: " + str(self.role) + "\n\n" + str(self.why)))
        await interaction.response.send_message("Application submitted.", ephemeral=True)

class PartnerModal(discord.ui.Modal, title="BeachPvP Partnership"):
    name = discord.ui.TextInput(label="Community name", max_length=80)
    invite = discord.ui.TextInput(label="Permanent invite link", max_length=200)
    members = discord.ui.TextInput(label="Approximate member count", max_length=20)
    details = discord.ui.TextInput(label="Tell us about your community", style=discord.TextStyle.paragraph, max_length=800)
    async def on_submit(self, interaction):
        ch = interaction.guild.get_channel(config.PARTNERSHIPS_CHANNEL_ID) if config.PARTNERSHIPS_CHANNEL_ID else None
        if isinstance(ch, discord.TextChannel):
            await ch.send(embed=embed("Partnership request", "Submitted by: " + interaction.user.mention + "\nCommunity: " + str(self.name) + "\nInvite: " + str(self.invite) + "\nMembers: " + str(self.members) + "\n\n" + str(self.details), True))
        await interaction.response.send_message("Partnership request submitted.", ephemeral=True)

class SuggestionModal(discord.ui.Modal, title="BeachPvP Suggestion"):
    idea = discord.ui.TextInput(label="Your suggestion", style=discord.TextStyle.paragraph, max_length=1500)
    async def on_submit(self, interaction):
        ch = interaction.guild.get_channel(config.SUGGESTIONS_CHANNEL_ID) if config.SUGGESTIONS_CHANNEL_ID else None
        if not isinstance(ch, discord.TextChannel):
            await interaction.response.send_message("Suggestions channel is not configured.", ephemeral=True)
            return
        msg = await ch.send(embed=embed("💡 Community suggestion", str(self.idea) + "\n\nSubmitted by " + interaction.user.mention), view=SuggestionVotes())
        await execute("INSERT OR REPLACE INTO suggestions(message_id,guild_id,author_id) VALUES(?,?,?)", (msg.id, interaction.guild.id, interaction.user.id))
        await interaction.response.send_message("Suggestion submitted: " + msg.jump_url, ephemeral=True)

class SuggestionVotes(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
    @discord.ui.button(label="Upvote", style=discord.ButtonStyle.success, emoji="👍", custom_id="beachpvp:upvote")
    async def up(self, interaction, button):
        await interaction.response.send_message("Vote added.", ephemeral=True)
        await interaction.message.add_reaction("👍")
    @discord.ui.button(label="Downvote", style=discord.ButtonStyle.danger, emoji="👎", custom_id="beachpvp:downvote")
    async def down(self, interaction, button):
        await interaction.response.send_message("Vote added.", ephemeral=True)
        await interaction.message.add_reaction("👎")

class CommunityPanel(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
    @discord.ui.button(label="Support ticket", style=discord.ButtonStyle.primary, emoji="🎫", custom_id="beachpvp:ticket")
    async def ticket(self, interaction, button):
        await open_ticket(interaction)
    @discord.ui.button(label="Staff application", style=discord.ButtonStyle.success, emoji="📝", custom_id="beachpvp:apply")
    async def apply(self, interaction, button):
        await interaction.response.send_modal(ApplicationModal())
    @discord.ui.button(label="Partnership", style=discord.ButtonStyle.secondary, emoji="🤝", custom_id="beachpvp:partner")
    async def partner(self, interaction, button):
        await interaction.response.send_modal(PartnerModal())
    @discord.ui.button(label="Suggestion", style=discord.ButtonStyle.primary, emoji="💡", custom_id="beachpvp:suggest")
    async def suggestion(self, interaction, button):
        await interaction.response.send_modal(SuggestionModal())

class BeachBot(commands.Bot):
    async def setup_hook(self):
        await init_db()
        self.add_view(CommunityPanel())
        self.add_view(TicketControls())
        self.add_view(SuggestionVotes())
        if config.GUILD_ID:
            g = discord.Object(id=config.GUILD_ID)
            self.tree.copy_global_to(guild=g)
            await self.tree.sync(guild=g)
        else:
            await self.tree.sync()

bot = BeachBot(command_prefix="!", intents=intents)

@bot.event
async def on_ready():
    log.info("BeachPvP bot ready as %s", bot.user)

@bot.event
async def on_member_join(member):
    await log_to(member.guild, embed("Member joined", member.mention + " • " + str(member), True))
    ch = member.guild.get_channel(config.WELCOME_CHANNEL_ID) if config.WELCOME_CHANNEL_ID else None
    if isinstance(ch, discord.TextChannel):
        await ch.send(embed=embed("Welcome to BeachPvP!", "Welcome " + member.mention + "! Read the rules and enjoy your stay."))

@bot.event
async def on_member_remove(member):
    await log_to(member.guild, embed("Member left", str(member) + " • " + str(member.id), True))

@bot.event
async def on_message_delete(message):
    if message.guild and not message.author.bot:
        await log_to(message.guild, embed("Message deleted", "Author: " + str(message.author) + "\nChannel: " + str(message.channel) + "\n" + (message.content or "No text")[:1200]))

@bot.event
async def on_message_edit(before, after):
    if before.guild and not before.author.bot and before.content != after.content:
        await log_to(before.guild, embed("Message edited", "Author: " + str(before.author) + "\nChannel: " + str(before.channel) + "\nBefore: " + (before.content or "")[:500] + "\nAfter: " + (after.content or "")[:500]))

@bot.tree.command(name="setup", description="Post the BeachPvP community panel.")
@app_commands.checks.has_permissions(manage_guild=True)
async def setup(interaction):
    await interaction.channel.send(embed=embed("☀ BeachPvP • Community", "Open a ticket, apply for staff, request a partnership or submit a suggestion."), view=CommunityPanel())
    await interaction.response.send_message("Panel posted.", ephemeral=True)

@bot.tree.command(name="close", description="Close this support ticket.")
async def close(interaction):
    await close_ticket(interaction)

@bot.tree.command(name="warn", description="Warn a member and save the warning.")
@app_commands.checks.has_permissions(moderate_members=True)
async def warn(interaction, member: discord.Member, reason: str):
    if member.bot or member.id == interaction.user.id or (member.top_role >= interaction.user.top_role and interaction.guild.owner_id != interaction.user.id):
        await interaction.response.send_message("You cannot warn that member because of their role or account.", ephemeral=True)
        return
    await execute("INSERT INTO warnings(guild_id,user_id,moderator_id,reason) VALUES(?,?,?,?)", (interaction.guild_id, member.id, interaction.user.id, reason[:500]))
    await interaction.response.send_message(embed=embed("⚠️ Member warned", member.mention + "\nReason: " + reason))
    try:
        await member.send(embed=embed("You received a warning", "Server: " + config.SERVER_NAME + "\nReason: " + reason))
    except discord.Forbidden:
        pass
    await log_to(interaction.guild, embed("Moderation • Warn", member.mention + " warned by " + interaction.user.mention + "\nReason: " + reason))

@bot.tree.command(name="warnings", description="View a member's saved warnings.")
@app_commands.checks.has_permissions(moderate_members=True)
async def warnings(interaction, member: discord.Member):
    rows = await query("SELECT id,reason,moderator_id,created_at FROM warnings WHERE guild_id=? AND user_id=? ORDER BY id DESC LIMIT 10", (interaction.guild_id, member.id))
    desc = "\n".join("#" + str(r["id"]) + " • " + r["reason"] + " — <@" + str(r["moderator_id"]) + ">" for r in rows) or "No saved warnings."
    await interaction.response.send_message(embed=embed("Warnings • " + str(member), desc), ephemeral=True)

@bot.tree.command(name="timeout", description="Timeout a member.")
@app_commands.checks.has_permissions(moderate_members=True)
async def timeout_member(interaction, member: discord.Member, minutes: app_commands.Range[int, 1, 40320], reason: str):
    if member.top_role >= interaction.user.top_role and interaction.guild.owner_id != interaction.user.id:
        await interaction.response.send_message("That member has an equal or higher role.", ephemeral=True)
        return
    await member.timeout(timedelta(minutes=minutes), reason=reason)
    await interaction.response.send_message(embed=embed("Member timed out", member.mention + " • " + str(minutes) + " minutes\nReason: " + reason))
    await log_to(interaction.guild, embed("Moderation • Timeout", member.mention + " timed out by " + interaction.user.mention + "\n" + reason))

@bot.tree.command(name="kick", description="Kick a member.")
@app_commands.checks.has_permissions(kick_members=True)
async def kick_member(interaction, member: discord.Member, reason: str):
    if member.top_role >= interaction.user.top_role and interaction.guild.owner_id != interaction.user.id:
        await interaction.response.send_message("That member has an equal or higher role.", ephemeral=True)
        return
    await member.kick(reason=reason)
    await interaction.response.send_message("Kicked " + str(member) + ".")
    await log_to(interaction.guild, embed("Moderation • Kick", str(member) + " kicked by " + interaction.user.mention + "\n" + reason))

@bot.tree.command(name="ban", description="Ban a member.")
@app_commands.checks.has_permissions(ban_members=True)
async def ban_member(interaction, member: discord.Member, reason: str):
    if member.top_role >= interaction.user.top_role and interaction.guild.owner_id != interaction.user.id:
        await interaction.response.send_message("That member has an equal or higher role.", ephemeral=True)
        return
    await member.ban(reason=reason)
    await interaction.response.send_message("Banned " + str(member) + ".")
    await log_to(interaction.guild, embed("Moderation • Ban", str(member) + " banned by " + interaction.user.mention + "\n" + reason))

@bot.tree.command(name="purge", description="Delete up to 100 recent messages.")
@app_commands.checks.has_permissions(manage_messages=True)
async def purge(interaction, amount: app_commands.Range[int, 1, 100]):
    if not isinstance(interaction.channel, discord.TextChannel):
        await interaction.response.send_message("Use this in a text channel.", ephemeral=True)
        return
    await interaction.response.defer(ephemeral=True)
    deleted = await interaction.channel.purge(limit=amount)
    await interaction.followup.send("Deleted " + str(len(deleted)) + " messages.", ephemeral=True)
    await log_to(interaction.guild, embed("Messages purged", interaction.user.mention + " deleted " + str(len(deleted)) + " messages in " + interaction.channel.mention))

@bot.tree.command(name="announce", description="Send a branded server announcement.")
@app_commands.checks.has_permissions(manage_guild=True)
async def announce(interaction, title: str, message: str, channel: discord.TextChannel = None):
    target = channel or interaction.channel
    await target.send(embed=embed(title, message))
    await interaction.response.send_message("Announcement sent to " + target.mention + ".", ephemeral=True)

@bot.tree.command(name="embed", description="Create a branded embed.")
@app_commands.checks.has_permissions(manage_messages=True)
async def make_embed(interaction, title: str, description: str, cyan: bool = False):
    await interaction.response.send_message(embed=embed(title, description, cyan))

@bot.tree.command(name="suggest", description="Submit a community suggestion.")
async def suggest(interaction):
    await interaction.response.send_modal(SuggestionModal())

@bot.tree.command(name="poll", description="Create a yes/no poll.")
@app_commands.checks.has_permissions(manage_messages=True)
async def poll(interaction, question: str):
    msg = await interaction.channel.send(embed=embed("📊 BeachPvP Poll", question))
    await msg.add_reaction("👍")
    await msg.add_reaction("👎")
    await interaction.response.send_message("Poll created.", ephemeral=True)

@bot.tree.command(name="serverinfo", description="Show server information.")
async def serverinfo(interaction):
    g = interaction.guild
    await interaction.response.send_message(embed=embed(g.name + " • Server Info", "Members: " + str(g.member_count) + "\nChannels: " + str(len(g.channels)) + "\nRoles: " + str(len(g.roles)) + "\nCreated: <t:" + str(int(g.created_at.timestamp())) + ":D>"))

@bot.tree.command(name="userinfo", description="Show information about a member.")
async def userinfo(interaction, member: discord.Member):
    await interaction.response.send_message(embed=embed("User Info • " + str(member), "ID: " + str(member.id) + "\nJoined: <t:" + str(int(member.joined_at.timestamp())) + ":R>\nCreated: <t:" + str(int(member.created_at.timestamp())) + ":R>\nTop role: " + member.top_role.mention))

@bot.tree.command(name="lock", description="Lock this channel for @everyone.")
@app_commands.checks.has_permissions(manage_channels=True)
async def lock(interaction, reason: str = "Locked by staff"):
    await interaction.channel.set_permissions(interaction.guild.default_role, send_messages=False, reason=reason)
    await interaction.response.send_message(embed=embed("🔒 Channel locked", reason))

@bot.tree.command(name="unlock", description="Unlock this channel for @everyone.")
@app_commands.checks.has_permissions(manage_channels=True)
async def unlock(interaction):
    await interaction.channel.set_permissions(interaction.guild.default_role, send_messages=None, reason="Unlocked by staff")
    await interaction.response.send_message(embed=embed("🔓 Channel unlocked", "This channel is open again."))

@bot.tree.error
async def command_error(interaction, error):
    if isinstance(error, app_commands.MissingPermissions):
        message = "You do not have permission to use that command."
    else:
        log.exception("Command failed", exc_info=error)
        message = "Command failed. Check the bot logs."
    try:
        if interaction.response.is_done():
            await interaction.followup.send(message, ephemeral=True)
        else:
            await interaction.response.send_message(message, ephemeral=True)
    except discord.HTTPException:
        pass

if not config.DISCORD_TOKEN:
    raise RuntimeError("DISCORD_TOKEN is missing. Copy .env.example to .env and configure it.")
bot.run(config.DISCORD_TOKEN)
