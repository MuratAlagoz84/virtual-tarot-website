import { LANGS, cards, groupOf, img, path, type Lang } from '../../../lib/site';
export const getStaticPaths = () => LANGS.map((lang) => ({ params: { lang } }));
/** Üç kart aracının metinleri. Yalnız ziyaretçi ilk kartı açınca indirilir. */
export const GET = ({ params }: { params: { lang: Lang } }) => {
  const l = params.lang;
  return new Response(JSON.stringify(cards(l).map((c) => ({
    n: c.name, u: path(l, 'cards', c.id), i: img(c.id), g: groupOf(c.id),
    k: [c.up.keywords, c.rev.keywords], t: [c.up.text, c.rev.text], s: [c.up.lesson, c.rev.lesson], l: c.love, w: c.work,
  }))), { headers: { 'Content-Type': 'application/json' } });
};
