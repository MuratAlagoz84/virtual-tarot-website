// Blog yazıları: src/content-blog/<dil>/<adres>.md. Aynı `key` değerini taşıyan yazılar birbirinin çevirisidir (hreflang).
// Metin içi bağlantılar: [Ölüm](card:13), [açılımlar](page:spreads), [yazı](post:reversed)
import { BLOG, LANGS, POSTS, cards, path, type Alt, type Lang, type PageType } from './site';

export type Post = { key: string; lang: Lang; href: string; title: string; h1: string; description: string; date: string; order: number; cards: number[]; tool?: string; minutes: number; html: string; toc: { slug: string; text: string }[] };
const files = import.meta.glob('../content-blog/*/*.md', { eager: true }) as Record<string, any>;

const raw = await Promise.all(Object.entries(files).map(async ([file, m]) => {
  const [, lang, slug] = file.match(/content-blog\/(\w+)\/([\w-]+)\.md$/)!;
  const html: string = await m.compiledContent();
  return { ...m.frontmatter, lang: lang as Lang, href: `${BLOG[lang as Lang]}${slug}/`, html, minutes: Math.max(2, Math.round(html.replace(/<[^>]+>/g, ' ').split(/\s+/).length / 200)), toc: m.getHeadings().filter((h: any) => h.depth === 2) } as Post;
}));
/** Eski tek dosyalık başlangıç yazıları da listede görünür. */
const guides = (['en', 'tr'] as const).map((lang) => ({ key: 'what-is-tarot', lang, href: POSTS[lang]!, order: 99, cards: [0, 1, 21], date: '2025-07-07', minutes: 5, html: '', toc: [],
  ...(lang === 'tr' ? { h1: 'Tarot nedir? Başlangıç rehberi', title: '', description: 'Tarot nereden gelir, deste nasıl kurulur, bir açılım nasıl okunur.' } : { h1: "What is tarot? A beginner's guide", title: '', description: 'Where tarot comes from, how a deck is built and how a reading works.' }) })) as Post[];
const ALL = [...raw, ...guides].sort((a, b) => a.order - b.order);

export const posts = (l: Lang) => ALL.filter((p) => p.lang === l);
export const articles = ALL.filter((p) => p.html);
export const postAlts = (key: string): Alt[] => { const a = LANGS.flatMap((lang) => ALL.filter((p) => p.lang === lang && p.key === key).map((p) => ({ lang, path: p.href }))); return a.length > 1 ? a : []; };
export const byKeys = (l: Lang, keys: string[]) => keys.map((k) => posts(l).find((p) => p.key === k)).filter(Boolean) as Post[];

/** Kart sayfasında gösterilecek yazılar: önce kartı doğrudan anlatanlar, sonra genel rehberler. */
export function postsForCard(l: Lang, id: number) {
  const court = id >= 22 && (id - 22) % 14 >= 10;
  return byKeys(l, [court ? 'court' : id < 22 ? 'birth-card' : 'read-yourself', id < 22 ? 'zodiac' : 'love-spread', 'reversed']);
}

export const resolve = (html: string, l: Lang) => html.replace(/<table>/g, '<div class="tbl"><table>').replace(/<\/table>/g, '</table></div>').replace(/href="(card|page|post):([\w-]+)"/g, (_, kind, v) => {
  const to = kind === 'card' ? cards(l)[+v] && path(l, 'cards', +v) : kind === 'page' ? path(l, v as PageType) : posts(l).find((p) => p.key === v)?.href;
  if (!to || to.includes('undefined')) throw new Error(`Blog bağlantısı çözülemedi: ${l} ${kind}:${v}`);
  return `href="${to}"`;
});
