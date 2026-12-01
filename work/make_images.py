#!/usr/bin/env python3
"""Картинки лендинга VR Krtsanisi: режет, уменьшает и сохраняет WebP в ../img.

Источники лежат в папке проекта KRTSANISI (фото застройщика, рендеры, презентация).
Запуск: python3 work/make_images.py  (из папки landing)
Каждая запись: имя, источник, обрезка (доли от края: x0, y0, x1, y1) и ширины.
"""
import io
from pathlib import Path

import fitz  # PyMuPDF
from PIL import Image, ImageOps

Image.MAX_IMAGE_PIXELS = None
ROOT = Path(__file__).resolve().parents[2]          # .../KRTSANISI
OUT = Path(__file__).resolve().parents[1] / 'img'   # .../KRTSANISI/landing/img
EXT = ROOT / 'Real Images' / 'Exterior images'
INT = ROOT / 'Real Images' / 'Interior photos'
REN = ROOT / 'Renders_Photos'
RENO = ROOT / 'Renovation Samples' / 'Photos'
PRES = ROOT / 'Presentation' / 'VR Krtsanisi Resort Residence ცვლილ 02.10.26 - RUS.pdf'
MFB = ROOT / 'Presentation' / 'RUS მულტიფუნქციური პრეზენტაცია.pdf'
GF = ROOT / 'Green Frame' / 'зелёный каркас rus.pdf'

PHOTO = (640, 1024, 1600)
WIDE = (1024, 1600, 2400)
CARD = (640, 1024)
PLAN = (480, 900)
MFBP = ROOT / 'Presentation' / 'RUS მულტიფუნქციური პრეზენტაცია.pdf'
PH = ROOT / 'Renders_Photos' / 'Photos'
SAND = EXT / '_ARP9787 (2)-Recovered-Recovered - new copy.jpg'
NOCAP = (0.0, 0.0, 1.0, 0.9)   # страницы презентации: подпись внизу кадра обрезаем

JOBS = [
    # генплан с номерами корпусов (визуализация застройщика)
    ('masterplan', REN / 'Renders' / 'masterplan numbered.jpg', (0.0, 0.03, 1.0, 0.80), WIDE),
    # галерея «Так посёлок выглядит сегодня»: только реальные фото
    ('g-show', EXT / 'auzi gverdidan copy.jpg', None, WIDE),
    ('g-pools', EXT / '2. photo copy.jpg', None, PHOTO),
    ('g-night', EXT / '03.jpg', None, PHOTO),
    ('g-autumn', EXT / '1 (9).jpg', None, PHOTO),
    ('g-alley', EXT / '1 (26).jpg', None, PHOTO),
    ('g-pine', EXT / '1 (23).jpg', None, PHOTO),
    ('g-view', EXT / '1 (25).jpg', None, PHOTO),
    ('g-court', EXT / '1 (21).jpg', None, PHOTO),
    ('g-bench', EXT / 'lile 2 copy.jpg', None, PHOTO),
    ('g-terrace', EXT / 'მირიანნ copy.jpg', None, PHOTO),
    ('g-trees', EXT / '111 copy.jpg', None, PHOTO),
    ('g-tennis', EXT / 'DJI_0252 copy (1).jpg', None, PHOTO),
    ('g-sand', PH / '499758567_9994169917271767_4751359803054495771_n.jpg', None, PHOTO),
    ('g-lawn', PH / '499574075_9994171533938272_4474490572606267815_n.jpg', None, PHOTO),
    ('g-warm', EXT / 'OGP_5558 copy.jpg', None, PHOTO),
    ('g-blocks', EXT / '1 (35).jpg', None, PHOTO),
    # инфраструктура, которая работает: реальные фото
    ('i-beach', SAND, None, CARD),
    ('i-indoor', INT / 'Indoor swimming pool' / 'OGP_5539 copy.jpg', None, CARD),
    ('i-spa', INT / 'sauna' / 'OGP_5596 copy.jpg', None, CARD),
    ('i-gym', INT / 'Fitness Center-Technogym' / 'OGP_5620 copy.jpg', None, CARD),
    ('i-courts', PH / '499679435_9994171303938295_5063618053850532804_n.jpg', None, CARD),
    ('i-stable', ('pdf', PRES, 17), (0.0, 0.0, 1.0, 0.92), CARD),
    ('i-kids', PH / '499919382_9994169623938463_8880218570428242695_n.jpg', None, CARD),
    ('i-amphi', PH / '499820532_9994171547271604_846302107441005264_n.jpg', None, CARD),
    ('i-lobby', INT / 'Enterance' / 'OGP_5640 copy.jpg', None, CARD),
    ('i-alley', PH / '499525874_9994171733938252_6893435666250641749_n.jpg', None, CARD),
    # то, что строится: визуализации застройщика
    ('r-infinity', ('pdf', PRES, 25), NOCAP, CARD),
    ('r-tropic', ('pdf', PRES, 21), NOCAP, CARD),
    ('r-japan', ('pdf', PRES, 22), NOCAP, CARD),
    ('r-golf', ('pdf', PRES, 13), NOCAP, CARD),
    ('mfb', ('pdf', MFB, 1), (0.0, 0.25, 1.0, 1.0), PHOTO),
    # MFB: интерьеры апартаментов (визуализации)
    ('mfb-living', ('pdf', MFBP, 41), NOCAP, PHOTO),
    ('mfb-kitchen', ('pdf', MFBP, 42), NOCAP, PHOTO),
    ('mfb-bed', ('pdf', MFBP, 43), NOCAP, PHOTO),
    ('mfb-bed2', ('pdf', MFBP, 44), NOCAP, PHOTO),
    ('mfb-bath', ('pdf', MFBP, 45), NOCAP, PHOTO),
    # квартира в посёлке после ремонта (реальные фото)
    ('reno-living', RENO / 'Copy of DSC02779-HDR.jpg', None, PHOTO),
    ('reno-kitchen', RENO / 'Copy of DSC02743-HDR.jpg', None, PHOTO),
    ('reno-dining', RENO / 'Copy of DSC02818-HDR.jpg', None, PHOTO),
    ('reno-bed', RENO / 'Copy of DSC02845-HDR.jpg', None, PHOTO),
    ('reno-bath', RENO / 'Copy of DSC02893-HDR.jpg', None, PHOTO),
    ('reno-terrace', RENO / 'Copy of DSC02881-HDR.jpg', None, PHOTO),
    ('reno-garden', RENO / 'Copy of DSC02872-HDR.jpg', None, PHOTO),
    # планировки из презентаций: только чертёж, без заголовка и таблицы
    ('plan-a-ph', ('pdf', PRES, 48), (0.07, 0.16, 0.74, 0.77), PLAN),
    ('plan-b-2', ('pdf', PRES, 57), (0.30, 0.155, 0.70, 0.73), PLAN),
    ('plan-b-ph', ('pdf', PRES, 58), (0.06, 0.205, 0.715, 0.79), PLAN),
    ('plan-c-1', ('pdf', PRES, 65), (0.32, 0.19, 0.68, 0.80), PLAN),
    ('plan-c-2', ('pdf', PRES, 66), (0.28, 0.20, 0.72, 0.79), PLAN),
    ('plan-c-3', ('pdf', PRES, 67), (0.17, 0.19, 0.80, 0.77), PLAN),
    ('plan-d-1', ('pdf', PRES, 74), (0.355, 0.195, 0.655, 0.765), PLAN),
    ('plan-d-2', ('pdf', PRES, 75), (0.31, 0.17, 0.695, 0.745), PLAN),
    ('plan-d-3', ('pdf', PRES, 76), (0.285, 0.185, 0.715, 0.705), PLAN),
    ('plan-m-s', ('pdf', MFBP, 48), (0.36, 0.18, 0.63, 0.84), PLAN),
    ('plan-m-2', ('pdf', MFBP, 49), (0.27, 0.15, 0.75, 0.84), PLAN),
    # застройщик: проекты со страницы «О наших проектах» и амбассадор бренда
    ('dev-shekvetili', ('pdf', PRES, 3), (0.012, 0.167, 0.33, 0.689), CARD),
    ('dev-krtsanisi', ('pdf', PRES, 3), (0.341, 0.167, 0.659, 0.689), CARD),
    ('dev-vake', ('pdf', PRES, 3), (0.67, 0.167, 0.988, 0.689), CARD),
    ('dev-topuria', ('pdf', PRES, 4), (0.05, 0.0, 0.55, 0.84), CARD),
]


def load(src):
    if isinstance(src, tuple):
        _, pdf, page = src
        doc = fitz.open(pdf)
        xref = doc[page - 1].get_images(full=True)[0][0]
        pix = fitz.Pixmap(doc, xref)
        if pix.n - pix.alpha >= 4:
            pix = fitz.Pixmap(fitz.csRGB, pix)
        return Image.open(io.BytesIO(pix.tobytes('png'))).convert('RGB')
    im = Image.open(src)
    im = ImageOps.exif_transpose(im)
    return im.convert('RGB')


def main():
    OUT.mkdir(exist_ok=True)
    sizes = {}
    for name, src, crop, widths in JOBS:
        im = load(src)
        if crop:
            w, h = im.size
            im = im.crop((round(crop[0] * w), round(crop[1] * h), round(crop[2] * w), round(crop[3] * h)))
        for wd in widths:
            if wd > im.width:
                wd = im.width
            r = im.resize((wd, round(im.height * wd / im.width)), Image.LANCZOS) if wd < im.width else im
            q = 82 if name.startswith('plan-') else 72
            p = OUT / f'{name}-{widths.index(wd) if wd in widths else len(widths) - 1}.webp'
            p = OUT / f'{name}-{wd}.webp'
            r.save(p, 'WEBP', quality=q, method=6)
        sizes[name] = (im.width, im.height, [min(x, im.width) for x in widths])
        print(f'{name:14} {im.width}x{im.height} -> {sizes[name][2]}')
    # размеры для разметки (width/height у <img>)
    with open(OUT.parent / 'work' / 'image-sizes.txt', 'w') as f:
        for k, (w, h, ws) in sizes.items():
            f.write(f'{k} {w} {h} {" ".join(map(str, ws))}\n')


if __name__ == '__main__':
    main()
