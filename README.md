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
- İçerik değişince `site.ts` içindeki `CONTENT_DATE` tarihini güncelleyin.

**Koymayın:** uygulamadaki `tarotCardGeneralInterpretation` metni (biddytarot.com ile birebir aynı) ve 1971 U.S. Games baskısı kart görselleri.

**Değiştirmeyin:** `/support`, `/privacy-policy`, `/terms-of-use` adresleri. Mağazalar ve uygulama bunları kullanıyor.
