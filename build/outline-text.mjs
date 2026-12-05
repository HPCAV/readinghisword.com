// Plain-text version of an outline (for the "Download as text" link on each lesson page).
// Keeps the outline's numbering and nesting: bullets, 1. 2. 3., a. b. c., i. ii. iii., indented
// four spaces per level. No dependencies. Public domain (CC0).

const ENT = { nbsp: ' ', amp: '&', lt: '<', gt: '>', quot: '"', '#39': "'", apos: "'", rsquo: '’', lsquo: '‘', rdquo: '”', ldquo: '“', ndash: '–', mdash: '—', hellip: '…' };
const decode = (s) => s.replace(/&(#x[0-9a-f]+|#\d+|[a-z0-9]+);/gi, (m, e) => {
  if (e[0] === '#') return String.fromCodePoint(e[1] === 'x' || e[1] === 'X' ? parseInt(e.slice(2), 16) : Number(e.slice(1)));
  return ENT[e] != null ? ENT[e] : m;
});

function roman(n) {
  const t = [[1000, 'm'], [900, 'cm'], [500, 'd'], [400, 'cd'], [100, 'c'], [90, 'xc'], [50, 'l'], [40, 'xl'], [10, 'x'], [9, 'ix'], [5, 'v'], [4, 'iv'], [1, 'i']];
  let out = '';
  for (const [v, r] of t) while (n >= v) { out += r; n -= v; }
  return out;
}
function alpha(n) { let s = ''; while (n > 0) { n--; s = String.fromCharCode(97 + (n % 26)) + s; n = Math.floor(n / 26); } return s; }

function marker(type, n) {
  switch ((type || '').toLowerCase()) {
    case 'disc': return '•';
    case 'circle': return '◦';
    case 'square': return '▪';
    case 'none': return '';
    case 'lower-alpha': case 'lower-latin': return alpha(n) + '.';
    case 'upper-alpha': case 'upper-latin': return alpha(n).toUpperCase() + '.';
    case 'lower-roman': return roman(n) + '.';
    case 'upper-roman': return roman(n).toUpperCase() + '.';
    default: return n + '.';
  }
}

/** Outline HTML (as the backend renders it) → plain text with numbering and indentation. */
export function outlineText(html) {
  const tokens = String(html || '').split(/(<[^>]+>)/);
  const lines = [];
  let cur = '';
  let depth = 0;          // list nesting
  const counters = [];    // per list: last number used
  const flush = () => {
    const ind = /^ */.exec(cur)[0];
    const t = cur.slice(ind.length).replace(/\s+/g, ' ').trim();
    if (t && !/^[•◦▪]$|^[0-9a-z]+\.$/i.test(t)) lines.push(ind + t);
    cur = '';
  };
  for (const tok of tokens) {
    if (!tok) continue;
    if (tok[0] !== '<') { cur += decode(tok.replace(/\s+/g, ' ')); continue; }
    const m = /^<\s*(\/?)\s*([a-z0-9]+)([^>]*)>/i.exec(tok);
    if (!m) continue;
    const close = !!m[1], tag = m[2].toLowerCase(), attrs = m[3] || '';
    if (tag === 'br') { flush(); continue; }
    if (tag === 'ol' || tag === 'ul') {
      flush();
      if (close) { depth = Math.max(0, depth - 1); counters.pop(); if (!depth) lines.push(''); }
      else { depth++; counters.push(0); }
      continue;
    }
    if (tag === 'li') {
      flush();
      if (close) continue;
      const v = /\bvalue="(\d+)"/i.exec(attrs);
      const type = (/list-style-type:\s*([a-z-]+)/i.exec(attrs) || [])[1] || (tok.includes('ul') ? 'disc' : 'decimal');
      const n = v ? Number(v[1]) : (counters[counters.length - 1] || 0) + 1;
      counters[counters.length - 1] = n;
      const mk = marker(type, n);
      cur = '    '.repeat(Math.max(0, depth - 1)) + (mk ? mk + ' ' : '');
      continue;
    }
    if (/^(p|div|h[1-6]|blockquote|tr)$/.test(tag)) {
      flush();
      if (close && !depth) lines.push('');
      continue;
    }
    if (tag === 'td' || tag === 'th') { if (close) cur += '\t'; continue; }
  }
  flush();
  return lines.join('\n').replace(/\n{3,}/g, '\n\n').trim() + '\n';
}
