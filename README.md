# virtualtarotapp.com

Astro ile üretilen statik site, Vercel'de yayınlanır. Amacı arama trafiğini Virtual Tarot uygulamasına yönlendirmek ve destek/yasal sayfaları barındırmak.

| Komut | İş |
| --- | --- |
| `npm run dev` | Yerelde çalıştır |
| `npm run build` | `dist/` üret |
| `npm run check` | Kırık link, hreflang, canonical, başlık, sitemap denetimi (önce build) |
| `python3 scripts/import-app-content.py` | Kart verisini uygulama reposundan (`~/StudioProjects/tarot`) aktar |
| `node scripts/build-images.mjs` | Kart, paylaşım ve ekran görüntülerini üret |
| `node scripts/build-blog-og.mjs` | Yeni blog yazılarının eksik paylaşım görsellerini üret |

- `src/lib/site.ts`: diller, adresler, mağaza bağlantıları. Yeni dil veya sayfa buradan başlar.
- `src/i18n/site/<dil>.json`: arayüz ve sayfa metinleri.
- `src/data/cards/<dil>.json`: otomatik üretilir, elle düzenlemeyin; düzeltmeyi uygulamadaki metinde yapıp yeniden aktarın. Tek istisna `scripts/tr-duzeltmeler.json`: Türkçe "Kartın dersi" satırlarının "siz" hâli ve özgün anahtar kelimeler.
- Hitap: Türkçe ve Azerice "siz", Almanca "du". Kart metinleri, arayüz ve blog aynı hitabı kullanır.
- `src/content-blog/<dil>/<adres>.md`: blog yazıları. Aynı `key` dillerdeki yazıları eşler; sıra, kapak kartları ve araç `src/content-blog/keys.json` içindedir. `[](card:13)` gibi boş metinli bağlantıya kartın ya da sayfanın adı yazılır. Birden çok yazıyı tek metinden eklemek için: `scripts/blog-split.py`. Kart ve sayfa bağlantıları `[Ölüm](card:13)`, `[açılımlar](page:spreads)`, `[yazı](post:reversed)` biçiminde yazılır; yanlış bağlantı derlemeyi durdurur. Yeni yazıdan sonra `build-blog-og.mjs` çalıştırın (paylaşım görseli).
- Yılda bir: `yeni-yil-tarot-acilimi.md` ve `new-year-tarot-spread.md` içindeki yılı ve yıl kartını güncelleyin, adresi değiştirmeyin.
- İçerik değişince `site.ts` içindeki `CONTENT_DATE` tarihini güncelleyin.

## Ölçüm

- Ziyaretler: Vercel Web Analytics (çerezsiz, onay penceresi gerekmez). Ülke, sayfa, cihaz ve yönlendiren site Vercel panelindeki Analytics bölümünde.
- Mağaza tıklamaları orada `/go/ios` ve `/go/android` sayfaları olarak görünür (gerçek sayfa değildir); ülkeye göre süzmek için satıra tıklayın.
- Android indirmeleri: Play linklerindeki `utm_source=website`, `utm_medium=<sayfa>`, `utm_campaign=site_<dil>` etiketleri Play Console'da ve uygulamanın Firebase Analytics'inde görünür.
- iOS indirmeleri: App Store Connect > Analytics > Campaigns. Her dil ayrı kampanyadır (`site_tr`, `site_en` …), en az 5 indirmeden sonra listede görünür.

**Koymayın:** uygulamadaki eski (Aralık 2026 öncesi) kart metinleri (biddytarot.com ile aynıydı) ve 1971 U.S. Games baskısı kart görselleri.

**Kart adı değişirse** adres de değişir: eski adres için `vercel.json` içine yönlendirme ekleyin.

**Değiştirmeyin:** `/support`, `/privacy-policy`, `/terms-of-use` adresleri. Mağazalar ve uygulama bunları kullanıyor.

## Uygulamada henüz olmayan diller

`src/lib/site.ts` içindeki `SOON` listesi (pl, ro, cs, da, th) sitede olup mağazadaki uygulamada henüz olmayan dilleri tutar. Uygulama bu dillerle yayınlanınca: listeyi boşaltın, bu dillerin ekran görüntülerini `build-images.mjs` içine ekleyin ve bütün `src/i18n/site/*.json` dosyalarında "15 dil" cevabını 20 yapın.
