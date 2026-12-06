// Event clock. Modes:
//   session  SessionStart hook: prints mode, packs and current phase (added to agent context)
//   prompt   UserPromptSubmit hook: prints one short line per prompt (only while an event runs)
//   status   used by "hackkit status"
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const cfgPath = path.resolve(here, '..', 'config.json');
const mode = process.argv[2] || 'status';

// Drain stdin if a hook runner sends JSON.
if (!process.stdin.isTTY) { process.stdin.resume(); process.stdin.on('data', () => {}); }

const PHASES = [
  [0.00, 0.06, 'RECON + IDEA', 'Run the idea-engine skill. Lock ONE idea before this phase ends.'],
  [0.06, 0.12, 'SPEC', 'Write spec/spec.md, spec/demo.md, spec/tasks.md. No app code yet.'],
  [0.12, 0.60, 'BUILD', 'Hero feature first. Keep the demo path in spec/demo.md working at every checkpoint.'],
  [0.60, 0.75, 'POLISH (feature freeze)', 'No new features. Fix bugs, polish UI, harden the demo path.'],
  [0.75, 0.90, 'DEMO + STORY', 'Record the backup video, write the README, rehearse the pitch (demo-pitch skill).'],
  [0.90, 1.00, 'SUBMIT', 'Submit now, then only fix submission problems. No new code.'],
];

let cfg;
try { cfg = JSON.parse(fs.readFileSync(cfgPath, 'utf8')); } catch { process.exit(0); }

const fmt = (h) => (h >= 10 ? h.toFixed(0) : h.toFixed(1));
let line = null;
let phase = null;
if (cfg.event?.startedAt && cfg.event?.hours) {
  const elapsed = (Date.now() - Date.parse(cfg.event.startedAt)) / 36e5;
  const total = cfg.event.hours;
  const frac = elapsed / total;
  if (frac >= 1) {
    line = `[hackkit] Event time is up (${fmt(elapsed)}h of ${total}h). Only submission fixes now.`;
  } else {
    phase = PHASES.find(([a, b]) => frac >= a && frac < b) || PHASES[PHASES.length - 1];
    const freezeAt = total * 0.60;
    const freeze = elapsed < freezeAt ? `feature freeze at ${fmt(freezeAt)}h` : 'FEATURE FREEZE ACTIVE';
    line = `[hackkit] ${fmt(elapsed)}h / ${total}h, phase: ${phase[2]}, ${freeze}. ${phase[3]}`;
    if (frac >= 0.12 && !cfg.deploy?.url) line += ' No live deploy yet: run the deploy-early skill.';
    const refs = path.join(path.dirname(path.dirname(cfgPath)), 'spec', 'refs', 'README.md');
    if (frac >= 0.06 && (cfg.packs || []).includes('web') && !fs.existsSync(refs))
      line += ' No design references yet: run the art-direction inspiration sweep (20-30 sources) before any UI code.';
  }
}

if (mode === 'prompt') {
  if (line) console.log(line);
} else if (mode === 'session') {
  console.log(`[hackkit] mode=${cfg.mode} packs=core,${(cfg.packs || []).join(',')}. Follow AGENTS.md.`);
  if (cfg.mode === 'strict') console.log('[hackkit] STRICT mode: write all project code during the event; skills are reference, not paste-in code.');
  // While an event runs, the UserPromptSubmit hook adds the phase line to every prompt.
  if (!line) console.log('[hackkit] No event clock running. When the event starts: hackkit start . --hours 24');
} else {
  console.log(line || 'No event clock running. Start one with: hackkit start <dir> --hours 24');
  console.log(`mode: ${cfg.mode}   packs: core, ${(cfg.packs || []).join(', ')}   auto-checkpoint: ${cfg.autoCheckpoint !== false ? 'on' : 'off'}`);
}
process.exit(0);
