# BeachAC

Minecraft moderation system — Paper plugin + Discord bot (Python / discord.py).

**Repository:** [Heyhello358/discord-bot-core](https://github.com/Heyhello358/discord-bot-core)

## Build the plugin JAR (GitHub Actions)

1. Ensure the full `minecraft-plugin/` source is on `main`.
2. Go to **Actions** → **Build BeachAC Plugin** → **Run workflow** (or push a change under `minecraft-plugin/`).
3. When the run finishes, open it → **Artifacts** → download **BeachAC-plugin**.

Workflow: [`.github/workflows/build-plugin.yml`](.github/workflows/build-plugin.yml)

On a GitHub **Release**, the JAR is also attached automatically.

## Local build

```bash
cd minecraft-plugin
mvn clean package
# → target/BeachAC-1.0.0.jar
```

## Discord bot

```bash
cd discord-bot
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # DISCORD_TOKEN, DISCORD_GUILD_STAFF, DISCORD_GUILD_NORMAL, MC_API_*
python bot.py
```

## Guilds

- `DISCORD_GUILD_STAFF` — moderation commands only work here
- `DISCORD_GUILD_NORMAL` — public/community guild

## Security

Only linked Minecraft accounts that are **currently OP** can run Discord moderation commands. Discord roles are never trusted for OP.
