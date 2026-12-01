#!/usr/bin/env python3
"""Карта окружения VR Krtsanisi, нарисованная из данных OpenStreetMap (ODbL) в палитре Aurora Night.
Дороги, река и зелёные зоны берутся из Overpass API, рисуются с двойным сглаживанием.
Запуск из папки landing: python3 work/make_map.py [путь_к_кешу_osm.json]
Печатает координаты точек в процентах кадра: их вставляем в index.html (блок #location, style="--x;--y")."""
import json, math, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

CACHE = Path(sys.argv[1] if len(sys.argv) > 1 else '/tmp/vrk-osm.json')
OUT = Path(__file__).resolve().parents[1] / 'img'
S, N, W_, E = 41.6630, 44.7790, 41.6985, 44.8400   # рамка карты: юг, запад, север, восток
WIDTH = 2400; SS = 2                               # итоговая ширина и сглаживание
HOME = (41.6714313, 44.8045479)                    # точка посёлка на Google Картах
POI = {
    'home': HOME,
    'goodwill': (41.67265, 44.80684), 'pharmacy': (41.67217, 44.80713), 'kinder': (41.67578, 44.81221),
    'school-ng': (41.67783, 44.8121), 'school-gs': (41.67316, 44.81782), 'hospital': (41.67501, 44.82439),
    'carrefour': (41.67739, 44.82428), 'emb-fr': (41.6706, 44.81157), 'emb-uk': (41.67239, 44.81494),
    'narikala': (41.68773, 44.80911), 'baths': (41.68765, 44.81148), 'botanical': (41.68507, 44.80266),
    'rike': (41.6932, 44.80999), 'freedom': (41.69365, 44.80115),
}
Q = ('[out:json][timeout:90][bbox:41.6560,44.7780,41.7050,44.8440];('
     'way[highway~"^(motorway|trunk|primary|secondary|tertiary|unclassified|residential|living_street|motorway_link|trunk_link|primary_link|secondary_link|tertiary_link)$"];'
     'way[waterway=river];way[natural=water];relation[natural=water];way[leisure~"^(park|garden)$"];'
     'way[landuse~"^(forest|grass|recreation_ground|cemetery)$"];way[natural=wood];relation[natural=wood];relation[landuse=forest];);out geom;')
if not CACHE.exists():
    subprocess.run(['curl', '-s', '-m', '120', '-A', 'landing-map-builder/1.0', '--data-urlencode', 'data=' + Q,
                    'https://overpass-api.de/api/interpreter', '-o', str(CACHE)], check=True)
data = json.loads(CACHE.read_text())['elements']

def merc(lat, lon):
    return (lon + 180) / 360, (1 - math.log(math.tan(math.radians(lat)) + 1 / math.cos(math.radians(lat))) / math.pi) / 2
mx0, my0 = merc(W_, N); mx1, my1 = merc(S, E)
W = WIDTH * SS; H = round(W * (my1 - my0) / (mx1 - mx0))
def P(lat, lon):
    x, y = merc(lat, lon); return ((x - mx0) / (mx1 - mx0) * W, (y - my0) / (my1 - my0) * H)

NAVY = (11, 16, 51); 
C = {'green': (16, 52, 66), 'green2': (20, 62, 74), 'water': (30, 92, 150), 'river': (46, 139, 192),
     'r0': (24, 32, 86), 'r1': (34, 46, 112), 'r2': (52, 72, 150), 'r3': (78, 110, 190)}
img = Image.new('RGB', (W, H), NAVY); d = ImageDraw.Draw(img)

def join(parts):
    """Склеивает внешние линии составного полигона в замкнутые контуры."""
    parts = [list(g) for g in parts if len(g) > 1]
    out = []
    key = lambda p: (round(p['lat'], 7), round(p['lon'], 7))
    while parts:
        ring = parts.pop(0)
        changed = True
        while key(ring[0]) != key(ring[-1]) and changed:
            changed = False
            for i, g in enumerate(parts):
                if key(g[0]) == key(ring[-1]): ring += g[1:]
                elif key(g[-1]) == key(ring[-1]): ring += g[::-1][1:]
                elif key(g[-1]) == key(ring[0]): ring = g + ring[1:]
                elif key(g[0]) == key(ring[0]): ring = g[::-1] + ring[1:]
                else: continue
                parts.pop(i); changed = True; break
        if key(ring[0]) == key(ring[-1]): out.append(ring)
    return out

def rings(e):
    if e['type'] == 'way' and 'geometry' in e:
        g = e['geometry']
        if len(g) > 3 and (g[0]['lat'], g[0]['lon']) == (g[-1]['lat'], g[-1]['lon']): yield g
    elif e['type'] == 'relation':
        yield from join([m['geometry'] for m in e.get('members', []) if m.get('geometry') and m.get('role', 'outer') == 'outer'])

# зелёные зоны и вода
for e in data:
    t = e.get('tags', {})
    green = t.get('leisure') in ('park', 'garden') or t.get('landuse') in ('forest', 'grass', 'recreation_ground', 'cemetery') or t.get('natural') == 'wood'
    water = t.get('natural') == 'water'
    if not (green or water): continue
    for g in rings(e):
        pts = [P(p['lat'], p['lon']) for p in g]
        if len(pts) > 2: d.polygon(pts, fill=C['water'] if water else C['green'])
# река
for e in data:
    if e.get('tags', {}).get('waterway') == 'river' and 'geometry' in e:
        d.line([P(p['lat'], p['lon']) for p in e['geometry']], fill=C['river'], width=16 * SS, joint='curve')
# дороги: от мелких к крупным
ORDER = [({'residential', 'living_street', 'unclassified'}, 'r0', 3), ({'tertiary', 'tertiary_link'}, 'r1', 5),
         ({'secondary', 'secondary_link'}, 'r2', 7), ({'primary', 'primary_link', 'trunk', 'trunk_link', 'motorway', 'motorway_link'}, 'r3', 9)]
for kinds, col, w in ORDER:
    for e in data:
        if e.get('tags', {}).get('highway') in kinds and 'geometry' in e:
            d.line([P(p['lat'], p['lon']) for p in e['geometry']], fill=C[col], width=w * SS, joint='curve')

# мягкое мятное свечение вокруг посёлка
glow = Image.new('L', (W, H), 0); gd = ImageDraw.Draw(glow)
hx, hy = P(*HOME); r = 170 * SS
gd.ellipse((hx - r, hy - r * 0.8, hx + r, hy + r * 0.8), fill=110)
glow = glow.filter(ImageFilter.GaussianBlur(70 * SS))
img = Image.composite(Image.new('RGB', (W, H), (79, 240, 180)), img, glow.point(lambda v: v * 0.55))

img = img.resize((WIDTH, round(H / SS)), Image.LANCZOS)
for w in (1280, 1920, 2400):
    (img if w == WIDTH else img.resize((w, round(img.height * w / WIDTH)), Image.LANCZOS)).save(OUT / f'map-{w}.webp', quality=84, method=6)
print('size', img.size, 'ratio', round(img.width / img.height, 4))
for k, (la, lo) in POI.items():
    x, y = P(la, lo)
    print(f'{k:10s} style="--x:{x / W * 100:.1f}%;--y:{y / H * 100:.1f}%"')
