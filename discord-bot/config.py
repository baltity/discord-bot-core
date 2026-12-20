import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).with_name(".env"))

def env_int(name, default=0):
    try:
        return int(os.getenv(name, str(default)).strip() or default)
    except ValueError:
        return default

def env_hex(name, default):
    value = os.getenv(name, default).strip().replace("#", "").replace("0x", "").replace("0X", "")
    try:
        result = int(value, 16)
        return result if 0 <= result <= 0xFFFFFF else int(default, 16)
    except ValueError:
        return int(default, 16)

DISCORD_TOKEN = os.getenv("DISCORD_TOKEN", "").strip()
GUILD_ID = env_int("GUILD_ID")
SERVER_NAME = os.getenv("SERVER_NAME", "BeachPvP").strip() or "BeachPvP"
DATABASE_PATH = os.getenv("DATABASE_PATH", "beachpvp.db")
STAFF_ROLE_ID = env_int("STAFF_ROLE_ID")
TICKET_CATEGORY_ID = env_int("TICKET_CATEGORY_ID")
APPLICATIONS_CHANNEL_ID = env_int("APPLICATIONS_CHANNEL_ID")
PARTNERSHIPS_CHANNEL_ID = env_int("PARTNERSHIPS_CHANNEL_ID")
SUGGESTIONS_CHANNEL_ID = env_int("SUGGESTIONS_CHANNEL_ID")
LOG_CHANNEL_ID = env_int("LOG_CHANNEL_ID")
WELCOME_CHANNEL_ID = env_int("WELCOME_CHANNEL_ID")
EMBED_PRIMARY = env_hex("EMBED_COLOR_PRIMARY", "FDD43D")
EMBED_SECONDARY = env_hex("EMBED_COLOR_SECONDARY", "1EC0EB")
