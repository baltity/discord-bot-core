const fs = require('node:fs');
const path = require('node:path');

const dir = path.join(__dirname, '..', '..', 'data');
const file = path.join(dir, 'settings.json');
const defaults = require(path.join(dir, 'settings.default.json'));

let saved = {};
if (fs.existsSync(file)) {
  try {
    saved = JSON.parse(fs.readFileSync(file, 'utf8'));
  } catch (err) {
    throw new Error(`data/settings.json is not valid JSON: ${err.message}`);
  }
}

const isId = (value) => /^\d{17,20}$/.test(value);

module.exports = {
  keys: Object.keys(defaults),
  // Returns null for empty or placeholder values such as "Verified role".
  get(key) {
    const value = saved[key] ?? defaults[key];
    return isId(value) ? value : null;
  },
  set(key, value) {
    saved[key] = value;
    fs.writeFileSync(file + '.tmp', JSON.stringify(saved, null, 2));
    fs.renameSync(file + '.tmp', file);
  },
};
