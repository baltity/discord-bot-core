require('dotenv').config({ quiet: true });
const { Client, Events, GatewayIntentBits, MessageFlags } = require('discord.js');
const loadModules = require('./src/core/loader');

const { commands, buttons, events, names } = loadModules();
console.log(`Loaded modules: ${names.join(', ')}`);

if (process.argv.includes('--check')) {
  console.log(`Commands: ${[...commands.values()].map((c) => c.data.toJSON().name).join(', ')}`);
  process.exit(0);
}

const { DISCORD_TOKEN, GUILD_ID } = process.env;
if (!DISCORD_TOKEN || !GUILD_ID) {
  console.error('Set DISCORD_TOKEN and GUILD_ID (in .env or in your host\'s variables panel).');
  process.exit(1);
}

const client = new Client({
  intents: [GatewayIntentBits.Guilds, GatewayIntentBits.GuildMembers],
});

for (const { event, handler, module } of events) {
  client.on(event, async (...args) => {
    // Only act in the configured server.
    if (args[0]?.guild && args[0].guild.id !== GUILD_ID) return;
    try {
      await handler(...args);
    } catch (err) {
      console.error(`[${module}] ${event} failed:`, err);
    }
  });
}

client.once(Events.ClientReady, async (ready) => {
  try {
    const guild = await ready.guilds.fetch(GUILD_ID);
    await guild.commands.set([...commands.values()].map((c) => c.data.toJSON()));
    console.log(`Online as ${ready.user.tag}, ${commands.size} commands registered.`);
  } catch (err) {
    console.error('Startup failed. Is the bot invited to the server in GUILD_ID?', err);
    process.exit(1);
  }
});

client.on(Events.InteractionCreate, async (interaction) => {
  if (interaction.guildId !== GUILD_ID) return;
  let handler;
  if (interaction.isChatInputCommand()) handler = commands.get(interaction.commandName)?.execute;
  else if (interaction.isButton()) handler = buttons.get(interaction.customId);
  if (!handler) return;

  try {
    await handler(interaction);
  } catch (err) {
    console.error('Interaction failed:', err);
    const reply = { content: 'Something went wrong. Check the bot console.', flags: MessageFlags.Ephemeral };
    const send = interaction.replied || interaction.deferred ? 'followUp' : 'reply';
    await interaction[send](reply).catch(() => {});
  }
});

client.on(Events.Error, (err) => console.error('Client error:', err));
process.on('unhandledRejection', (err) => console.error('Unhandled rejection:', err));
for (const signal of ['SIGINT', 'SIGTERM']) {
  process.on(signal, () => client.destroy().finally(() => process.exit(0)));
}

client.login(DISCORD_TOKEN).catch((err) => {
  console.error(`Login failed: ${err.message}`);
  process.exit(1);
});
