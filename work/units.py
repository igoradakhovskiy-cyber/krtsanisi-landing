#!/usr/bin/env python3
"""Квартиры в продаже: прайс застройщика «KRTSANISI PRICE FINAL.xlsx» (Google Drive, версия от 01.12.2026)
переписан сюда строками. Скрипт собирает из них метки корпусов на генплане и список квартир
и вставляет их в index.html между метками <!-- pins:start/end --> и <!-- units:start/end -->.

Запуск из папки landing:  python3 work/units.py   (потом python3 i18n/build.py)
Когда придёт новый прайс: правим строки ниже (продана квартира: удалить строку) и запускаем снова.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / 'index.html'

# корпус, этаж, номер, тип, вид, жилая, летняя (терраса), сад или бассейн, общая, цена
DATA = """
23|6|48|3|two|92.9|31.4||124.3|472340
23|7|50|PH4|two|222.0|267.4|30.3|519.7|1700000
24|7|23|PH4|two|222.0|267.4|30.3|519.7|1700000
30|7|43|PH4|two|223.7|98.4|18.6|340.7|1500000
31|5|17|3|two|117.7|33.9||151.6|591240
32|6|44|4|two|127.7|41.7||169.4|626780
32|6|45|3|two|89.5|31.4||120.9|447330
33|6|23|4|two|126.9|41.4||168.3|622710
33|7|25|3|two|110.5|34.2||144.7|549860
34|6|47|3|two|92.4|31.9||124.3|459910
34|6|48|4|two|127.8|41.9||169.7|627890
35|5|68|2|square|69.8|22.5||92.3|359970
35|6|70|3|two|102.6|33.4||136|544000
35|7|72|PH3|two|143.9|111.7|14.8|270.4|1206525
36|1|4|2|park|74.8|20.5|34.8|130.1|297897
36|1|6|2|park-c|68.4|39.6|39.5|147.5|347165
36|1|7|2|yard-c|53.4|32.8||86.2|284460
36|2|10|3|park|93.6|38.8||132.4|436920
36|2|11|2|park-c|68.4|44.7||113.1|373230
36|2|12|2|yard-c|53.4|32.7||86.1|275520
36|3|16|2|park-c|68.4|51.6||120|408000
36|4|20|3|park|93.6|38.8||132.4|476640
36|4|21|2|park-c|68.4|44.7||113.1|418470
36|4|22|2|yard-c|53.4|32.7||86.1|309960
36|5|25|3|park|93.6|41.5||135.1|499870
36|5|26|2|park-c|68.4|51.6||120|456000
36|5|28|1|yard|39.2|12.3||51.5|198275
37|1|39|2|park|75.1|20.9|35.6|131.6|301080
37|4|58|2|park|69.8|27.6||97.4|350640
37|5|64|2|park|69.8|33||102.8|380360
37|5|65|1|yard|40.3|11.7||52|200200
37|6|70|2|park|69.8|27.6||97.4|370120
37|6|71|1|yard|40.3|11.7||52|197600
37|6|72|1|yard|40.2|12.4||52.6|199880
38|1|81|2|park|77|20.7|35.1|132.8|304870
38|4|98|2|park|69.8|26.5||96.3|346680
38|5|102|1|yard|40.3|10.5||50.8|195580
38|6|110|2|park|69.8|26.5||96.3|365940
39|1|122|2|yard-c|52.7|31.5||84.2|261020
39|1|123|2|park-c|68.4|38.2|38.6|145.2|335593
39|2|132|3|park|93.5|38.7||132.2|423040
39|3|137|2|yard-c|52.7|33.8||86.5|285450
39|4|144|2|yard-c|52.7|32.5||85.2|306720
39|4|146|3|park|93.5|38.7||132.2|475920
39|4|149|1|yard|44.5|11.6||56.1|210375
39|5|151|2|yard-c|52.7|33.8||86.5|320050
39|5|152|2|park-c|68.4|51.6||120|456000
39|5|156|1|yard|44.5|13.5||58|217500
39|6|157|1|yard|40.2|10.5||50.7|195195
39|6|158|2|yard-c|52.7|25.5||78.2|297160
39|6|159|2|park-c|68.4|38.3||106.7|405460
39|6|160|3|park|93.5|38.7||132.2|502360
39|6|161|2|park|69.8|27.6||97.4|370120
39|6|162|1|yard|40.4|10.7||51.1|191625
39|6|163|1|yard|44.5|11.6||56.1|210375
40|1|6|2|park-c|68.4|38.2|38.6|145.2|342998
40|1|7|2|yard-c|52.7|31.5||84.2|261020
40|2|11|2|park-c|68.4|44.8||113.2|384880
40|2|12|2|yard-c|52.7|32.5||85.2|272640
40|4|20|3|park|93.6|38.8||132.4|476640
40|4|22|2|yard-c|52.7|32.5||85.2|306720
40|6|29|1|yard|44.5|10.5||55|198000
40|6|30|3|park|93.6|38.8||132.4|503120
41|1|39|2|park|75.1|20.9|35.6|131.6|280551
41|1|40|2|park|69.9|19.3|32.9|122.1|260582
41|2|45|2|park|69.8|26.5||96.3|327420
41|4|58|2|park|69.8|27.6||97.4|350640
41|6|69|2|park|69.8|26.5||96.3|365940
41|6|70|2|park|69.8|27.6||97.4|370120
41|6|71|1|yard|40.3|11.7||52|187200
42|5|104|2|park|69.8|26.5||96.3|356310
42|5|106|2|park|69.9|19.3||89.2|330040
43|3|137|2|yard-c|53.4|34||87.4|297160
43|3|138|2|park-c|68.4|51.6||120|420000
43|3|139|3|park|93.5|41.4||134.9|472150
43|3|141|1|yard|40.4|10.7||51.1|173740
43|3|142|1|yard|44.5|13.5||58|197200
43|5|151|2|yard-c|53.4|34||87.4|314640
43|5|153|3|park|93.5|41.4||134.9|499130
43|5|154|2|park|69.8|33||102.8|380360
MFB|3|4|2|back-c|75.29|42.51||117.8|300626
MFB|3|6|2|front-c|75.29|42.51||117.8|321594
MFB|3|11|2|front-c|75.28|42.56|42.76|160.6|366329
MFB|3|14|2|back-c|71.68|42.56|21.42|135.66|314731
MFB|6|45|S|back|38.8|19.6||58.8|158760
MFB|6|48|2|back-c|75.29|42.51||117.8|326542
MFB|6|59|2|back-c|71.68|42.56||114.24|315417
MFB|7|63|2|back-c|75.59|41.56||118.15|336137
MFB|7|69|S|front|32.96|10.04||43|144695
MFB|7|74|2|back-c|71.89|42.56||114.45|324351
MFB|8|75|S|back|38.9|19.61||58.51|180035
MFB|8|76|S|back|32.96|10.04||43|140137
MFB|8|77|S|back|33.33|10.05||43.38|141636
MFB|8|78|2|back-c|75.59|42.56||118.15|373354
MFB|8|82|S|front|33.33|10.05||43.38|162154
MFB|8|83|S|front|32.96|10.04||43|160734
MFB|8|84|S|front|32.96|10.04||43|160734
MFB|8|86|2|front-c|75.59|42.56||118.15|396748
MFB|8|88|S|forest|24.55|10.02||34.57|118299
MFB|8|89|2|back-c|71.89|42.56||114.45|360289
"""

# очереди: подпись, срок, дата сдачи для калькулятора (ГГГГ-ММ, пусто: сдан), корпуса
GROUPS = [
    ('a', 'Корпуса 22-30', 'сданы, в них живут', '', ('23', '24', '30')),
    ('b', 'Корпуса 31-35', 'сентябрь 2027', '2027-09', ('31', '32', '33', '34', '35')),
    ('c', 'Корпуса 36-39', 'март 2029', '2029-03', ('36', '37', '38', '39')),
    ('d', 'Корпуса 40-43', 'декабрь 2029', '2029-12', ('40', '41', '42', '43')),
    ('m', 'MFB, блок A', 'декабрь 2028', '2028-12', ('MFB',)),
]
GROUP_OF = {b: g for g in GROUPS for b in g[4]}

# метки на генплане (masterplan numbered.jpg, обрезка 0.03-0.80 по высоте): проценты кадра
PIN_XY = {'23': (44.7, 56.4), '24': (42.4, 59.6), '30': (43.8, 34.4), '31': (37.1, 43.3), '32': (35.4, 46.3),
          '33': (32.6, 50.5), '34': (30.1, 53.8), '35': (28.4, 56.7), '36': (44.3, 19.2), '37': (42.5, 21.3),
          '38': (40.4, 24.3), '39': (37.7, 27.5), '40': (30.0, 38.0), '41': (26.8, 42.0), '42': (24.4, 45.8),
          '43': (21.0, 49.3), 'MFB': (83.5, 73.9)}

TYPE = {'S': 'Студия', '1': '1 спальня', '2': '2 спальни', '3': '3 спальни', '4': '4 спальни',
        'PH3': 'Пентхаус, 3 спальни', 'PH4': 'Пентхаус, 4 спальни'}
BED = {'S': 's', '1': '1', '2': '2', '3': '3', '4': '4', 'PH3': 'ph', 'PH4': 'ph'}
VIEW = {'two': 'окна на две стороны', 'square': 'вид на сквер', 'park': 'вид на парк', 'park-c': 'угловая, вид на парк',
        'yard': 'окна во двор', 'yard-c': 'угловая, окна во двор', 'back': 'окна во двор', 'back-c': 'угловая, окна во двор',
        'front': 'окна на площадь', 'front-c': 'угловая, окна на площадь', 'forest': 'вид на лес'}
# типовые планировки из презентаций: (очередь, тип) -> картинка, ширина, высота, подпись
PLANS = {
    ('a', 'PH4'): ('plan-a-ph', 'Типовой пентхаус корпусов 26-30'),
    ('b', '2'): ('plan-b-2', 'Типовая квартира с двумя спальнями, корпуса 31-35'),
    ('b', 'PH3'): ('plan-b-ph', 'Типовой пентхаус корпусов 31-35'),
    ('c', '1'): ('plan-c-1', 'Типовая квартира с одной спальней, корпуса 36-39'),
    ('c', '2'): ('plan-c-2', 'Типовая квартира с двумя спальнями, корпуса 36-39'),
    ('c', '3'): ('plan-c-3', 'Типовая квартира с тремя спальнями, корпуса 36-39'),
    ('d', '1'): ('plan-d-1', 'Типовая квартира с одной спальней, корпуса 40-43'),
    ('d', '2'): ('plan-d-2', 'Типовая квартира с двумя спальнями, корпуса 40-43'),
    ('d', '3'): ('plan-d-3', 'Типовая квартира с тремя спальнями, корпуса 40-43'),
    ('m', 'S'): ('plan-m-s', 'Типовая студия в MFB'),
    ('m', '2'): ('plan-m-2', 'Типовые апартаменты с двумя спальнями в MFB'),
}
RENO = [('reno-living', 'Гостиная'), ('reno-kitchen', 'Кухня'), ('reno-bed', 'Спальня'), ('reno-bath', 'Ванная'),
        ('reno-dining', 'Гостиная со столовой'), ('reno-terrace', 'Терраса с газоном'), ('reno-garden', 'Терраса первого этажа')]
MFBI = [('mfb-living', 'Гостиная'), ('mfb-kitchen', 'Кухня'), ('mfb-bed', 'Студия'), ('mfb-bed2', 'Спальня'), ('mfb-bath', 'Ванная')]

NB = '&nbsp;'
SIZES = {l.split()[0]: (int(l.split()[1]), int(l.split()[2])) for l in (ROOT / 'work' / 'image-sizes.txt').read_text().splitlines() if l.strip()}


def num(x, dec=1):
    """Русская запись: 86,5 и 1&nbsp;200."""
    s = f'{x:,.{dec}f}'.rstrip('0').rstrip('.') if dec else f'{round(x):,}'
    return s.replace(',', NB).replace('.', ',')


def money(x):
    return '$' + num(round(x), 0)


def esc(s):
    return s.replace('&', '&amp;').replace('"', '&quot;')


def parse():
    rows = []
    for line in DATA.strip().splitlines():
        b, fl, n, t, v, liv, summ, gy, tot, pr = line.split('|')
        rows.append(dict(b=b, fl=int(fl), n=n, t=t, v=v, liv=float(liv), sum=float(summ), gy=float(gy) if gy else 0.0,
                         tot=float(tot), pr=int(pr), g=GROUP_OF[b][0]))
    return rows


def unit_html(u, i):
    g = GROUP_OF[u['b']]
    gid, gname, gwhen, gdate = g[0], g[1], g[2], g[3]
    pool = u['t'].startswith('PH')
    extra = ''
    if u['gy']:
        extra = f'<span>{"бассейн" if pool else "сад"}</span> {num(u["gy"])}{NB}м²'
    where = (f'<span>корпус</span> {u["b"]}, <span>этаж</span> {u["fl"]}' if u['b'] != 'MFB'
             else f'<span>MFB</span>, <span>этаж</span> {u["fl"]}')
    first = u['pr'] * 0.2
    plan = PLANS.get((gid, u['t']))
    if plan:
        img, cap = plan
        w, h = SIZES[img]
        planfig = (f'<figure class="lot__plan"><a href="img/{img}-{min(900, w)}.webp" data-lightbox data-caption="{esc(cap)}">'
                   f'<img src="img/{img}-480.webp" srcset="img/{img}-480.webp 480w, img/{img}-{min(900, w)}.webp {min(900, w)}w" '
                   f'sizes="(min-width: 60rem) 420px, 90vw" width="{w}" height="{h}" alt="{esc(cap)}" loading="lazy"></a>'
                   f'<figcaption>{cap}</figcaption></figure>')
    else:
        planfig = ('<div class="lot__plan lot__plan--none"><p>Планировку этой квартиры пришлём вместе с ценой '
                   'и графиком оплаты.</p></div>')
    shots = 'mfb' if gid == 'm' else 'reno'
    if gdate:
        pay = (f'<div><dt>первый взнос 20%</dt><dd>{money(first)}</dd></div>'
               f'<div><dt>остаток без процентов до сдачи</dt><dd>{money(u["pr"] - first)}</dd></div>'
               f'<div class="lot__month" data-month="{gdate}" data-rest="{round(u["pr"] - first)}" hidden><dt></dt><dd></dd></div>')
    else:
        pay = (f'<div><dt>корпус сдан</dt><dd>оплата при сделке</dd></div>'
               f'<div><dt>при полной оплате</dt><dd>скидка 5%</dd></div>')
    specs = [('этаж', str(u['fl'])), ('вид из окон', VIEW[u['v']]), ('жилая площадь', f'{num(u["liv"])}{NB}м²'), ('терраса', f'{num(u["sum"])}{NB}м²')]
    if u['gy']:
        specs.append(('бассейн' if pool else 'сад', f'{num(u["gy"])}{NB}м²'))
    specs += [('общая площадь', f'{num(u["tot"])}{NB}м²'), ('цена за м²', money(u['pr'] / u['tot']))]
    spec_html = ''.join(f'<div><dt>{a}</dt><dd>{b}</dd></div>' for a, b in specs)
    return f'''<details class="lot" data-g="{gid}" data-b="{u['b']}" data-bed="{BED[u['t']]}" data-price="{u['pr']}" data-n="{u['n']}" data-area="{u['tot']}">
  <summary>
    <span class="lot__name"><b>№{NB}{u['n']}</b><small>{where}</small></span>
    <span class="lot__type"><b>{TYPE[u['t']]}</b></span>
    <span class="lot__area">{num(u['tot'])}{NB}м²<small>{extra}</small></span>
    <span class="lot__when">{gwhen}</span>
    <span class="lot__price">{money(u['pr'])}</span>
    <span class="lot__toggle" aria-hidden="true"></span>
  </summary>
  <div class="lot__more">
    {planfig}
    <div class="lot__info">
      <dl class="lot__specs">{spec_html}</dl>
      <dl class="lot__pay">{pay}</dl>
      <div class="lot__shots" data-shots="{shots}"></div>
      <div class="lot__act"><a class="btn" href="#contact" data-lead="unit" data-source="lot"><span>Запросить эту квартиру</span><svg class="ico-arrow" viewBox="0 0 16 16" aria-hidden="true"><path d="M3.5 12.5 12.5 3.5M5 3.5h7.5V11"/></svg></a></div>
    </div>
  </div>
</details>'''


def main():
    rows = parse()
    rows.sort(key=lambda u: u['pr'])
    units = '\n'.join(unit_html(u, i) for i, u in enumerate(rows))
    pins = []
    for b, (x, y) in PIN_XY.items():
        lots = [u for u in rows if u['b'] == b]
        g = GROUP_OF[b][0]
        label = 'MFB' if b == 'MFB' else b
        pins.append(f'<button class="bpin" type="button" data-g="{g}" data-b="{b}" style="--x:{x}%;--y:{y}%" aria-pressed="false">'
                    f'<span class="sr-only">Корпус</span> <b>{label}</b> <span class="sr-only">квартир в продаже:</span> <i>{len(lots)}</i></button>')
    tpl = []
    for key, shots, note in (('reno', RENO, 'Квартира в посёлке после ремонта, фото'), ('mfb', MFBI, 'Интерьер апартаментов MFB, визуализация')):
        h = 427 if key == 'reno' else 452
        lis = ''.join(f'<li><a href="img/{n}-1600.webp" data-lightbox data-caption="{c}"><img src="img/{n}-640.webp" width="640" height="{h}" alt="{c}" loading="lazy"></a></li>' for n, c in shots)
        tpl.append(f'<template id="shots-{key}"><p>{note}</p><ul data-lb-set>{lis}</ul></template>')
    units += '\n' + '\n'.join(tpl)
    GPIN = {'a': (51, 47), 'b': (33, 61), 'c': (41, 22.5), 'd': (22, 36.5), 'm': (83.5, 70)}
    for gid, gname, gwhen, gdate, blds in GROUPS:
        x, y = GPIN[gid]
        n = len([u for u in rows if u['g'] == gid])
        short = gname.replace('Корпуса ', '').replace(', блок A', '')
        pins.append(f'<button class="gpin{" gpin--built" if not gdate else ""}" type="button" data-g="{gid}" style="--x:{x}%;--y:{y}%">'
                    f'<span class="gpin__t"><b>{short}</b><small>{gwhen}</small></span> <span class="sr-only">квартир в продаже:</span> <i>{n}</i></button>')
    page = PAGE.read_text('utf-8')
    page = re.sub(r'(<!-- units:start -->)[\s\S]*?(<!-- units:end -->)', lambda m: m.group(1) + '\n' + units + '\n' + m.group(2), page)
    page = re.sub(r'(<!-- pins:start -->)[\s\S]*?(<!-- pins:end -->)', lambda m: m.group(1) + '\n' + '\n'.join(pins) + '\n' + m.group(2), page)
    PAGE.write_text(page, 'utf-8')
    # сводка для подписей на странице
    print(f'всего {len(rows)} квартир, от {money(rows[0]["pr"])}')
    for g in GROUPS:
        lots = [u for u in rows if u['g'] == g[0]]
        print(f'{g[1]:16} {len(lots):3} квартир, от {money(min(u["pr"] for u in lots))}')
    for t in ('S', '1', '2', '3', '4', 'PH'):
        lots = [u for u in rows if u['t'].startswith(t) if t == 'PH' or not u['t'].startswith('PH')]
        lots = [u for u in rows if (u['t'].startswith('PH') if t == 'PH' else u['t'] == t)]
        if lots:
            print(f'тип {t:3} {len(lots):3}, от {money(min(u["pr"] for u in lots))}, площадь {num(min(u["tot"] for u in lots))}-{num(max(u["tot"] for u in lots))}')


if __name__ == '__main__':
    main()
