import os
from dotenv import load_dotenv
load_dotenv()

def env_int(name: str, default: int = 0) -> int:
    try:
        return int(os.getenv(name, str(default)).strip() or default)
    except ValueError:
        return default

def env_hex(name: str, default: str) -> int:
    value = os.getenv(name, default).strip().replace("#", "").replace("0x", "")
    try:
        return int(value, 16)
    except ValueError:
        return int(default, 16)

DISCORD_TOKEN = os.getenv("DISCORD_TOKEN", "").strip()
GUILD_ID = env_int("GUILD_ID")
SERVER_NAME = os.getenv("SERVER_NAME", "BeachPvP")
STAFF_ROLE_ID = env_int("STAFF_ROLE_ID")
TICKET_CATEGORY_ID = env_int("TICKET_CATEGORY_ID")
APPLICATIONS_CHANNEL_ID = env_int("APPLICATIONS_CHANNEL_ID")
PARTNERSHIPS_CHANNEL_ID = env_int("PARTNERSHIPS_CHANNEL_ID")

# BeachPvP logo palette
EMBED_PRIMARY = env_hex("EMBED_COLOR_PRIMARY", "FDD43D")
EMBED_SECONDARY = env_hex("EMBED_COLOR_SECONDARY", "1EC0EB")
