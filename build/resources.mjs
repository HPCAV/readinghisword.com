// Study resources: hand-built pages that belong to one or more series.
// Each resource is linked from its series page and from every lesson in that series.
// The original source documents live in the series' "Resources" folder in Drive.

import { esc } from './util.mjs';

// Rows: [name, relation to predecessor, verdict]. Verdicts: right, evil, good to bad, mixed, ?.
const RULERS = {
  saul: [['Saul', 'position established', 'evil']],
  judahHebron: [['David', 'son-in-law', 'right']],
  israelMahanaim: [['Ish-bosheth', 'son', '?']],
  united: [['David', 'son-in-law', 'right'], ['Solomon', 'son', 'good to bad']],
  // Divided kingdom: rows line up roughly by who reigned at the same time.
  divided: [
    [['Rehoboam', 'son', 'evil'], ['Jeroboam', 'civil servant', 'evil']],
    [['Abijam', 'son', 'evil'], null],
    [['Asa', 'son', 'right'], ['Nadab', 'son', 'evil']],
    [null, ['Baasha', 'captain', 'evil']],
    [null, ['Elah', 'son', 'evil']],
    [null, ['Zimri', 'captain', 'evil']],
    [null, ['Omri', 'captain', 'evil']],
    [['Jehoshaphat', 'son', 'right'], ['Ahab', 'son', 'evil']],
    [null, ['Ahaziah', 'son', 'evil']],
    [['Jehoram', 'son', 'evil'], ['Jehoram', 'brother', 'evil']],
    [['Ahaziah', 'son', 'evil'], null],
    [['Athaliah', 'mother', 'evil'], ['Jehu', 'captain', 'mixed']],
    [['Jehoash', 'grandson', 'good to bad'], ['Jehoahaz', 'son', 'evil']],
    [['Amaziah', 'son', 'good to bad'], ['Jehoash', 'son', 'evil']],
    [['Uzziah', 'son', 'right'], ['Jeroboam II', 'son', 'evil']],
    [null, ['Zachariah', 'son', 'evil']],
    [null, ['Shallum', 'captain (?)', 'evil']],
    [null, ['Menahem', 'colleague', 'evil']],
    [null, ['Pekahiah', 'son', 'evil']],
    [['Jotham', 'son', 'right'], ['Pekah', 'captain', 'evil']],
    [['Ahaz', 'son', 'evil'], null],
    [['Hezekiah', 'son', 'right'], ['Hoshea', 'captain', 'evil']],
    [['Manasseh', 'son', 'evil'], 'Assyrian captivity|“Lost tribes of Israel”'],
    [['Amon', 'son', 'evil'], null],
    [['Josiah', 'son', 'right'], null],
    [['Jehoahaz', 'son', 'evil'], null],
    [['Jehoiakim', 'elder brother', 'evil'], null],
    [['Jehoiachin', 'son', 'evil'], null],
    [['Zedekiah', 'uncle', 'evil'], null],
    ['Babylonian captivity|', null],
  ],
  after: [
    ['Yehud Medinata (“Province of Judah”)', 'Achaemenid (Persian) Empire'],
    ['Judea governorate', 'Coele-Syria'],
    ['Judea governorate', 'Kingdom of Macedonia'],
    ['Hasmonean dynasty of Judea', 'Seleucid (Greek) Empire'],
    ['Hasmonean dynasty of Judea', 'Roman Republic'],
    ['Hasmonean dynasty of Judea', 'Parthian Empire'],
    ['Herodian Kingdom of Judea', 'Roman Republic'],
    ['Herodian Tetrarchy', 'Roman Empire'],
  ],
};

let W = {};   // the chart's words in the page's language (build/islands/<code>.json, group "rulers")
const name = (n) => W['n_' + n] || n, relation = (n) => W['r_' + n] || n, era = (n) => W['e_' + n] || n;

function verdictPill(v) {
  const cls = v === 'right' ? 'v-right' : v === 'evil' ? 'v-evil' : v === '?' ? 'v-unknown' : v === 'position established' ? 'v-new' : 'v-mixed';
  const label = { right: W.v_right, evil: W.v_evil, 'good to bad': W.v_gb, mixed: W.v_mixed }[v] || v;
  return `<span class="verdict ${cls}">${esc(label)}</span>`;
}

function rulerCell(r) {
  if (!r) return '<td class="gap"></td>';
  if (typeof r === 'string') {
    const [a, b] = r === 'Babylonian captivity|' || /^Babylonian/.test(r) ? [W.g1a] : [W.g0a, W.g0b];
    return `<td class="era"><strong>${esc(a)}</strong>${b ? `<span>${esc(b)}</span>` : ''}</td>`;
  }
  return `<td><span class="ruler">${esc(name(r[0]))}</span><span class="rel">${esc(relation(r[1]))}</span>${verdictPill(r[2])}</td>`;
}

function rulerList(title, place, rows) {
  return `<div class="kingdom"><h3>${esc(title)} <small>${esc(place)}</small></h3><table class="rulers"><tbody>` +
    rows.map((r) => `<tr>${rulerCell(r)}</tr>`).join('') + '</tbody></table></div>';
}

function rulersChart(words) {
  W = words;
  const R = RULERS, h2 = (t) => `<h2 class="chart-h">${esc(t)}</h2>`;
  return `<p class="chart-note">${esc(W.note)}</p>` +
    `<div class="legend">${verdictPill('right')}${verdictPill('evil')}${verdictPill('good to bad')}${verdictPill('?')}</div>` +
    h2(W.h1) + `<div class="kingdoms one">${rulerList(W.kI, W.Gibeah, R.saul)}</div>` +
    h2(W.h2) + `<div class="kingdoms two">${rulerList(W.kJ, W.Hebron, R.judahHebron)}${rulerList(W.kI, W.Mahanaim, R.israelMahanaim)}</div>` +
    h2(W.h3) + `<div class="kingdoms one">${rulerList(W.kU, W.Jerusalem, R.united)}</div>` +
    h2(W.h4) + `<p class="chart-note">${esc(W.row)}</p>` +
    `<div class="table-wrap"><table class="rulers parallel"><thead><tr><th>${esc(W.kJ)} <small>${esc(W.Jerusalem)}</small></th><th>${esc(W.kI)} <small>${esc(W.Samaria)}</small></th></tr></thead><tbody>` +
    R.divided.map((row) => `<tr>${rulerCell(row[0])}${rulerCell(row[1])}</tr>`).join('') + '</tbody></table></div>' +
    h2(W.h5) + '<ol class="eras">' + R.after.map((e) => `<li><strong>${esc(era(e[0]))}</strong><span>${esc(era(e[1]))}</span></li>`).join('') + '</ol>';
}

export const RESOURCES = {
  'rulers-of-israel': {
    title: 'Rulers of Israel, from Saul to the Incarnation',
    blurb: 'A chart of every king of Israel and Judah: how each came to the throne and how Scripture judges his reign.',
    series: ['the-kingdoms-of-israel'],
    group: 'rulers',            // its wording: build/islands/<code>.json
    words: (w) => w,
    render: rulersChart,
  },
};

export function resourcesFor(seriesSlug) {
  return Object.entries(RESOURCES)
    .filter(([, r]) => r.series.includes(seriesSlug))
    .map(([id, r]) => ({ id, ...r }));
}
