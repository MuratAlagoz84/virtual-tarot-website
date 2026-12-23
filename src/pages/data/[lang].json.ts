import { LANGS, cards, img, path, type Lang } from '../../lib/site';
export const getStaticPaths = () => LANGS.map((lang) => ({ params: { lang } }));
export const GET = ({ params }: { params: { lang: Lang } }) => {
  const l = params.lang;
  return new Response(JSON.stringify(cards(l).map((c) => ({
    n: c.name, u: path(l, 'cards', c.id), i: img(c.id),
    k: [c.up.keywords, c.rev.keywords], d: [c.up.day, c.rev.day], y: [c.up.yesno, c.rev.yesno],
  }))), { headers: { 'Content-Type': 'application/json' } });
};
