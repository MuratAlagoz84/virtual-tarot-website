import { articles } from '../lib/blog';
import { BLOG, CONTENT_DATE, LANGS, READING_DATE, POSTS, abs, cards, path, type PageType } from '../lib/site';
const TYPES: PageType[] = ['home', 'cards', 'daily', 'yesno', 'reading', 'spreads', 'support'];
const DATES = Object.fromEntries([...articles.map((p) => [p.href, p.date]), ...LANGS.map((l) => [path(l, 'reading'), READING_DATE])]);
export const GET = () => {
  const urls = [
    ...LANGS.flatMap((l) => [...TYPES.map((p) => path(l, p)), ...cards(l).map((c) => path(l, 'cards', c.id))]),
    ...Object.values(BLOG), ...Object.values(POSTS), ...articles.map((p) => p.href),
    '/privacy-policy/', '/tr/privacy-policy/', '/terms-of-use/',
  ] as string[];
  const body = urls.map((u) => `<url><loc>${abs(u)}</loc><lastmod>${DATES[u] ?? CONTENT_DATE}</lastmod></url>`).join('\n');
  return new Response(`<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n${body}\n</urlset>`, { headers: { 'Content-Type': 'application/xml' } });
};
