const fs = require('node:fs');
const path = require('node:path');

// Each file in src/modules exports { name, commands?, events?, buttons? }.
module.exports = function loadModules() {
  const dir = path.join(__dirname, '..', 'modules');
  const commands = new Map();
  const buttons = new Map();
  const events = [];
  const names = [];

  for (const file of fs.readdirSync(dir).filter((f) => f.endsWith('.js')).sort()) {
    const mod = require(path.join(dir, file));
    names.push(mod.name);
    for (const command of mod.commands ?? []) {
      if (commands.has(command.data.name)) throw new Error(`Duplicate command: ${command.data.name}`);
      commands.set(command.data.name, command);
    }
    for (const [id, handler] of Object.entries(mod.buttons ?? {})) buttons.set(id, handler);
    for (const [event, handler] of Object.entries(mod.events ?? {})) {
      events.push({ event, handler, module: mod.name });
    }
  }
  return { commands, buttons, events, names };
};
