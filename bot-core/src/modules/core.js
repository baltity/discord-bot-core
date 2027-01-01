const { SlashCommandBuilder, PermissionFlagsBits, MessageFlags } = require('discord.js');
const settings = require('../core/settings');
const log = require('../core/log');

const choices = settings.keys.map((k) => ({ name: k, value: k }));

module.exports = {
  name: 'core',
  commands: [
    {
      data: new SlashCommandBuilder().setName('ping').setDescription('Check that the bot is alive'),
      execute: (i) => i.reply(`Pong! ${Math.max(0, Math.round(i.client.ws.ping))} ms`),
    },
    {
      data: new SlashCommandBuilder()
        .setName('settings')
        .setDescription('View or change bot settings')
        .setDefaultMemberPermissions(PermissionFlagsBits.Administrator)
        .addSubcommand((s) => s.setName('view').setDescription('Show all settings'))
        .addSubcommand((s) => s.setName('set').setDescription('Change one setting')
          .addStringOption((o) => o.setName('key').setDescription('Setting').setRequired(true).addChoices(...choices))
          .addStringOption((o) => o.setName('id').setDescription('Channel, category or role ID').setRequired(true))),
      async execute(i) {
        if (!i.memberPermissions.has(PermissionFlagsBits.Administrator)) {
          return i.reply({ content: 'Administrators only.', flags: MessageFlags.Ephemeral });
        }
        if (i.options.getSubcommand() === 'view') {
          const lines = settings.keys.map((k) => `\`${k}\`: ${settings.get(k) ?? 'not set'}`);
          return i.reply({ content: lines.join('\n'), flags: MessageFlags.Ephemeral });
        }
        const key = i.options.getString('key', true);
        const id = i.options.getString('id', true).trim();
        const isRole = /Role(Id)?$/.test(key);
        const cache = isRole ? i.guild.roles : i.guild.channels;
        const target = /^\d{17,20}$/.test(id) ? await cache.fetch(id).catch(() => null) : null;
        if (!target) {
          return i.reply({ content: `That is not a ${isRole ? 'role' : 'channel'} ID in this server.`, flags: MessageFlags.Ephemeral });
        }
        settings.set(key, id);
        await i.reply({ content: `Saved \`${key}\`.`, flags: MessageFlags.Ephemeral });
        await log(i.guild, `${i.user.tag} set ${key} to ${id}`);
      },
    },
  ],
};
