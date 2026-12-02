export const MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];

export function esc(s) {
  return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}

/** "1 Samuel 8-9" → "1 Samuel 8–9" (en dash between numbers). */
export function dash(s) {
  return String(s || '').replace(/(\d)\s*-\s*(\d)/g, '$1–$2');
}

export function slugify(s) {
  return String(s).toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
}

export function prettyDate(ymd, short) {
  if (!ymd) return '';
  const [y, m, d] = ymd.split('-');
  const month = MONTHS[Number(m) - 1];
  return (short ? month.slice(0, 3) : month) + ' ' + Number(d) + ', ' + y;
}

/** Plain text from outline HTML, for meta descriptions. */
export function plainText(html, max = 160) {
  const t = String(html || '')
    .replace(/<(br|\/p|\/li|\/h\d)[^>]*>/gi, ' ')
    .replace(/<[^>]+>/g, ' ')
    .replace(/&nbsp;/g, ' ').replace(/&amp;/g, '&').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"').replace(/&#39;/g, "'")
    .replace(/\s+/g, ' ').trim();
  if (t.length <= max) return t;
  const cut = t.slice(0, max - 1);
  return cut.slice(0, cut.lastIndexOf(' ') > 80 ? cut.lastIndexOf(' ') : cut.length) + '…';
}
