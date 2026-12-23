// Kart, paylaşım (OG) ve ekran görüntüsü dosyalarını uygulama reposundan üretir.
// Kullanım: node scripts/build-images.mjs [tarot repo yolu]
// Kart taramaları 1909 baskısıdır ve kamu malıdır (tarot/docs/card_artwork_license.md).
import sharp from 'sharp';
import { readFileSync, readdirSync, writeFileSync, mkdirSync } from 'node:fs';
import { homedir } from 'node:os';

const app = process.argv[2] ?? `${homedir()}/StudioProjects/tarot`;
const cards = JSON.parse(readFileSync('src/data/cards/en.json', 'utf8'));
const out = 'public/images';
for (const d of ['cards', 'og', 'app']) mkdirSync(`${out}/${d}`, { recursive: true });

const icon = await sharp(`${app}/store_assets/play/yedek/cur_icon.png`).resize(512).png().toBuffer();
await sharp(icon).resize(180).png().toFile('public/apple-touch-icon.png');
await sharp(icon).resize(192).png().toFile(`${out}/icon.png`);
await sharp(icon).resize(96).png({ palette: true }).toFile('public/favicon.png');
// .ico: tek 48x48 PNG içeren en basit kapsayıcı.
const ico = await sharp(icon).resize(48).png({ palette: true }).toBuffer();
const head = Buffer.alloc(22);
head.writeUInt16LE(1, 2); head.writeUInt16LE(1, 4); head[6] = 48; head[7] = 48;
head.writeUInt16LE(1, 10); head.writeUInt16LE(32, 12); head.writeUInt32LE(ico.length, 14); head.writeUInt32LE(22, 18);
writeFileSync('public/favicon.ico', Buffer.concat([head, ico]));

const bg = Buffer.from(`<svg width="1200" height="630" xmlns="http://www.w3.org/2000/svg"><defs><radialGradient id="g" cx="50%" cy="45%" r="75%"><stop offset="0" stop-color="#6a3fb5"/><stop offset="1" stop-color="#2a1458"/></radialGradient></defs><rect width="1200" height="630" fill="url(#g)"/><text x="600" y="600" text-anchor="middle" font-family="Georgia,serif" font-size="34" fill="#f3d27a">virtualtarotapp.com</text></svg>`);
const card = (id, h) => sharp(`${app}/images/m${id}.jpg`).resize({ height: h }).toBuffer();
const og = async (ids, file) => {
  const h = 500, w = Math.round((385 / 660) * h), gap = 36;
  const left = Math.round((1200 - (ids.length * w + (ids.length - 1) * gap)) / 2);
  const layers = await Promise.all(ids.map(async (id, i) => ({ input: await card(id, h), top: 45, left: left + i * (w + gap) })));
  await sharp(bg).composite(layers).jpeg({ quality: 80, mozjpeg: true }).toFile(`${out}/og/${file}.jpg`);
};
await og([17, 1, 19], 'default');
// Blog paylaşım görselleri: yazının başındaki `cards` alanından
for (const f of readdirSync('src/content-blog/en')) {
  const md = readFileSync(`src/content-blog/en/${f}`, 'utf8');
  await og(JSON.parse(md.match(/^cards: (.*)$/m)[1]), `blog-${md.match(/^key: (.*)$/m)[1]}`);
}
// Yalnız Türkçede olan yazı
await og([6, 37, 2], 'blog-katina');

await Promise.all(cards.map(async (c) => {
  const src = `${app}/images/m${c.id}.jpg`;
  await sharp(src).webp({ quality: 78 }).toFile(`${out}/cards/${c.slug}.webp`);
  await sharp(src).resize(180).webp({ quality: 72 }).toFile(`${out}/cards/${c.slug}-s.webp`);
  await og([c.id], c.slug);
}));

const shots = { en: 'en-US', tr: 'tr', es: 'es-ES', fr: 'fr', de: 'de', it: 'it', pt: 'pt-BR', ru: 'ru', ja: 'ja', zh: 'zh-CN', ar: 'ar', ko: 'ko', hi: 'hi', he: 'he' };
await Promise.all(Object.entries(shots).flatMap(([lang, dir]) => [1, 2, 3, 4, 5, 6].map((n) =>
  sharp(`${app}/store_assets/ios/${dir}/${n}.jpg`).resize(480).webp({ quality: 76 }).toFile(`${out}/app/${lang}-${n}.webp`))));
console.log('ok');
