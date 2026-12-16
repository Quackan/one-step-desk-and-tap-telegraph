// SPDX-License-Identifier: Apache-2.0
import * as fs from 'node:fs';
import { join } from 'node:path';
import assert from 'node:assert/strict';
import { build, cli, hash, probe, read, root, temp, write } from './kit.mjs';
import { readRules, inspect, proof, replay, cases } from './lace.mjs';
import { render } from './chart.mjs';

const evidence = join(root, 'proof');
const pinned = read(join(evidence, 'pin.json'));
const bundled = join(evidence, 'skills.v5');
const frozen = join(evidence, 'receipt.json');
const home = temp();
const image = join(home, 'skills.v5'),
  policy = join(home, 'policy.json');

function verify(bundle, file) {
  const invoke = (op) => JSON.parse(cli(home, 'receipt', op, bundle, '--pack', file));
  const verified = invoke('verify'),
    citation = invoke('cite');
  assert.equal(verified.ok, true);
  assert.equal(verified.decision, 'allow');
  assert.equal(verified.integrity, 'record-and-replay');
  assert.equal(verified.principal, 'box:reader');
  assert.equal(citation.bundleSha256, 'sha256-' + hash(fs.readFileSync(bundle)));
  assert.equal(citation.pack.byteSha256, pinned.sha256);
  assert.equal(citation.pack.stateRoot, pinned.stateRoot);
  const { receipt } = read(bundle);
  assert.equal(receipt.query, 'marker drift');
  assert.equal(receipt.hitCount, 3);
  assert.equal(receipt.match, 'all');
  return { verified, citation, objects: receipt.returned.map((o) => o.objectId) };
}

try {
  // Check the supplied portable evidence before building from the Markdown.
  assert.equal(hash(fs.readFileSync(bundled)), pinned.sha256);
  const saved = verify(frozen, bundled);
  assert.deepEqual(saved.verified, read(join(evidence, 'verify.json')));
  assert.deepEqual(saved.citation, read(join(evidence, 'cite.json')));
  const rebuilt = build(home);
  assert.equal(rebuilt.pins.scopes.skills.stateRoot, pinned.stateRoot);
  assert.equal(hash(fs.readFileSync(rebuilt.image)), pinned.sha256);
  const report = read(join(home, 'output', 'export-report.json'));
  assert.deepEqual(report.findings, []);
  assert.deepEqual(report.overrides, []);
  assert.deepEqual(
    report.images.map((i) => i.scope),
    ['skills'],
  );
  fs.copyFileSync(rebuilt.image, image);
  fs.copyFileSync(rebuilt.policy, policy);

  // Launch the real stdio MCP server. No mock search or preselected hit text.
  const hits = await probe(home, image, policy, pinned, async (tool, audit) => {
    const response = await tool('knolo_search', { query: 'marker drift', limit: 3 });
    const hits = response.hits;
    assert.equal(hits.length, 3);
    const [file] = fs.readdirSync(audit).filter((p) => p.endsWith('.json'));
    const record = read(join(audit, file));
    const bundle = join(home, 'fresh.json');
    cli(
      home,
      'receipt',
      'export',
      record.receiptId,
      '--audit-dir',
      audit,
      '--policy',
      policy,
      '--principal',
      'box:reader',
      '--out',
      bundle,
    );
    const fresh = verify(bundle, image);
    assert.deepEqual(fresh.objects, saved.objects);
    assert.deepEqual(
      fresh.objects,
      hits.map((h) => h.objectId),
    );
    assert.deepEqual(fresh.citation.pack, saved.citation.pack);
    return hits;
  });
  const rules = readRules(hits);
  const result = cases.map(([name, row, expected], i) => {
    const out = proof(row, rules, saved.citation);
    assert.equal(out.check.decision, expected);
    assert.equal(
      out.check.consumed.reduce((a, b) => a + b),
      16,
    );
    assert.equal(
      out.check.made.reduce((a, b) => a + b),
      16,
    );
    // Either side can change lean. The brief does not specify which to keep.
    const expectedRows =
      i === 4
        ? [cases[0][1], 'K K YO SSK K K K K | K K K K K2TOG YO K K']
        : i >= 1 && i <= 3
          ? [cases[0][1]]
          : [];
    assert.deepEqual(out.candidates, expectedRows);
    replay(out, row, rules, saved.citation);
    console.log(name.padEnd(21), expected.padEnd(11), 'repairs', out.candidates.length);
    return { name, ...out };
  });
  const { name, ...first } = result[0];
  assert.throws(() => replay(first, cases[4][1], rules, saved.citation), /does not replay/);
  assert.throws(
    () => replay({ ...first, candidates: ['invented'] }, cases[0][1], rules, saved.citation),
    /does not replay/,
  );
  assert.throws(() => readRules(hits.slice(1)), /deep-equal|equal/);
  for (const bad of ['', 'K K', 'K|', '|P', 'K||P', 'K X | P', 'yo | make1']) {
    assert.throws(() => inspect(bad, rules));
  }
  // All 2^6 choices of K/P outside the fixed motif. The opposite lean is never a valid mirror.
  for (let mask = 0; mask < 64; mask++) {
    const side = Array.from({ length: 6 }, (_, i) => (mask & (1 << i) ? 'P' : 'K'));
    const a = [...side.slice(0, 2), 'YO', 'K2TOG', ...side.slice(2)];
    const b = [...side.slice(2).reverse(), 'SSK', 'YO', ...side.slice(0, 2).reverse()];
    const row = a.join(' ') + ' | ' + b.join(' ');
    assert.equal(inspect(row, rules).decision, 'MATCH');
    assert.equal(inspect(row.replace('SSK', 'K2TOG'), rules).decision, 'REFLECTION');
  }
  const broken = join(home, 'changed.v5');
  const bytes = fs.readFileSync(bundled);
  bytes[bytes.length - 1] ^= 1;
  fs.writeFileSync(broken, bytes);
  const changed = read(frozen);
  changed.receipt.returned.pop();
  const wrong = join(home, 'changed.json');
  write(wrong, changed);
  for (const [bundle, img] of [
    [wrong, bundled],
    [frozen, broken],
  ]) {
    for (const op of ['verify', 'cite']) {
      assert.throws(
        () => cli(home, 'receipt', op, bundle, '--pack', img),
        (e) => e.status > 0 && (op !== 'cite' || !String(e.stdout).trim()),
      );
    }
  }
  if (process.argv[2] === '--row') {
    console.log(JSON.stringify(proof(process.argv[3], rules, saved.citation), null, 2));
  }
  assert.deepEqual(result, read(join(evidence, 'decisions.json')));
  assert.equal(
    render(result),
    fs.readFileSync(join(root, 'chart.svg'), 'utf8').replace(/\r\n/g, '\n'),
  );
  console.log(
    'PASS | pinned rebuild, live MCP, export, verify, cite, 7 rows, 128 variants, negative controls',
  );
} finally {
  // Leave the isolated build for inspection. It contains public demo files only.
  console.log('Replay directory:', home);
}
