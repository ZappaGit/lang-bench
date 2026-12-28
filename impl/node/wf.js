// Word frequency: Node.js implementation of SPEC.md.
// Run: node impl/node/wf.js FILE [N]
'use strict';

const fs = require('fs');

const DEFAULT_TOP = 20;
const LATIN_FIRST = 0xc0;
const LATIN_LAST = 0xff;
const LATIN_UPPER_LAST = 0xde;
const MULTIPLICATION = 0xd7;
const DIVISION = 0xf7;
const CASE_OFFSET = 0x20;

function isTokenChar(cp) {
  if ((cp >= 0x30 && cp <= 0x39) || (cp >= 0x41 && cp <= 0x5a) || (cp >= 0x61 && cp <= 0x7a)) {
    return true;
  }
  return cp >= LATIN_FIRST && cp <= LATIN_LAST && cp !== MULTIPLICATION && cp !== DIVISION;
}

function toLower(cp) {
  if ((cp >= 0x41 && cp <= 0x5a) || (cp >= LATIN_FIRST && cp <= LATIN_UPPER_LAST && cp !== MULTIPLICATION)) {
    return cp + CASE_OFFSET;
  }
  return cp;
}

// Iterating a string yields code points, so astral characters are one unit each.
function countTokens(text) {
  const counts = new Map();
  let current = '';
  const flush = () => {
    if (current !== '') {
      counts.set(current, (counts.get(current) || 0) + 1);
      current = '';
    }
  };
  for (const ch of text) {
    const cp = ch.codePointAt(0);
    if (isTokenChar(cp)) {
      current += String.fromCodePoint(toLower(cp));
    } else {
      flush();
    }
  }
  flush();
  return counts;
}

// Token characters are all in the BMP (<= U+00FF), so UTF-16 comparison equals code point order.
function compareRows(a, b) {
  if (a.count !== b.count) {
    return b.count - a.count;
  }
  if (a.token < b.token) {
    return -1;
  }
  return a.token > b.token ? 1 : 0;
}

function parseTop(raw) {
  return /^[0-9]+$/.test(raw) ? Number(raw) : null;
}

function usage() {
  process.stderr.write('usage: wf.js FILE [N]\n');
  process.exitCode = 2;
}

function main(argv) {
  const args = argv.slice(2);
  if (args.length !== 1 && args.length !== 2) {
    return usage();
  }

  let top = DEFAULT_TOP;
  if (args.length === 2) {
    top = parseTop(args[1]);
    if (top === null) {
      return usage();
    }
  }

  let bytes;
  try {
    bytes = fs.readFileSync(args[0]);
  } catch (err) {
    process.stderr.write(`error: cannot open ${args[0]}\n`);
    process.exitCode = 1;
    return undefined;
  }

  const rows = [...countTokens(bytes.toString('utf8')).entries()]
    .map(([token, count]) => ({ token, count }))
    .sort(compareRows);
  const selected = top === 0 ? rows : rows.slice(0, top);
  const out = selected.map((row) => `${row.count}\t${row.token}\n`).join('');
  process.stdout.write(out);
  return undefined;
}

main(process.argv);
