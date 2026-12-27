// Patch notes: every release has an entry, and the title counts the unread ones.
import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs'; import { NOTES, unread } from '../src/notes.js';
const { version } = JSON.parse(fs.readFileSync(new URL('../package.json', import.meta.url)));
test('the version being released has its notes, on top', () => assert.equal(NOTES[0].v, version));
test('newest first, each complete', () => { NOTES.forEach((n, i) => { assert.ok(n.on && n.name && n.lines.length, n.v); assert.ok(n.lines.every(([k, t]) => ['new', 'better', 'fixed'].includes(k) && t.endsWith('.')), n.v); if (i) assert.equal(unread(n.v, NOTES.slice(0, i)), i, `${n.v} is not older than all above it`); }); });
test('unread', () => { const L = [{ v: '0.10.0' }, { v: '0.9.0' }, { v: '0.8.7' }]; assert.equal(unread('0.8.7', L), 2); assert.equal(unread('0.8.6', L), 3); assert.equal(unread('0.10.0', L), 0); assert.equal(unread('', L), 0); });
