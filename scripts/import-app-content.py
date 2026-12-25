#!/usr/bin/env python3
"""Uygulamadaki (tarot reposu) kart verisini src/data/cards/<dil>.json dosyalarına aktarır.

Kullanım: python3 scripts/import-app-content.py [tarot repo yolu]

Uygulamadaki eski uzun yorumlar biddytarot.com metniyle aynıydı; kart metinleri
Aralık 2026'da bütün dillerde özgün olarak yeniden yazıldı. Uygulamanın daha eski bir
sürümünden aktarmayın. Metin hatası bulursanız burada değil uygulamada düzeltin.
Tek istisna tr-duzeltmeler.json: "Kartın dersi" satırlarının "siz" hâli ve özgün anahtar kelimeler.
Uygulama da aynı metinlere geçince dosya zararsızca etkisiz kalır.
Kart adı değişirse adres de değişir: betik bunu yazar, vercel.json'a yönlendirme ekleyin.
"""
import glob, json, os, re, sys, unicodedata
sys.path.insert(0, os.path.dirname(__file__))
from dart_lists import parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser('~/StudioProjects/tarot')
FIELDS = dict(keywords='tarotKeywords', yesno='tarotYesOrNo', affirmation='tarotAffirmations',
              lesson='spiritualLesson', symbolism='tarotSymbolism', colors='tarotColors',
              mythology='tarotMythology', history='tarotHistoricalBackground',
              meditation='tarotMeditations', chakra='tarotChakra')
SINGLE = dict(element='tarotElements', astrology='tarotAstrologicalAssociations', number='tarotNumerology',
              imagery='tarotImageryDescriptions', numerology='tarotNumerologyDescription')
# Aynı kartın sık aranan diğer adı
AKA = {
    'tr': {2: 'Başrahibe', 5: 'Başrahip', 7: 'Araba', 9: 'Münzevi', 10: 'Şans Çarkı', 14: 'Ölçülülük', 16: 'Kule', 20: 'Yargı'},
    'de': {3: 'Die Herrscherin', 4: 'Der Herrscher', 5: 'Der Hohepriester', 8: 'Die Kraft', 9: 'Der Eremit', 20: 'Das Urteil'},
    'fr': {0: 'Le Mat', 1: 'Le Bateleur', 2: 'La Papesse', 5: 'Le Pape', 9: "L'Hermite", 13: "L'Arcane sans nom", 16: 'La Maison Dieu'},
    'es': {2: 'La Suma Sacerdotisa', 5: 'El Sumo Sacerdote', 6: 'Los Amantes'},
    'it': {1: 'Il Bagatto', 2: 'La Papessa', 6: "L'Amante"},
    'pt': {5: 'O Papa', 6: 'Os Amantes', 32: 'Pajem de Paus', 46: 'Pajem de Copas', 60: 'Pajem de Espadas', 74: 'Pajem de Ouros'},
    'ru': {0: 'Дурак', 2: 'Высшая Жрица', 5: 'Верховный жрец', 11: 'Справедливость', 20: 'Страшный суд'},
    'az': {9: 'Ermiş', 10: 'Taleh Təkəri'},
    'hi': {16: 'टॉवर'},
    'ja': {6: '恋人'},
    'pl': {1: 'Magik', 2: 'Kapłanka', 5: 'Kapłan', 8: 'Moc', 20: 'Sąd'},
    'ro': {1: 'Magul', 5: 'Marele Preot', 9: 'Pustnicul', 14: 'Temperanța'},
    'cs': {1: 'Kouzelník', 2: 'Papežka', 5: 'Hierofant', 20: 'Poslední soud'},
    'da': {5: 'Hierofanten'},
    'th': {0: 'คนโง่', 10: 'วงล้อแห่งโชคชะตา'},
}
# Türkçede uygulama metni → sitedeki hâli (sayfanın geri kalanı "siz" diyor)
TR_FIX = json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/tr-duzeltmeler.json', encoding='utf8'))
NONLATIN = {'ar', 'he', 'hi', 'ja', 'ko', 'ru', 'th', 'zh'}

def slugify(s):
    s = s.replace('ı', 'i').replace('İ', 'i').replace('ə', 'e').replace('Ə', 'e').replace('ß', 'ss').replace('œ', 'oe')
    for a, b in (('ł', 'l'), ('Ł', 'l'), ('ø', 'oe'), ('Ø', 'oe'), ('æ', 'ae'), ('Æ', 'ae'), ('å', 'aa'), ('Å', 'aa')): s = s.replace(a, b)
    s = unicodedata.normalize('NFKD', s.lower()).encode('ascii', 'ignore').decode()
    return re.sub(r'[^a-z0-9]+', '-', re.sub(r"'", '-', s)).strip('-')

data = {}
for f in glob.glob(APP + '/lib/cardDetailsStrings/*.dart'):
    data[os.path.basename(f)[:2]] = parse(open(f, encoding='utf8').read())
en_names = data['en']['tarotCardsNames'][:78]
clean = lambda s: re.sub(r'\s+', ' ', s).strip()
paras = lambda s: [clean(x) for x in re.split(r'\n+', s.strip()) if x.strip()]

def reading(s):
    """Uzun yorum: genel paragraf, sonra "Aşk: …", "İş ve para: …", "Kişisel gelişim: …" (etiket sayfada başlık olur)."""
    general, love, work, growth, *rest = paras(s)
    parts = [re.match(r'[^:：]{1,40}[:：]\s*(.+)', x).group(1) for x in (love, work, growth)]
    return dict(reading=general, love=parts[0], work=parts[1], growth=[parts[2], *rest])

for lang, d in sorted(data.items()):
    d.setdefault('spiritualLesson', d.get('spiritualLessons'))
    day = next(v for k, v in d.items() if 'OfTheDay' in k and len(v) == 156)
    cards = []
    for i, name in enumerate(d['tarotCardsNames'][:78]):
        c = dict(id=i, name=name, slug=slugify(en_names[i] if lang in NONLATIN else name))
        if lang in NONLATIN: c['en'] = en_names[i]
        if AKA.get(lang, {}).get(i, name) != name: c['aka'] = AKA[lang][i]
        for k, src in SINGLE.items(): c[k] = clean(d[src][i])
        c['up'], c['rev'] = {'day': clean(day[i])}, {'day': clean(day[i + 78])}
        for k, src in FIELDS.items(): c['up'][k], c['rev'][k] = clean(d[src][i]), clean(d[src][i + 78])
        if lang == 'tr':
            for s in (c['up'], c['rev']):
                for k in ('lesson', 'keywords'):
                    if s[k] not in TR_FIX and s[k] not in TR_FIX.values(): print('tr-duzeltmeler.json içinde yok, kontrol edin:', i, k, s[k])
                    s[k] = TR_FIX.get(s[k], s[k])
        c['meaning'] = paras(d['tarotCardGeneralMeanings'][i])
        c.update(reading(d['tarotCardGeneralInterpretation'][i]))
        c['up']['text'], c['rev']['text'] = clean(d['tarotCardDefinitionsStraight'][i]), clean(d['tarotCardDefinitionsReversed'][i])
        cards.append(c)
    assert len({c['slug'] for c in cards}) == 78, (lang, 'slug tekrarı')
    out = f'{ROOT}/src/data/cards/{lang}.json'
    if os.path.exists(out):
        for old, new in zip(json.load(open(out, encoding='utf8')), cards):
            if old['slug'] != new['slug']: print('ADRES DEĞİŞTİ, yönlendirme ekleyin:', lang, old['slug'], '→', new['slug'])
    json.dump(cards, open(out, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print('tamam', sorted(data))
