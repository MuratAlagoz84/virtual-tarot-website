// Sitenin tek adres ve dil haritası. Sayfalar, hreflang, menü ve sitemap buradan beslenir.
import enExtra from '../data/extra/en.txt?raw';
import trExtra from '../data/extra/tr.txt?raw';

export const SITE = 'https://www.virtualtarotapp.com';
export const EMAIL = 'capitapps@gmail.com';
export const DELETION_URL = 'https://muratalagoz84.github.io/virtual-tarot-data-delete/';
export const APP_STORE_ID = '1511281117';
export const PLAY_ID = 'com.muratalagoz.tarot12';
// İçerik gerçekten değiştiğinde güncelleyin (sitemap lastmod).
export const CONTENT_DATE = '2026-12-23';

export const LANGS = ['en', 'tr', 'es', 'fr', 'de', 'it', 'pt', 'ru', 'ja', 'zh', 'ko', 'ar', 'he', 'hi', 'az'] as const;
export type Lang = (typeof LANGS)[number];
export const RTL = new Set<string>(['ar', 'he']);
export const HREFLANG: Record<string, string> = { zh: 'zh-Hans' };
const LOCALE: Record<Lang, string> = { en: 'en_US', tr: 'tr_TR', es: 'es_ES', fr: 'fr_FR', de: 'de_DE', it: 'it_IT', pt: 'pt_BR', ru: 'ru_RU', ja: 'ja_JP', zh: 'zh_CN', ko: 'ko_KR', ar: 'ar_AR', he: 'he_IL', hi: 'hi_IN', az: 'az_AZ' };
export const ogLocale = (l: Lang) => LOCALE[l];

/** `text`, `meaning` ve `reading` yalnız metni yeniden yazılmış dillerde vardır. */
type Side = { text?: string; day: string; keywords: string; yesno: string; affirmation: string; lesson: string; symbolism: string; colors: string; mythology: string; history?: string; meditation: string; chakra: string };
export type Card = { id: number; name: string; en?: string; aka?: string; slug: string; element: string; astrology: string; number: string; imagery: string; numerology: string; meaning?: string; reading?: string; up: Side; rev: Side };

const uiFiles = import.meta.glob('../i18n/site/*.json', { eager: true, import: 'default' }) as Record<string, any>;
const cardFiles = import.meta.glob('../data/cards/*.json', { eager: true, import: 'default' }) as Record<string, Card[]>;
export const t = (l: Lang) => uiFiles[`../i18n/site/${l}.json`];
export const cards = (l: Lang) => cardFiles[`../data/cards/${l}.json`];

const parseExtra = (s: string) => s.trim().split('\n').map((x) => x.split('|') as [string, string]);
const EXTRA: Partial<Record<Lang, [string, string][]>> = { en: parseExtra(enExtra), tr: parseExtra(trExtra) };
export const extra = (l: Lang, id: number) => EXTRA[l]?.[id];

export type PageType = 'home' | 'cards' | 'daily' | 'yesno' | 'spreads' | 'support';
const EN = { cards: 'tarot-card-meanings', daily: 'daily-tarot-card', yesno: 'yes-or-no-tarot', spreads: 'tarot-spreads', support: 'support' };
const SEG: Partial<Record<Lang, typeof EN>> = {
  tr: { cards: 'tarot-kart-anlamlari', daily: 'gunluk-tarot-karti', yesno: 'evet-hayir-tarot', spreads: 'tarot-acilimlari', support: 'destek' },
  es: { cards: 'significado-cartas-tarot', daily: 'carta-del-dia', yesno: 'tarot-si-o-no', spreads: 'tiradas-de-tarot', support: 'soporte' },
  fr: { cards: 'signification-cartes-tarot', daily: 'carte-du-jour', yesno: 'tarot-oui-ou-non', spreads: 'tirages-de-tarot', support: 'assistance' },
  de: { cards: 'tarotkarten-bedeutung', daily: 'tageskarte', yesno: 'ja-nein-tarot', spreads: 'tarot-legesysteme', support: 'hilfe' },
  it: { cards: 'significato-carte-tarocchi', daily: 'carta-del-giorno', yesno: 'tarocchi-si-o-no', spreads: 'stese-tarocchi', support: 'assistenza' },
  pt: { cards: 'significado-cartas-tarot', daily: 'carta-do-dia', yesno: 'tarot-sim-ou-nao', spreads: 'tiragens-de-tarot', support: 'suporte' },
  az: { cards: 'tarot-kartlarinin-menalari', daily: 'gunun-karti', yesno: 'beli-xeyr-tarot', spreads: 'tarot-acilislari', support: 'destek' },
};

/** Sayfanın adresi. İngilizce ana sayfa ve /support kök adreste kalır: mağazalar bu adresi kullanıyor. */
export function path(l: Lang, type: PageType, cardId?: number): string {
  if (type === 'home') return l === 'en' ? '/' : `/${l}/`;
  if (type === 'support' && l === 'en') return '/support/';
  const base = `/${l}/${(SEG[l] ?? EN)[type]}/`;
  return cardId === undefined ? base : `${base}${cards(l)[cardId].slug}/`;
}
export const abs = (p: string) => SITE + p;

export type Alt = { lang: Lang; path: string };
export const alternates = (type: PageType, cardId?: number): Alt[] => LANGS.map((lang) => ({ lang, path: path(lang, type, cardId) }));

export const fill = (s: string, v: Record<string, string>) => s.replace(/\{(\w)\}/g, (_, k) => v[k] ?? '');

export const GROUPS = ['major', 'wands', 'cups', 'swords', 'pentacles'] as const;
export const groupOf = (id: number) => (id < 22 ? 'major' : GROUPS[1 + Math.floor((id - 22) / 14)]) as (typeof GROUPS)[number];
export const POPULAR = [0, 13, 16, 17, 6, 18, 10, 19, 15, 1, 36, 52];

const slugs = () => cards('en');
export const img = (id: number, small = false) => `/images/cards/${slugs()[id].slug}${small ? '-s' : ''}.webp`;
export const og = (id?: number) => `${SITE}/images/og/${id === undefined ? 'default' : slugs()[id].slug}.jpg`;
/** Uygulamanın Azerice ekran görüntüsü yok, en yakın dil Türkçe. */
export const shot = (l: Lang, n: number) => `/images/app/${l === 'az' ? 'tr' : l}-${n}.webp`;

export const appStore = () => `https://apps.apple.com/app/id${APP_STORE_ID}`;
/** Play Console, kurulumları utm bilgisiyle gösterir: hangi sayfa ve dil kurulum getiriyor görülür. */
export const playStore = (l: string, page: string) =>
  `https://play.google.com/store/apps/details?id=${PLAY_ID}&hl=${l}&referrer=${encodeURIComponent(`utm_source=website&utm_medium=${page}&utm_campaign=site_${l}`)}`;

export const BLOG = Object.fromEntries(LANGS.map((l) => [l, `/${l}/blog/`])) as Record<Lang, string>;
/** Markdown'a taşınmamış ilk başlangıç yazıları. */
export const POSTS = { en: '/en/blog/what-is-tarot/', tr: '/tr/blog/tarot-nedir/' } as Partial<Record<Lang, string>>;
export const PRIVACY = (l: Lang) => (l === 'tr' ? '/tr/privacy-policy/' : '/privacy-policy/');
