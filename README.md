# BeachPvP Discord Bot Core

A Python / discord.py foundation for the BeachPvP Discord server. It includes a branded community panel, private support tickets, staff applications, partnership requests, and branded embeds.

## Setup

1. Create a bot in the Discord Developer Portal and invite it with the **bot** and **applications.commands** scopes.
2. Give it permissions to manage channels, send messages, embed links, and use slash commands.
3. Enable Discord Developer Mode to copy your server, role, category, and channel IDs.
4. Copy `discord-bot/.env.example` to `discord-bot/.env` and fill in the values.
5. Install Python 3.10+ and run:

```bash
cd discord-bot
python -m venv .venv
# Windows:
.venv\\Scripts\\activate
# macOS / Linux:
source .venv/bin/activate
pip install -r requirements.txt
python bot.py
```

## Commands and panels

- `/setup` — server managers post the persistent community panel.
- **Open a ticket** — creates a private ticket channel for the member and configured staff role.
- **Apply for staff** — sends an application to `APPLICATIONS_CHANNEL_ID`.
- **Partnership** — sends a partnership request to `PARTNERSHIPS_CHANNEL_ID`.
- `/embed` — create an embed using BeachPvP gold or cyan.
- `/close` — close a ticket as its creator or a member with Manage Channels.

## Branding

- Gold: `#FDD43D`
- Cyan: `#1EC0EB`

Set `EMBED_COLOR_PRIMARY` and `EMBED_COLOR_SECONDARY` in `.env` without the leading `#`.

## Security

Keep your real bot token in the private `.env` file or your host's secret environment variables. Never commit it to GitHub. The checked-in `.env.example` contains placeholders only.
