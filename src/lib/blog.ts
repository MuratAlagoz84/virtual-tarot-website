// Blog yazıları: src/content-blog/<dil>/<adres>.md. Aynı `key` değerini taşıyan yazılar birbirinin çevirisidir (hreflang).
// Sıra, kapak kartları ve araç: src/content-blog/keys.json
// Metin içi bağlantılar (metni boş bırakılırsa kartın ya da sayfanın adı yazılır): [Ölüm](card:13), [açılımlar](page:spreads), [yazı](post:reversed)
import keys from '../content-blog/keys.json';
import { BLOG, LANGS, POSTS, cards, path, t, type Alt, type Lang, type PageType } from './site';

export type Post = { key: string; lang: Lang; href: string; title: string; h1: string; description: string; date: string; order: number; cards: number[]; tool?: string; minutes: number; html: string; toc: { slug: string; text: string }[] };
const files = import.meta.glob('../content-blog/*/*.md', { eager: true }) as Record<string, any>;

const minutes = (html: string, lang: string) => {
  const text = html.replace(/<[^>]+>/g, ' ');
  if (lang === 'th') return Math.max(2, Math.round(text.replace(/\s/g, '').length / 900)); // Taycada kelimeler bitişik yazılır
  return Math.max(2, Math.round(/^(ja|zh|ko)$/.test(lang) ? text.replace(/\s/g, '').length / 500 : text.split(/\s+/).length / 200));
};
const raw = await Promise.all(Object.entries(files).map(async ([file, m]) => {
  const [, lang, slug] = file.match(/content-blog\/(\w+)\/([\w-]+)\.md$/)!;
  const html: string = await m.compiledContent();
  const meta = (keys as any)[m.frontmatter.key];
  if (!meta) throw new Error(`keys.json içinde yok: ${file}`);
  return { ...meta, ...m.frontmatter, lang: lang as Lang, href: `${BLOG[lang as Lang]}${slug}/`, html, minutes: minutes(html, lang), toc: m.getHeadings().filter((h: any) => h.depth === 2) } as Post;
}));
/** Eski tek dosyalık başlangıç yazıları da listede görünür. */
const guides = (['en', 'tr'] as const).map((lang) => ({ key: 'what-is-tarot', lang, href: POSTS[lang]!, order: 99, cards: [0, 1, 21], date: '2025-07-07', minutes: 5, html: '', toc: [],
  ...(lang === 'tr' ? { h1: 'Tarot nedir? Başlangıç rehberi', title: '', description: 'Tarot nereden gelir, deste nasıl kurulur, bir açılım nasıl okunur.' } : { h1: "What is tarot? A beginner's guide", title: '', description: 'Where tarot comes from, how a deck is built and how a reading works.' }) })) as Post[];
const ALL = [...raw, ...guides].sort((a, b) => a.order - b.order);

export const posts = (l: Lang) => ALL.filter((p) => p.lang === l);
export const articles = ALL.filter((p) => p.html);
export const postAlts = (key: string): Alt[] => { const a = LANGS.flatMap((lang) => ALL.filter((p) => p.lang === lang && p.key === key).map((p) => ({ lang, path: p.href }))); return a.length > 1 ? a : []; };
/** İstenen yazılardan üçü; o dilde olmayanların yerine sıradaki yazılar gelir. */
export const byKeys = (l: Lang, want: string[]) => { const all = posts(l); return [...new Set([...want.map((k) => all.find((p) => p.key === k)!).filter(Boolean), ...all])].slice(0, 3); };

/** Kart sayfasında gösterilecek yazılar: önce kartı doğrudan anlatanlar, sonra genel rehberler. */
export function postsForCard(l: Lang, id: number) {
  const court = id >= 22 && (id - 22) % 14 >= 10;
  return byKeys(l, [court ? 'court' : id < 22 ? 'birth-card' : 'read-yourself', id < 22 ? 'zodiac' : 'love-spread', 'reversed']);
}

export const resolve = (html: string, l: Lang) => html.replace(/<table>/g, '<div class="tbl"><table>').replace(/<\/table>/g, '</table></div>').replace(/href="(card|page|post):([\w-]+)">(<\/a>)?/g, (_, kind, v, empty) => {
  const post = kind === 'post' && posts(l).find((p) => p.key === v);
  const to = kind === 'card' ? cards(l)[+v] && path(l, 'cards', +v) : kind === 'page' ? path(l, v as PageType) : post && post.href;
  if (!to || to.includes('undefined')) throw new Error(`Blog bağlantısı çözülemedi: ${l} ${kind}:${v}`);
  const name = kind === 'card' ? cards(l)[+v].name : kind === 'page' ? t(l).nav[v] : post && post.h1;
  return `href="${to}">${empty ? `${name}</a>` : ''}`;
});
