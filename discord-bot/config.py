import os
from dotenv import load_dotenv

load_dotenv()

# Discord
DISCORD_TOKEN = os.getenv("DISCORD_TOKEN", "")

# Two guilds: normal (public) and staff (moderation commands live here)
def _parse_guild_id(key: str):
    val = os.getenv(key, "").strip()
    if not val:
        return None
    try:
        return int(val)
    except ValueError:
        return None

DISCORD_GUILD_NORMAL = _parse_guild_id("DISCORD_GUILD_NORMAL")   # public / community guild
DISCORD_GUILD_STAFF = _parse_guild_id("DISCORD_GUILD_STAFF")     # staff-only guild (mod commands)

# Minecraft API
MC_API_URL = os.getenv("MC_API_URL", "http://127.0.0.1:8765").rstrip("/")
MC_API_TOKEN = os.getenv("MC_API_TOKEN", "change-me-to-a-long-random-secret")

# Webhook for punishment logs (typically in the staff guild)
WEBHOOK_URL = os.getenv("WEBHOOK_URL", "")

# Database
DATABASE_PATH = os.getenv("DATABASE_PATH", "beachac.db")

# Embed color (BeachAC pink/red)
EMBED_COLOR = 0xF23F62

# Validation
MAX_REASON_LENGTH = 512
MIN_REASON_LENGTH = 3
