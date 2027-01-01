const {
  ActionRowBuilder, ButtonBuilder, ButtonStyle, Events, MessageFlags,
  PermissionFlagsBits, SlashCommandBuilder,
} = require('discord.js');
const settings = require('../core/settings');
const log = require('../core/log');

const hidden = (content) => ({ content, flags: MessageFlags.Ephemeral });

module.exports = {
  name: 'join-gate',
  events: {
    [Events.GuildMemberAdd]: async (member) => {
      const role = settings.get('mod_join-gate_unverifiedRoleId');
      if (role && !member.user.bot) await member.roles.add(role);
    },
  },
  commands: [
    {
      data: new SlashCommandBuilder()
        .setName('verify-panel')
        .setDescription('Post the verify button in the verification channel')
        .setDefaultMemberPermissions(PermissionFlagsBits.Administrator),
      async execute(i) {
        if (!i.memberPermissions.has(PermissionFlagsBits.Administrator)) {
          return i.reply(hidden('Administrators only.'));
        }
        const id = settings.get('mod_join-gate_verifyChannelId');
        if (!id) return i.reply(hidden('Set mod_join-gate_verifyChannelId first.'));
        const channel = await i.guild.channels.fetch(id);
        const button = new ButtonBuilder().setCustomId('join-gate:verify').setLabel('Verify').setStyle(ButtonStyle.Success);
        await channel.send({
          content: 'Press the button to get access to the server.',
          components: [new ActionRowBuilder().addComponents(button)],
        });
        await i.reply(hidden('Panel posted.'));
      },
    },
  ],
  buttons: {
    'join-gate:verify': async (i) => {
      const verified = settings.get('mod_join-gate_verifiedRoleId');
      if (!verified) return i.reply(hidden('Verification is not set up yet.'));
      await i.deferReply({ flags: MessageFlags.Ephemeral });
      await i.member.roles.add(verified);
      const unverified = settings.get('mod_join-gate_unverifiedRoleId');
      if (unverified) await i.member.roles.remove(unverified);
      await i.editReply('You are verified.');
      await log(i.guild, `${i.user.tag} verified`);
    },
  },
};
