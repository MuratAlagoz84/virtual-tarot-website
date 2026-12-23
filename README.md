# virtualtarotapp.com

Astro ile üretilen statik site, Vercel'de yayınlanır. Amacı arama trafiğini Virtual Tarot uygulamasına yönlendirmek ve destek/yasal sayfaları barındırmak.

| Komut | İş |
| --- | --- |
| `npm run dev` | Yerelde çalıştır |
| `npm run build` | `dist/` üret |
| `npm run check` | Kırık link, hreflang, canonical, başlık, sitemap denetimi (önce build) |
| `python3 scripts/import-app-content.py` | Kart verisini uygulama reposundan (`~/StudioProjects/tarot`) aktar |
| `node scripts/build-images.mjs` | Kart, paylaşım ve ekran görüntülerini üret |

- `src/lib/site.ts`: diller, adresler, mağaza bağlantıları. Yeni dil veya sayfa buradan başlar.
- `src/i18n/site/<dil>.json`: arayüz ve sayfa metinleri.
- `src/data/cards/<dil>.json`: otomatik üretilir, elle düzenlemeyin; düzeltmeleri import betiğine ekleyin.
- `src/data/extra/<dil>.txt`: siteye özgü aşk ve iş metinleri, her satır bir kart (`aşk|iş`). Şimdilik `en` ve `tr`.
- `src/content-blog/<dil>/<adres>.md`: blog yazıları. Aynı `key` dillerdeki yazıları eşler; sıra, kapak kartları ve araç `src/content-blog/keys.json` içindedir. `[](card:13)` gibi boş metinli bağlantıya kartın ya da sayfanın adı yazılır. Birden çok yazıyı tek metinden eklemek için: `scripts/blog-split.py`. Kart ve sayfa bağlantıları `[Ölüm](card:13)`, `[açılımlar](page:spreads)`, `[yazı](post:reversed)` biçiminde yazılır; yanlış bağlantı derlemeyi durdurur. Yeni yazıdan sonra `build-images.mjs` çalıştırın (paylaşım görseli).
- Yılda bir: `yeni-yil-tarot-acilimi.md` ve `new-year-tarot-spread.md` içindeki yılı ve yıl kartını güncelleyin, adresi değiştirmeyin.
- İçerik değişince `site.ts` içindeki `CONTENT_DATE` tarihini güncelleyin.

**Koymayın:** uygulamadaki eski (Aralık 2026 öncesi) uzun kart yorumları (biddytarot.com ile birebir aynıydı) ve 1971 U.S. Games baskısı kart görselleri. Uygulamada metni yeniden yazılan diller `import-app-content.py` içindeki `REWRITTEN` listesindedir; hi, ja, ko, zh henüz listede değil.

**Kart adı değişirse** adres de değişir: eski adres için `vercel.json` içine yönlendirme ekleyin.

**Değiştirmeyin:** `/support`, `/privacy-policy`, `/terms-of-use` adresleri. Mağazalar ve uygulama bunları kullanıyor.
