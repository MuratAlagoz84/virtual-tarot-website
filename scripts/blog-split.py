"""Tek dosyada yazılmış blog metnini src/content-blog/<dil>/*.md dosyalarına böler.
Kullanım: python3 scripts/blog-split.py <dil> < metin
Başlık satırı: === adres | key | title | h1 | description
@@birth A|B|C   ardından 22 satır: 1-22 numaralı doğum kartı tablosu
@@zodiac A|B|C|D|burçlar(,)|Ateş,Toprak,Hava,Su   burç tablosu
@@major A|B|C   ardından 22 satır (0-21): düz|ters   Büyük Arkana tablosu
@@cross   Kelt Haçı yerleşim çizimi
"""
import sys, json, os, re, datetime
lang = sys.argv[1]
groups = json.load(open(f'src/i18n/site/{lang}.json'))['groups']
suit = {0: 'wands', 1: 'pentacles', 2: 'swords', 3: 'cups'}
D = [(3,21,4,19),(4,20,5,20),(5,21,6,20),(6,21,7,22),(7,23,8,22),(8,23,9,22),(9,23,10,22),(10,23,11,21),(11,22,12,21),(12,22,1,19),(1,20,2,18),(2,19,3,20)]
C = [4,5,6,7,8,9,11,13,14,15,17,18]
def day(m, d):
    if lang in ('ja', 'zh'): return f'{m}月{d}日'
    if lang == 'ko': return f'{m}월 {d}일'
    if lang == 'cs': return f'{d}. {m}.'
    if lang == 'da': return f'{d}.{m}.'
    return f'{d:02}.{m:02}' if lang in ('de', 'ru', 'az', 'he', 'pl', 'ro') else f'{d:02}/{m:02}'
def table(head, rows): return '\n'.join('| ' + ' | '.join(r) + ' |' for r in [head, ['---'] * len(head), *rows])
def expand(body):
    out, L = [], body.split('\n'); i = 0
    while i < len(L):
        if L[i].startswith('@@birth '):
            rows = L[i + 1:i + 23]; assert len(rows) == 22 and all(rows), (lang, 'birth 22 satır olmalı', rows[-1])
            out.append(table(L[i][8:].split('|'), [[str(n), f'[](card:{n % 22})', r.strip()] for n, r in enumerate(rows, 1)])); i += 23
        elif L[i] == '@@cross':
            out.append('<div class="cross" dir="ltr" aria-hidden="true">' + ''.join(f'<span>{n}</span>' for n in range(1, 11)) + '</div>'); i += 1
        elif L[i].startswith('@@major '):
            rows = [r.split('|') for r in L[i + 1:i + 23]]; assert len(rows) == 22 and all(len(r) == 2 and all(r) for r in rows), (lang, 'major 22 satır olmalı', rows)
            out.append(table(L[i][8:].split('|'), [[f'[](card:{n})', *map(str.strip, r)] for n, r in enumerate(rows)])); i += 23
        elif L[i].startswith('@@zodiac '):
            a, b, c, d, signs, el = L[i][9:].split('|'); signs = re.split('[,،、]', signs); el = re.split('[,،、]', el); assert len(signs) == 12 and len(el) == 4, (lang, signs, el)
            out.append(table([a, b, c, d], [[signs[k].strip(), f'{day(*D[k][:2])} – {day(*D[k][2:])}', f'[](card:{C[k]})', f'{el[k % 4].strip()} · {groups[suit[k % 4]][0]}'] for k in range(12)])); i += 1
        else: out.append(L[i]); i += 1
    return '\n'.join(out)
os.makedirs(f'src/content-blog/{lang}', exist_ok=True)
for part in re.split(r'^=== ', sys.stdin.read(), flags=re.M)[1:]:
    head, body = part.split('\n', 1)
    slug, key, title, h1, desc = [x.strip() for x in head.split(' | ')]
    q = lambda s: json.dumps(s, ensure_ascii=False)
    open(f'src/content-blog/{lang}/{slug}.md', 'w').write(f"---\nkey: {key}\ndate: '{datetime.date.today()}'\ntitle: {q(title)}\nh1: {q(h1)}\ndescription: {q(desc)}\n---\n{expand(body.strip())}\n")
    print(lang, slug, len(title), len(desc), len(body.split()))
