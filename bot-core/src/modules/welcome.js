const { Events } = require('discord.js');
const settings = require('../core/settings');

async function send(guild, key, content, users = []) {
  const id = settings.get(key);
  if (!id) return;
  const channel = await guild.channels.fetch(id);
  await channel.send({ content, allowedMentions: { users } });
}

module.exports = {
  name: 'welcome',
  events: {
    [Events.GuildMemberAdd]: (m) =>
      send(m.guild, 'mod_welcome_welcomeChannelId', `Welcome to ${m.guild.name}, <@${m.id}>!`, [m.id]),
    [Events.GuildMemberRemove]: (m) =>
      send(m.guild, 'mod_invite-tracker_leaveChannelId', `**${m.user?.username ?? 'A member'}** left the server.`),
  },
};
