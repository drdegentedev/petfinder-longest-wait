// Entry point for `node --test web/` (run from the project root): loads every *.test.js in this folder.
import { readdirSync } from 'node:fs';

for (const file of readdirSync(new URL('.', import.meta.url))) {
  if (file.endsWith('.test.js')) await import(`./${file}`);
}
