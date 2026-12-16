// SPDX-License-Identifier: Apache-2.0
// Each knitted operation in this small dialect produces one loop.
// All counts, mirror partners and design targets come from the mounted notes.
import assert from 'node:assert/strict';
import { hash } from './kit.mjs';

export function readRules(hits) {
  const rules = new Map();
  for (const hit of hits) {
    const lines = hit.excerpt.split('\n').filter((line) => line.startsWith('DATA '));
    assert.equal(lines.length, 1, 'Expected one complete data line in each excerpt');
    const card = JSON.parse(lines[0].slice(5));
    assert.ok(!rules.has(card.rule), 'Ambiguous rule');
    rules.set(card.rule, card);
  }
  assert.deepEqual([...rules.keys()].sort(), ['ledger', 'mirror', 'sample']);
  const { counts } = rules.get('ledger'),
    { partners } = rules.get('mirror');
  const sample = rules.get('sample');
  for (const [symbol, [cost, output]] of Object.entries(counts)) {
    assert.ok(Number.isSafeInteger(cost) && cost >= 0 && output === 1);
    assert.equal(partners[partners[symbol]], symbol);
    assert.deepEqual(counts[symbol], counts[partners[symbol]]);
  }
  assert.equal(sample.reflect, true);
  assert.equal(sample.old.length, 2);
  assert.equal(sample.next[0], sample.next[1]);
  return { counts, partners, sample };
}

const equal = (a, b) => a.length === b.length && a.every((v, i) => v === b[i]);
export function inspect(row, { counts, partners, sample }) {
  if (typeof row !== 'string' || row.length > 1024) throw Error('Expected a short row');
  const parts = row
    .trim()
    .toUpperCase()
    .split('|')
    .map((p) => p.trim().split(/\s+/));
  if (parts.length !== 2 || parts.some((p) => !p[0])) throw Error('Use two nonempty panels');
  const consumed = [],
    made = [],
    holes = [];
  for (const tokens of parts) {
    let old = 0,
      next = 0;
    const eyelets = [];
    for (const t of tokens) {
      if (!Object.hasOwn(counts, t)) throw Error('Unknown stitch ' + t);
      old += counts[t][0];
      next += counts[t][1];
      if (t === 'YO') eyelets.push(next);
    }
    consumed.push(old);
    made.push(next);
    holes.push(eyelets);
  }
  const left = parts[0],
    right = parts[1];
  const reflected = left
    .slice()
    .reverse()
    .map((s) => partners[s]);
  const mismatch = right.findIndex((op, i) => op !== reflected[i]);
  const first = (a, b) => a.findIndex((v, i) => v !== b[i]) + 1;
  let decision = 'MATCH',
    detail = 'Both panels balance. Eyelets and lean are reflected.';
  if (!equal(consumed, sample.old)) {
    decision = 'INPUT';
    detail =
      'Check the marker at panel ' +
      first(consumed, sample.old) +
      '. Old stitches used: ' +
      consumed.join(' / ') +
      '.';
  } else if (!equal(made, sample.next)) {
    decision = 'OUTPUT';
    detail =
      'Check the loop count at panel ' +
      first(made, sample.next) +
      '. New loops: ' +
      made.join(' / ') +
      '.';
  } else if (!equal(holes[0], sample.eyelets)) {
    decision = 'EYELET';
    detail =
      'Panel 1 needs eyelets at ' +
      sample.eyelets.join(', ') +
      '. Found ' +
      (holes[0].join(', ') || 'none') +
      '.';
  } else if (mismatch !== -1) {
    decision = 'REFLECTION';
    detail =
      'Panel 2, column ' +
      (mismatch + 1) +
      ' needs ' +
      reflected[mismatch] +
      '. Found ' +
      right[mismatch] +
      '.';
  }
  return {
    row: parts.map((p) => p.join(' ')).join(' | '),
    consumed,
    made,
    holes,
    decision,
    detail,
  };
}

// A repair is a candidate, never a silent rewrite. Enumerate a bounded edit
// family and keep only complete rows that pass the entire decision again.
export function repairs(result, rules) {
  if (result.decision === 'MATCH') return [];
  const tokens = result.row.split(' ');
  const valid = new Set();
  const tryRow = (next) => {
    if (next[0] === '|' || next.at(-1) === '|') return;
    const out = inspect(next.join(' '), rules);
    if (out.decision === 'MATCH') valid.add(out.row);
  };
  for (const [index, t] of tokens.entries()) {
    if (t === '|' || t === 'YO') {
      const rest = tokens.slice();
      rest.splice(index, 1);
      for (let i = 0; i <= rest.length; i++) {
        const next = rest.slice();
        next.splice(i, 0, t);
        tryRow(next);
      }
    }
    if (t === 'SSK' || t === 'K2TOG') {
      const next = tokens.slice();
      next[index] = rules.partners[t];
      tryRow(next);
    }
  }
  return [...valid].sort();
}

export function proof(row, rules, citation) {
  const check = inspect(row, rules);
  const candidates = repairs(check, rules);
  return {
    bundle: citation.bundleSha256,
    pack: citation.pack,
    rowSha256: hash(check.row),
    check,
    candidates,
  };
}
export function replay(saved, row, rules, citation) {
  assert.deepEqual(
    saved,
    proof(row, rules, citation),
    'Decision does not replay for this row and receipt',
  );
}

export const cases = [
  ['Original', 'K K YO K2TOG K K K K | K K K K SSK YO K K', 'MATCH'],
  ['Marker moved', 'K K YO K2TOG K K K | K K K K K SSK YO K K', 'INPUT'],
  ['Loop across marker', 'K K K2TOG K K K K | YO K K K K SSK YO K K', 'OUTPUT'],
  ['Eyelet offset', 'K YO K K2TOG K K K K | K K K K SSK YO K K', 'EYELET'],
  ['Wrong lean', 'K K YO K2TOG K K K K | K K K K K2TOG YO K K', 'REFLECTION'],
  ['Purl borders', 'P K YO K2TOG K K K K | K K K K SSK YO K P', 'MATCH'],
  ['Two edits needed', 'K YO K K2TOG K K K K | K K K K K2TOG YO K K', 'EYELET'],
];
