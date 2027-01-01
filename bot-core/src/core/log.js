const settings = require('./settings');

// Writes to the console and, if mod_logChannel is set, to Discord.
module.exports = async function log(guild, message) {
  console.log(message);
  const id = settings.get('mod_logChannel');
  if (!guild || !id) return;
  try {
    const channel = await guild.channels.fetch(id);
    await channel.send({ content: message.slice(0, 2000), allowedMentions: { parse: [] } });
  } catch (err) {
    console.warn(`Could not write to log channel: ${err.message}`);
  }
};
