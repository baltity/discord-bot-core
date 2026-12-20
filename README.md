# BeachPvP Discord Bot Core

Python + discord.py community and moderation bot, styled with BeachPvP gold (#FDD43D) and cyan (#1EC0EB).

## Features
- Persistent community panel: support tickets, staff applications, partnerships and suggestions.
- Private tickets with duplicate protection, staff access and transcript export to the log channel.
- Staff and partnership application modals.
- Suggestions with upvote/downvote reactions.
- SQLite-backed warnings.
- Moderation: /warn, /warnings, /timeout, /kick, /ban, /purge, /lock, /unlock.
- Utilities: /setup, /embed, /announce, /poll, /userinfo, /serverinfo.
- Welcome messages, join/leave logs, message edit/delete logs.
- Branded embeds and centralized environment configuration.

## Setup
1. Create a Discord application and bot in the Discord Developer Portal.
2. Invite it with the bot and applications.commands scopes.
3. Enable **Server Members Intent** and **Message Content Intent** in the Bot settings.
4. Give it the permissions required by the features you enable: View Channels, Send Messages, Embed Links, Read Message History, Manage Channels, Manage Messages, Moderate Members, Kick Members and Ban Members.
5. Copy `discord-bot/.env.example` to `discord-bot/.env`; fill in your token, server ID and channel/role IDs.
6. Install Python 3.10+ and run:

```bash
cd discord-bot
python -m venv .venv
# Windows
.venv\\Scripts\\activate
# macOS/Linux
source .venv/bin/activate
pip install -r requirements.txt
python bot.py
```

Set GUILD_ID for fast guild command syncing. If empty, commands sync globally and may take longer to appear.

## Environment
- DISCORD_TOKEN: required bot token.
- GUILD_ID: BeachPvP server ID.
- SERVER_NAME: embed footer name.
- STAFF_ROLE_ID: role that can access tickets and close them.
- TICKET_CATEGORY_ID: optional category for ticket channels.
- APPLICATIONS_CHANNEL_ID / PARTNERSHIPS_CHANNEL_ID: review destinations.
- SUGGESTIONS_CHANNEL_ID: suggestion destination.
- LOG_CHANNEL_ID: moderation logs and ticket transcripts.
- WELCOME_CHANNEL_ID: welcome message destination.
- DATABASE_PATH: SQLite database path.
- EMBED_COLOR_PRIMARY / EMBED_COLOR_SECONDARY: hex colors without #.

Keep .env and the SQLite database out of Git. Reset your bot token immediately if it is ever exposed.
