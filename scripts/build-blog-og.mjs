// Yeni blog yazılarının eksik paylaşım (OG) görsellerini sitedeki kart görsellerinden üretir. Var olanlara dokunmaz.
// Kullanım: node scripts/build-blog-og.mjs
import sharp from 'sharp';
import { existsSync, readFileSync } from 'node:fs';
const cards = JSON.parse(readFileSync('src/data/cards/en.json', 'utf8'));
const bg = Buffer.from(`<svg width="1200" height="630" xmlns="http://www.w3.org/2000/svg"><defs><radialGradient id="g" cx="50%" cy="45%" r="75%"><stop offset="0" stop-color="#6a3fb5"/><stop offset="1" stop-color="#2a1458"/></radialGradient></defs><rect width="1200" height="630" fill="url(#g)"/><text x="600" y="600" text-anchor="middle" font-family="Georgia,serif" font-size="34" fill="#f3d27a">virtualtarotapp.com</text></svg>`);
const h = 500, w = Math.round((385 / 660) * h), gap = 36;
for (const [key, m] of Object.entries(JSON.parse(readFileSync('src/content-blog/keys.json', 'utf8')))) {
  const file = `public/images/og/blog-${key}.jpg`;
  if (existsSync(file)) continue;
  const left = Math.round((1200 - (m.cards.length * w + (m.cards.length - 1) * gap)) / 2);
  const layers = await Promise.all(m.cards.map(async (id, i) => ({ input: await sharp(`public/images/cards/${cards[id].slug}.webp`).resize({ height: h }).toBuffer(), top: 45, left: left + i * (w + gap) })));
  await sharp(bg).composite(layers).jpeg({ quality: 80, mozjpeg: true }).toFile(file);
  console.log(file);
}
