// Stop hook: after every agent turn, commit all changes as a checkpoint.
// Rolling back a bad AI change is then always one command away.
// Disable by setting "autoCheckpoint": false in .hackkit/config.json.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { spawnSync } from 'node:child_process';

const here = path.dirname(fileURLToPath(import.meta.url));
const cfgPath = path.resolve(here, '..', 'config.json');
const root = process.env.CLAUDE_PROJECT_DIR || path.resolve(here, '..', '..');

// Drain stdin so the hook runner never blocks on a full pipe.
process.stdin.resume();
process.stdin.on('data', () => {});
process.stdin.on('end', run);
setTimeout(run, 1500).unref?.();

let done = false;
function git(args) {
  return spawnSync('git', args, { cwd: root, encoding: 'utf8' });
}
function run() {
  if (done) return;
  done = true;
  try {
    const cfg = JSON.parse(fs.readFileSync(cfgPath, 'utf8'));
    if (cfg.autoCheckpoint === false) return;
  } catch {}
  if (git(['rev-parse', '--is-inside-work-tree']).status !== 0) return;
  const st = git(['status', '--porcelain']);
  if (st.status !== 0 || !st.stdout.trim()) return;
  git(['add', '-A']);
  // Count staged files (porcelain collapses new folders into one line).
  const staged = git(['diff', '--cached', '--name-only']).stdout.trim();
  if (!staged) return;
  const files = staged.split('\n').length;
  const stamp = new Date().toISOString().replace('T', ' ').slice(0, 16);
  const r = git(['commit', '-q', '-m', `checkpoint ${stamp} (${files} file${files === 1 ? '' : 's'})`]);
  if (r.status !== 0) {
    process.stderr.write(`hackkit checkpoint skipped: ${(r.stderr || r.stdout).trim().split('\n')[0]}\n`);
  }
}
