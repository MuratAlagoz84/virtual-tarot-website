#!/usr/bin/env python3
"""Uygulamadaki (tarot reposu) kart verisini src/data/cards/<dil>.json dosyalarına aktarır.

Kullanım: python3 scripts/import-app-content.py [tarot repo yolu]

ÖNEMLİ: Uygulamadaki eski uzun yorumlar biddytarot.com metniyle aynıydı. Kart
metinleri Aralık 2026'da dil dil özgün olarak yeniden yazıldı. Yalnız REWRITTEN
listesindeki dillerin genel anlam, düz, ters ve yorum alanları siteye alınır.
Bir dili listeye eklemeden önce uygulamadaki metninin yenilendiğini doğrulayın.
"""
import glob, json, os, re, sys, unicodedata
sys.path.insert(0, os.path.dirname(__file__))
from dart_lists import parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser('~/StudioProjects/tarot')
REWRITTEN = {'tr', 'en', 'de', 'es', 'fr', 'it', 'pt', 'ru', 'az', 'ar', 'he'}
SUITS = ['wands', 'cups', 'swords', 'pentacles']
FIELDS = dict(keywords='tarotKeywords', yesno='tarotYesOrNo', affirmation='tarotAffirmations',
              lesson='spiritualLesson', symbolism='tarotSymbolism', colors='tarotColors',
              mythology='tarotMythology', history='tarotHistoricalBackground',
              meditation='tarotMeditations', chakra='tarotChakra')
SINGLE = dict(element='tarotElements', astrology='tarotAstrologicalAssociations', number='tarotNumerology',
              imagery='tarotImageryDescriptions', numerology='tarotNumerologyDescription')
RANKS = ['ace', '2', '3', '4', '5', '6', '7', '8', '9', '10', 'page', 'knight', 'queen', 'king']

def minors(fmt):
    return {22 + s * 14 + r: fmt(s, r) for s in range(4) for r in range(14)}

# Uygulamadaki hatalı ya da aranmayan adların site karşılıkları
NAMES = {
    'en': {21: 'The World'},
    'tr': {2: 'Azize'},
    'es': {0: 'El Loco'},
    'pt': {1: 'O Mago', 7: 'O Carro', 8: 'A Força', 10: 'A Roda da Fortuna', 11: 'A Justiça',
           12: 'O Enforcado', 14: 'A Temperança', 21: 'O Mundo'},
    'it': {11: 'La Giustizia'},
    'ru': {1: 'Маг'},
    'ja': {2: '女教皇', **minors(lambda s, r: ['ワンド', 'カップ', 'ソード', 'ペンタクル'][s] + 'の' +
           (['エース'] + [str(i) for i in range(2, 11)] + ['ペイジ', 'ナイト', 'クイーン', 'キング'])[r])},
    'ko': {10: '운명의 수레바퀴', **minors(lambda s, r: ['완드', '컵', '소드', '펜타클'][s] + ' ' +
           (['에이스'] + [str(i) for i in range(2, 11)] + ['페이지', '기사', '여왕', '왕'])[r])},
    'zh': {13: '死神', **minors(lambda s, r: ['权杖', '圣杯', '宝剑', '星币'][s] +
           ['首牌', '二', '三', '四', '五', '六', '七', '八', '九', '十', '侍从', '骑士', '皇后', '国王'][r])},
    'hi': {0: 'मूर्ख', 2: 'उच्च पुजारिन', 5: 'धर्मगुरु', 9: 'साधु', 21: 'संसार',
           **minors(lambda s, r: ['छड़ी', 'कप', 'तलवार', 'पेंटेकल'][s] + (' की ' if r == 12 else ' का ') +
           ['इक्का', 'दो', 'तीन', 'चार', 'पांच', 'छह', 'सात', 'आठ', 'नौ', 'दस', 'पेज', 'योद्धा', 'रानी', 'राजा'][r])},
    'az': {0: 'Axmaq', 2: 'Baş Kahinə', 5: 'Baş Kahin', 7: 'Döyüş Arabası', 8: 'Güc', 16: 'Qüllə', 20: 'Məhkəmə',
           **minors(lambda s, r: ['Əsaların', 'Kubokların', 'Qılıncların', 'Tilsimlərin'][s] + ' ' +
           ['Tuzu', 'İkiliyi', 'Üçlüyü', 'Dördlüyü', 'Beşliyi', 'Altılığı', 'Yeddiliyi', 'Səkkizliyi',
            'Doqquzluğu', 'Onluğu', 'Paji', 'Cəngavəri', 'Kraliçası', 'Kralı'][r])},
}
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
}
# Metin içi düzeltmeler (regex)
TEXT = {
    'tr': [(r'\bYüksek Rahibe\b', 'Azize'), (r'\bBaşrahibe\b', 'Azize')],
    'es': [(r'\bTonto\b', 'Loco'), (r'\bPentáculos\b', 'Oros')],
    'pt': [(r'\bA Carroça\b', 'O Carro'), (r'\ba Carroça\b', 'o Carro'), (r'\bda Carroça\b', 'do Carro'),
           (r'\bCarroça\b', 'Carro'), (r'\bPendurado\b', 'Enforcado'), (r'\bMágico\b', 'Mago'), (r'\bPentáculos\b', 'Ouros')],
    'it': [(r'\bPagina di\b', 'Fante di'), (r'\bPentacoli\b', 'Denari')],
    'ru': [(r'\bВолшебник', 'Маг')],
    'ja': [('剣の(エース|ページ|騎士|女王|王|[0-9二三四五六七八九十])', r'ソードの\1')],
    'zh': [('杯子', '圣杯'), ('钱币', '星币')],
}
# Günlük metinde kartın kendi adı farklı yazılmışsa (yalnız küçük arkana) doğru adla değiştirilir
SUBJECT = {
    'tr': r"(?:Asa'nın|Kupa'nın|Kılıçların|Pentaklın) \w+|(?:İki|Üç|Dört|Beş|Altı|Yedi|Sekiz|Dokuz|On) Asa\b",
    'az': r"(?:Wandsın|Kupa|Qılıncın|Qılınc|Pentaklın|Pentakl) (?:Ası|Səhifəsi|Cəngavəri|Kraliçası|Kralı)|(?:İki|Üç|Dörd|Beş|Altı|Yeddi|Səkkiz|Doqquz|On) (?:Wands|Kupa|Qılınc|Pentakl)\b",
    'zh': r'(?:权杖|圣杯|宝剑|剑|星币)的?(?:.号|王牌|侍者|侍从|骑士|女王|皇后|国王)',
    'ko': r'(?:지팡이|완드|컵|검|소드|펜타클) (?:에이스|페이지|기사|여왕|왕|\d+)(?: (?=[는은]))?',
    'ja': r'(?:ワンド|カップ|ソード|剣|ペンタクル)の(?:エース|ペー?ジ|ペイジ|騎士|女王|王|10|[2-9]|[二三四五六七八九十])',
}
TEXT['tr'] += [(r'\bAptal\b', 'Budala'), (r'\bHiyerarşi?\b', 'Aziz'), (r'\bSavaşçı,', 'Savaş Arabası,'), ('Şans Çarkı', 'Kader Çarkı'),
               ('Asılı Adam', 'Asılan Adam'), (r'(?<!Yıkılan )\bKule,', 'Yıkılan Kule,'), ('Yargı kartı', 'Mahkeme kartı'), ('spontaneiteyi', 'spontanlığı')]
TEXT['zh'] += [('隐者', '隐士'), ('倒挂人', '倒吊人'), ('死亡卡', '死神牌'), ('魔鬼卡', '恶魔牌')]
TEXT['ja'] += [('死のカード', '死神のカード')]
TEXT['ko'] = [('여황후', '여황제'), ('은자는', '은둔자는')]
TEXT['fr'] = [(r"\bPage (?=d['e])", 'Valet '), (r"\bChevalier (?=(?:d['e]|inversé))", 'Cavalier ')]
TEXT['de'] = [(r'Die umgekehrte Seite der', 'Der umgekehrte Bube der'), (r'Die Seite der (\w+) symbolisieren', r'Der Bube der \1 symbolisiert'), ('Die Seite der', 'Der Bube der'),
              (r'Die umgekehrte Eins der', 'Das umgekehrte Ass der'), (r'Die Eins der (\w+) symbolisieren', r'Das Ass der \1 symbolisiert'), ('Die Eins der', 'Das Ass der'), ('Totenkopfkarte', 'Todeskarte')]
TEXT['hi'] = [('द ए Ace ऑफ', 'ऐस ऑफ'), ('द ए ऐस ऑफ', 'ऐस ऑफ'), ('Ace', 'ऐस'), ('spontaneity', 'सहजता')]
TEXT['ar'] = [('البطل', 'الأحمق'), (r'تشير الهرم', 'يشير المرشد')]
TEXT['az'] = [('Dəlil sizə', 'Axmaq sizə'), ('Yüksək Priçess', 'Baş Kahinə'), ('İyerarx', 'Baş Kahin'), ('Arabulucu', 'Döyüş Arabası'), ('Aydınlıq sizə', 'Ermiş sizə'),
              ('Fortune Təkəri', 'Taleh Təkəri'), ('Asılı Həmin', 'Asılmış Adam'), ('Temperance', 'Tarazlıq'), (r'ədalət kartı', 'Ədalət kartı')]
# Çeviride İngilizce kalmış kelimeler
TEXT['ru'] += [('ebb и flow', 'приливы и отливы'), ('Сurrender, release, new perspectives', 'Смирение, отпускание, новый взгляд'), ('перед upheaval', 'перед потрясениями'),
    ('и nurturing вашего', 'и заботы о'+' состоянии вашего'), ('для nurturing вашей', 'для заботы о вашей'), ('для nurturing ваших', 'для укрепления ваших'), ('для nurturing отношений', 'для укрепления отношений'),
    ('на nurturing ваших', 'на укреплении ваших'), ('и nurturing ваших', 'и развития ваших'), ('семейной discord и', 'семейном разладе и'), ('и gracefully transition', 'и плавно перехожу к новому'),
    ('символизирует juggling ответственн\\w+', 'символизирует умение совмещать обязанности')]
TEXT['ja'] += [('資源fulness', '機知'), (' ?spontaneity', '自発性'), (' ?archetype ?', '元型'), (' ?indulgence ?', '耽溺'), (' jugglingし', 'うまくやりくりし')]
TEXT['ko'] += [('자원fulness으로', '재치로'), ('자원fulness으?로', '재치로'), ('자원fulness과', '재치와'), ('자원fulness', '재치'), (' grounded 하라', ' 단단히 발을 디뎌라'), ('assertiveness의', '자기주장의'), ('결정-making', '의사 결정'), ('juggling 하고', '균형 있게 다루고')]
TEXT['zh'] += [('资源fulness', '足智多谋'), (' ?juggling', '兼顾')]
TEXT['ar'] += [('بطاقة Fool المقلوبة', 'بطاقة الأحمق المقلوبة'), ('يقود sphinxes اثنين', 'يقود تمثالي أبي الهول'), ('وسأ overcome', 'وسأتغلب على'), ('مث ideals', 'مُثُل'), ('والان withdrawal', 'والانسحاب'),
    ('و sphinx', 'وأبي الهول'), ('تخيل revelation مفاجئ', 'تخيل كشفًا مفاجئًا'), ('indecision', 'الحيرة'), ('للمشاعر overwhelming', 'للمشاعر الجارفة'), ('بوع awakening', 'بصحوة'), ('Manifestation', 'تجسيد')]
TEXT['hi'] += [('pitfalls', 'खतरों'), ('संसाधनfulness', 'सूझबूझ'), (r'अस्वस्थ ?Attachments', 'अस्वस्थ लगाव'), (r'अपने ?Attachments', 'अपने लगाव'), ('Attachments', 'लगाव'), ('upheaval', 'उथल-पुथल'), ('battered', 'घायल'),
    ('grievances', 'शिकायतों'), ('grief', 'दुख'), ('nostalgia', 'अतीत के मोह'), ('discern', 'परख'), ('कोGrace', 'को शालीनता'), ('को gracefully', 'को सहजता से'), ('स्पष्ट-minded', 'स्पष्ट सोच')]
TEXT['az'] += [('regal', 'əzəmətli'), ('authority simvolu', 'hakimiyyət simvolu'), ('Lack of feelings', 'Hiss çatışmazlığı'), ('və kindness', 'və xeyirxahlıq')]
ELEMENT = {'ja': {'空気': '風', '地球': '地'}, 'zh': {'空气': '风'}, 'az': {'Yer': 'Torpaq'}}
NONLATIN = {'ar', 'he', 'hi', 'ja', 'ko', 'ru', 'zh'}
SKIP = {'zh': {'history'}}  # uygulamada bu alan Çince yerine İngilizce kalmış

def slugify(s):
    s = s.replace('ı', 'i').replace('İ', 'i').replace('ə', 'e').replace('Ə', 'e').replace('ß', 'ss').replace('œ', 'oe')
    s = unicodedata.normalize('NFKD', s.lower()).encode('ascii', 'ignore').decode()
    return re.sub(r'[^a-z0-9]+', '-', re.sub(r"'", '-', s)).strip('-')

data = {}
for f in glob.glob(APP + '/lib/cardDetailsStrings/*.dart'):
    data[os.path.basename(f)[:2]] = parse(open(f, encoding='utf8').read())

en_names = [NAMES['en'].get(i, n) for i, n in enumerate(data['en']['tarotCardsNames'][:78])]
en_slugs = [slugify(n) for n in en_names]

for lang, d in sorted(data.items()):
    d.setdefault('spiritualLesson', d.get('spiritualLessons'))
    day = next(v for k, v in d.items() if 'OfTheDay' in k and len(v) == 156)
    new = lang in REWRITTEN
    names = []
    for i, n in enumerate(d['tarotCardsNames'][:78]):
        if new: names.append(n); continue
        n = NAMES.get(lang, {}).get(i, n)
        if lang == 'es': n = n.replace('Pentáculos', 'Oros')
        if lang == 'pt': n = n.replace('Pentáculos', 'Ouros')
        if lang == 'ar': n = n.replace('صفحة ', 'غلام ')
        if lang == 'it': n = n.replace('Pagina di', 'Fante di').replace('Pentacoli', 'Denari')
        names.append(n)

    def fix(s):
        if new: return re.sub(r'\s+', ' ', s).strip()  # özgün metin, düzeltme gerekmez
        for a, b in TEXT.get(lang, []): s = re.sub(a, b, s)
        if lang == 'ar':  # adlar İngilizce kalmış
            for j, n in enumerate(en_names): s = s.replace(n, names[j]) if j > 21 else s
        return re.sub(r'\s+', ' ', s).strip()

    def fix_day(i):
        s = fix(day[i])
        return re.sub(SUBJECT[lang], names[i % 78], s) if not new and lang in SUBJECT and i % 78 > 21 else s

    cards = []
    for i in range(78):
        c = dict(id=i, name=names[i], slug=en_slugs[i] if lang in NONLATIN else slugify(names[i]))
        if lang in NONLATIN: c['en'] = en_names[i]
        if i in AKA.get(lang, {}) and AKA[lang][i] != names[i]: c['aka'] = AKA[lang][i]
        for k, src in SINGLE.items(): c[k] = fix(d[src][i])
        c['element'] = ELEMENT.get(lang, {}).get(c['element'], c['element'])
        c['up'] = {'day': fix_day(i)}
        c['rev'] = {'day': fix_day(i + 78)}
        for k, src in FIELDS.items():
            if k in SKIP.get(lang, ()): continue
            c['up'][k], c['rev'][k] = fix(d[src][i]), fix(d[src][i + 78])
        if new:
            c['meaning'], c['reading'] = fix(d['tarotCardGeneralMeanings'][i]), fix(d['tarotCardGeneralInterpretation'][i])
            c['up']['text'], c['rev']['text'] = fix(d['tarotCardDefinitionsStraight'][i]), fix(d['tarotCardDefinitionsReversed'][i])
        cards.append(c)
    assert len({c['slug'] for c in cards}) == 78, (lang, 'slug tekrarı')
    json.dump(cards, open(f'{ROOT}/src/data/cards/{lang}.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print('ok', sorted(data), en_slugs[:3])
