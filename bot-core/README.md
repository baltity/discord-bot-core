# Discord bot core

## 1. Create the bot
1. https://discord.com/developers/applications > New Application > Bot.
2. Reset Token and copy it. Never share it or put it in a screenshot.
3. On the same page, turn on **Server Members Intent**.
4. OAuth2 > URL Generator: scopes `bot` and `applications.commands`; permissions
   View Channels, Send Messages, Manage Roles. Open the link and invite the bot.
5. In Server Settings > Roles, drag the bot's role **above** the verified and unverified roles.

## 2. Host it
1. Pick a Node.js server (Node 18 or newer) on your host.
2. Upload these files (not `node_modules`).
3. Set `DISCORD_TOKEN` and `GUILD_ID` in the host's variables panel, or copy `.env.example` to `.env`.
4. Install command `npm install`, start command `npm start` (main file `index.js`).

No web port is needed.

## 3. Set it up in Discord
- `/settings view` shows what is configured.
- `/settings set` fills the empty ones: verified role, unverified role, verify channel,
  leave channel, starboard channel.
- `/verify-panel` posts the verify button.

Give the unverified and verified roles the channel permissions you want; the bot only assigns them.

Changes are saved to `data/settings.json`. If your host wipes files on redeploy,
put the IDs in `data/settings.default.json` instead.

## Adding a feature
Add a file to `src/modules/`, restart, done:

```js
module.exports = {
  name: 'my-module',
  commands: [], // { data: SlashCommandBuilder, execute(interaction) }
  events: {},   // { eventName: handler }
  buttons: {},  // { customId: handler }
};
```

Tickets, suggestions, starboard and invite tracking have settings reserved but no module yet.
