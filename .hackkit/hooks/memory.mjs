// SessionStart hook: loads lessons from past hackathons into the agent's context.
// Reads the global store (~/.hackkit/lessons.json, or $HACKKIT_HOME). Read-only.
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';

if (!process.stdin.isTTY) { process.stdin.resume(); process.stdin.on('data', () => {}); }

const home = path.resolve(process.env.HACKKIT_HOME || path.join(os.homedir(), '.hackkit'));
let store;
try { store = JSON.parse(fs.readFileSync(path.join(home, 'lessons.json'), 'utf8')); } catch {
  console.log('[hackkit memory] No lessons yet. After an event, run the retro skill; to import past hackathons, run the history-import skill.');
  process.exit(0);
}

const score = (l) => l.helpful - l.harmful;
const lessons = (store.lessons || [])
  .filter((l) => score(l) > -2)
  .sort((a, b) => score(b) - score(a) || String(b.updated).localeCompare(String(a.updated)))
  .slice(0, 30);
let events = 0;
try { events = fs.readdirSync(path.join(home, 'events')).filter((f) => f.endsWith('.md')).length; } catch {}

console.log(`[hackkit memory] Lessons from ${events} past event${events === 1 ? '' : 's'} (id, score = helpful - harmful). Apply them; at the retro, vote on the ones used.`);
const bySection = {};
for (const l of lessons) (bySection[l.section] ??= []).push(l);
for (const [section, items] of Object.entries(bySection)) {
  console.log(`${section}:`);
  for (const l of items) console.log(`  - ${l.id} (${score(l) >= 0 ? '+' : ''}${score(l)}) ${l.text}`);
}
process.exit(0);
