---
name: mcp-builder
description: Use when building an MCP (Model Context Protocol) server, exposing tools or data to Claude or other agents, connecting an API to an agent via MCP, or testing an MCP server. TypeScript/JavaScript patterns verified against @modelcontextprotocol/sdk 1.32.
---

# MCP builder

An MCP server turns any API, dataset or script into tools every MCP host can use (Claude Code,
Claude Desktop, Cursor, Antigravity, custom agents). For a hackathon, "we shipped an MCP server for
X" is both a product and an integration story.

## Minimal server (stdio, JavaScript ESM)
`npm i @modelcontextprotocol/sdk@1.32.2 zod@4.6.7`
```js
import { McpServer } from '@modelcontextprotocol/sdk/server/mcp.js';
import { StdioServerTransport } from '@modelcontextprotocol/sdk/server/stdio.js';
import { z } from 'zod';

const server = new McpServer({ name: 'my-server', version: '0.1.0' });

server.registerTool(
  'search_notes',
  {
    title: 'Search notes',
    description: 'Search the team notes by keyword. Returns up to 5 matching notes.',
    inputSchema: { query: z.string().min(1).describe('Keyword to search for') },
  },
  async ({ query }) => {
    const hits = NOTES.filter((n) => n.toLowerCase().includes(query.toLowerCase())).slice(0, 5);
    return { content: [{ type: 'text', text: hits.length ? hits.join('\n') : 'No matches.' }] };
  },
);

await server.connect(new StdioServerTransport());
```
Never write to stdout in a stdio server except through the transport; log with `console.error`.

A tested, runnable version with a client test is in `starters/mcp-server` (fast mode).

## Tool design rules (these decide whether the model uses your tools well)
- Few, task-shaped tools (`create_invoice`) beat many thin API wrappers (`post_request`).
- Descriptions say when to use the tool and what it returns. Describe every input.
- Return concise, structured text; paginate or truncate large results and say so.
- Errors: return `{ isError: true, content: [{ type: 'text', text: 'what went wrong and how to fix the input' }] }`
  so the model can recover.
- Validate inputs with zod; never pass model input straight into a shell or SQL string.

## Test it
- Interactive: `npx @modelcontextprotocol/inspector node server.mjs`
- Scripted: a client using `Client` + `StdioClientTransport` that lists tools and calls one
  (see the starter's `test-client.mjs`).
- In Claude Code: add to the project's `.mcp.json`:
  ```json
  { "mcpServers": { "my-server": { "command": "node", "args": ["server.mjs"] } } }
  ```

## Going further (check current spec and SDK docs with context7 first)
- **Remote server**: Streamable HTTP transport for a hosted MCP server other people can connect to.
  The 2026-07-28 spec revision makes the protocol stateless, which simplifies hosting.
- **MCP Apps**: tools that return an interactive UI resource rendered by the host.
- **Resources and prompts** in addition to tools, for read-only data and reusable workflows.
