# BeachPvP Discord Bot Core

Node.js + discord.js community and moderation bot, styled with BeachPvP gold (#FDD43D) and cyan (#1EC0EB).

## Features
- Community panel: support tickets, staff applications, partnerships and suggestions.
- Private tickets with duplicate protection, staff access and transcript export to the log channel.
- Staff and partnership application modals.
- Suggestions with upvote/downvote buttons.
- SQLite-backed warnings.
- Moderation: /warn, /warnings, /timeout, /kick, /ban, /purge, /lock, /unlock.
- Utilities: /setup, /embed, /announce, /poll, /userinfo, /serverinfo.
- Welcome messages, join/leave logs, message edit/delete logs.

## LumikoMC setup
1. Set the server runtime to **Node.js 22**.
2. Use the repository root as the server directory.
3. Install command: `npm install`
4. Startup command: `npm start`
5. Add the environment variables below in the LumikoMC startup/environment settings. Do not upload a .env file.

## Environment variables
- `DISCORD_TOKEN`: required bot token. Use a newly reset token; never reuse the token previously committed.
- `GUILD_ID`: BeachPvP Discord server ID (recommended for instant command registration).
- `SERVER_NAME`: embed footer name (default BeachPvP).
- `STAFF_ROLE_ID`: staff role allowed to access tickets and close them.
- `TICKET_CATEGORY_ID`: optional ticket category.
- `APPLICATIONS_CHANNEL_ID` / `PARTNERSHIPS_CHANNEL_ID`: application destinations.
- `SUGGESTIONS_CHANNEL_ID`: suggestions destination.
- `LOG_CHANNEL_ID`: moderation logs and ticket transcripts.
- `WELCOME_CHANNEL_ID`: welcome destination.
- `DATABASE_PATH`: SQLite file path (default discord-bot/beachpvp.sqlite).
- `EMBED_COLOR_PRIMARY` / `EMBED_COLOR_SECONDARY`: hex colours without #.

Enable **Server Members Intent** and **Message Content Intent** in the Discord Developer Portal. Give the bot View Channels, Send Messages, Embed Links, Read Message History, Manage Channels, Manage Messages, Moderate Members, Kick Members and Ban Members as needed.

Keep tokens and databases out of Git. The old Python files are retained as legacy source; the active bot is `discord-bot/index.js`.
