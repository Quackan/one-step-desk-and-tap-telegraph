import { execFileSync, spawn } from 'node:child_process';
import { createHash } from 'node:crypto';
import { fileURLToPath } from 'node:url';
import { join, dirname } from 'node:path';
import { createInterface } from 'node:readline';
import * as fs from 'node:fs';
import assert from 'node:assert/strict';

export const root = dirname(fileURLToPath(import.meta.url));
export const read = (p) => JSON.parse(fs.readFileSync(p, 'utf8'));
export const write = (p, value) => fs.writeFileSync(p, JSON.stringify(value, null, 2) + '\n');
export const hash = (bytes) => createHash('sha256').update(bytes).digest('hex');
export const dir = (p) => (fs.mkdirSync(p, { recursive: true }), p);
export const temp = () => fs.mkdtempSync(join(root, '.replay-'));
const bin = (name) =>
  join(
    root,
    'node_modules',
    '@knolo',
    name,
    'bin',
    name === 'cli' ? 'knolo.mjs' : 'knolo-' + name + '.mjs',
  );
const env = (home) => ({ ...process.env, HOME: home, USERPROFILE: home, NO_COLOR: '1' });
export const cli = (home, ...args) =>
  execFileSync(process.execPath, [bin('cli'), ...args], {
    cwd: home,
    env: env(home),
    encoding: 'utf8',
    timeout: 20000,
    stdio: ['ignore', 'pipe', 'pipe'],
  }).trim();

export function build(home) {
  const skills = dir(join(home, 'skills'));
  for (const id of ['ledger', 'mirror', 'sample']) {
    const note = fs
      .readFileSync(join(root, 'notes', id + '.md'), 'utf8')
      .replace(/\r\n/g, '\n');
    fs.writeFileSync(join(dir(join(skills, id)), 'SKILL.md'), note);
  }
  const config = join(home, 'box.config.json');
  const run = (action, ...args) =>
    execFileSync(process.execPath, [bin('box'), action, '--config', config, ...args], {
      cwd: home,
      env: env(home),
      timeout: 20000,
      encoding: 'utf8',
    });
  run(
    'init',
    '--skills',
    skills,
    '--managed-skills',
    dir(join(home, 'empty')),
    '--agent',
    'mcp',
  );
  run('build');
  const out = dir(join(home, 'output'));
  run('export', '--out', out, '--license', 'Apache-2.0');
  const folder = join(home, '.knolo', 'box');
  const image = join(out, 'skills.v5');
  const policy = join(folder, 'policy.json');
  const pins = read(join(folder, 'pins.json'));
  return { image, policy, pins };
}

export async function probe(home, image, policy, pin, action) {
  const auditDir = dir(join(home, 'audit'));
  const config = join(home, 'mcp.json');
  write(config, {
    agentId: 'mcp',
    sessionId: 'marker-drift',
    auditDir,
    mounts: [
      {
        id: 'lace',
        path: image,
        ...pin,
        policyPath: policy,
        agents: ['mcp'],
        principal: 'box:reader',
      },
    ],
  });
  const child = spawn(process.execPath, [bin('mcp'), '--config', config], {
    cwd: home,
    env: env(home),
    stdio: ['pipe', 'pipe', 'inherit'],
  });
  const timer = setTimeout(() => child.kill(), 30000);
  const lines = createInterface({ input: child.stdout })[Symbol.asyncIterator]();
  let id = 0;
  const send = (obj) => child.stdin.write(JSON.stringify({ jsonrpc: '2.0', ...obj }) + '\n');
  const call = async (method, params) => {
    send({ id: ++id, method, params });
    for (;;) {
      const line = await lines.next();
      assert.ok(!line.done, 'MCP stopped before replying');
      const reply = JSON.parse(line.value);
      if (reply.id !== id) continue;
      assert.ok(!reply.error, JSON.stringify(reply.error));
      const r = reply.result;
      assert.ok(!r.isError, JSON.stringify(r.content));
      return r.structuredContent ?? (r.content ? JSON.parse(r.content[0].text) : r);
    }
  };
  try {
    await call('initialize', {
      protocolVersion: '2025-06-18',
      capabilities: {},
      clientInfo: { name: 'marker-drift', version: '1.0.0' },
    });
    send({ method: 'notifications/initialized' });
    return await action(
      (name, args) => call('tools/call', { name, arguments: args }),
      auditDir,
      home,
    );
  } finally {
    clearTimeout(timer);
    child.stdin.end();
    child.kill();
  }
}
