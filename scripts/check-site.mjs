// Derlenmiş siteyi denetler: kırık link, canonical, hreflang karşılıklılığı, başlık/açıklama, JSON-LD, sitemap.
// Kullanım: npm run build && npm run check
import { readFileSync, existsSync, readdirSync } from 'node:fs';
const SITE = 'https://www.virtualtarotapp.com';
const errors = [], warn = {};
const pages = new Map();
for (const f of readdirSync('dist', { recursive: true })) if (f.endsWith('index.html')) pages.set('/' + f.replace(/index\.html$/, ''), readFileSync('dist/' + f, 'utf8'));
const redirects = new Set(JSON.parse(readFileSync('vercel.json')).redirects.map((r) => r.source));
const one = (h, re) => h.match(re)?.[1];
const dec = (s) => s?.replace(/&#39;/g, "'").replace(/&quot;/g, '"').replace(/&amp;/g, '&');
const titles = new Map(), descs = new Map(), alts = new Map();
const wide = (s) => [...s].reduce((n, c) => n + (/[\u1100-\u11ff\u3000-\u9fff\uac00-\ud7af\uff00-\uffef]/.test(c) ? 2 : 1), 0);
for (const [p, h] of pages) {
  const title = dec(one(h, /<title>([^<]*)</)), desc = dec(one(h, /name="description" content="([^"]*)"/));
  if (!title || !desc) errors.push(`${p} başlık/açıklama yok`);
  if (titles.has(title)) errors.push(`${p} aynı başlık: ${titles.get(title)}`); titles.set(title, p);
  if (descs.has(desc)) errors.push(`${p} aynı açıklama: ${descs.get(desc)}`); descs.set(desc, p);
  const lang = p.split('/')[1] || 'en';
  if (wide(title) > 65) (warn[lang] ??= []).push(`${wide(title)} ${title}`);
  if (one(h, /rel="canonical" href="([^"]*)"/) !== SITE + p) errors.push(`${p} canonical yanlış`);
  if ((h.match(/<h1[ >]/g) || []).length !== 1) errors.push(`${p} h1 sayısı yanlış`);
  if (/\{[a-z]\}|undefined|\[object/.test(h.replace(/<script[\s\S]*?<\/script>/g, ''))) errors.push(`${p} doldurulmamış alan`);
  alts.set(p, [...h.matchAll(/rel="alternate" hreflang="([^"]*)" href="([^"]*)"/g)].map((m) => [m[1], m[2].replace(SITE, '')]));
  for (const m of h.matchAll(/application\/ld\+json">([\s\S]*?)<\/script>/g)) try { JSON.parse(m[1]); } catch { errors.push(`${p} JSON-LD bozuk`); }
  const ids = new Set([...h.matchAll(/ id="([^"]*)"/g)].map((m) => m[1]));
  for (const m of h.matchAll(/(?:href|src)="(\/[^"]*|#[^"]*)"/g)) {
    const [u, hash] = m[1].split('#');
    if (u.startsWith('/_vercel/')) continue; // Vercel yayında kendisi ekler
    if (!u) { if (!ids.has(hash)) errors.push(`${p} çapa yok #${hash}`); continue; }
    if (!pages.has(u) && !existsSync('dist' + u) && !redirects.has(u)) errors.push(`${p} kırık link ${u}`);
    else if (u.endsWith('/') === false && pages.has(u + '/')) errors.push(`${p} sonunda / eksik ${u}`);
  }
}
for (const [p, a] of alts) if (a.length) {
  if (!a.some(([, u]) => u === p)) errors.push(`${p} hreflang kendini göstermiyor`);
  for (const [l, u] of a) if (!alts.get(u)?.some(([, x]) => x === p)) errors.push(`${p} hreflang karşılıksız ${l} ${u}`);
}
const map = [...readFileSync('dist/sitemap.xml', 'utf8').matchAll(/<loc>([^<]*)</g)].map((m) => m[1].replace(SITE, ''));
for (const u of map) if (!pages.has(u)) errors.push(`sitemap'te olmayan sayfa ${u}`);
for (const p of pages.keys()) if (!map.includes(p)) errors.push(`sitemap'te eksik ${p}`);
for (const [l, w] of Object.entries(warn)) console.log(`uzun başlık ${l}: ${w.length}, örnek: ${w.sort((a, b) => parseInt(b) - parseInt(a))[0]}`);
console.log(`${pages.size} sayfa, sitemap ${map.length}, hata ${errors.length}`);
console.log(errors.slice(0, 40).join('\n'));
process.exit(errors.length ? 1 : 0);
