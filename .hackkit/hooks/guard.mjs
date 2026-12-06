// PreToolUse hook (Bash / PowerShell): blocks commands that destroy work or leak secrets.
// Exit code 2 = block; the message on stderr goes back to the agent.
const RULES = [
  [/\brm\s+-\w*r\w*\s+(-\w+\s+)*(\/|~|\$HOME|\*|\.\/?)(\s|$)/i, 'recursive delete of root, home, or the whole project'],
  [/\bgit\s+reset\s+--hard\b/i, '"git reset --hard" throws away uncommitted work'],
  [/\bgit\s+push\b[^|;&]*(--force\b|--force-with-lease\b|\s-f\b)/i, 'force-push rewrites remote history'],
  [/\bgit\s+clean\s+-\w*f/i, '"git clean -f" deletes untracked files permanently'],
  [/\bgit\s+(checkout|restore)\s+(--\s+)?\.(\s|$)/i, 'discards ALL local changes'],
  [/\bgit\s+branch\s+-D\b/i, 'force-deletes a branch'],
  [/\bdrop\s+(database|schema|table)\b/i, 'drops database objects'],
  [/\bRemove-Item\b[^|;&]*-Recurse[^|;&]*\s['"]?([A-Za-z]:\\?|\\|\/|~|\*|\.)['"]?(\s|$)/i, 'recursive delete of a drive, home, or the whole project'],
  [/\bformat(\.com)?\s+[a-z]:/i, 'formats a drive'],
  [/\b(cat|type|more|less|head|tail|Get-Content|gc|bat)\b[^|;&]*\.env(?![\w.-]*example)\b/i, 'prints secrets from a .env file into the transcript'],
];

let raw = '';
process.stdin.setEncoding('utf8');
process.stdin.on('data', (d) => (raw += d));
process.stdin.on('end', () => {
  let cmd = '';
  try { cmd = JSON.parse(raw)?.tool_input?.command ?? ''; } catch { process.exit(0); }
  for (const [re, why] of RULES) {
    if (re.test(cmd)) {
      process.stderr.write(
        `Blocked by hackkit guard: ${why}.\n` +
        `Use a safer alternative (git stash, git revert, delete a specific path), ` +
        `or ask the user to run it themselves if they really intend it.\n`
      );
      process.exit(2);
    }
  }
  process.exit(0);
});
