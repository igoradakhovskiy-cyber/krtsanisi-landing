#!/usr/bin/env python3
"""Language versions of the VR Krtsanisi landing (taken from the Liguria Hills builder).

index.html (Russian) is the master. Every other language is built from it:
each piece of visible text and each translatable attribute gets an id (a hash
of the Russian text), and i18n/<lang>.json maps that id to the translation.

  python3 i18n/build.py            build ge.html (Georgian) and en.html
  python3 i18n/build.py extract    write i18n/ru.json: every Russian string with its id
  python3 i18n/build.py review     write i18n/review.tsv: Russian and every translation side by side

Change the Russian page first, then run the build: it stops and lists every
string whose translation is missing, so nothing goes out half-translated.
The gallery captions live in a JSON script block: their translations are the
"gallery" entry of each language file.
"""
import hashlib
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SRC = ROOT / 'index.html'

LANGS = {
    'ka': {'file': 'ge.html', 'code': 'GE', 'path': 'ge'},
    'en': {'file': 'en.html', 'code': 'EN', 'path': 'en'},
}

# Visible text lives in elements; these attributes carry text too.
ATTRS = ('alt', 'title', 'aria-label', 'placeholder', 'data-unit', 'data-unit-sum', 'data-alt', 'data-caption')
META_NAMES = ('description',)
INLINE = {'a', 'abbr', 'b', 'bdi', 'br', 'cite', 'code', 'em', 'i', 'mark', 'q', 's', 'small',
          'span', 'strong', 'sub', 'sup', 'time', 'u', 'wbr', 'svg', 'path', 'circle', 'line',
          'polyline', 'rect', 'g'}
VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source',
        'track', 'wbr', 'path', 'circle', 'line', 'polyline', 'rect'}
SKIP = {'script', 'style'}
# Strings that stay as they are in every language: unit codes, prices, names.
KEEP = re.compile(r"""^(
    [A-Z]{2}                # language codes
  | MFB
  | VR\ Krtsanisi
  | WhatsApp | Telegram | Instagram | Facebook | Google\ Maps
  | [\w.]+@[\w.]+
)$""", re.X)


def norm(s):
    return re.sub(r'\s+', ' ', s).strip()


def sid(s):
    return hashlib.sha1(norm(s).encode('utf-8')).hexdigest()[:10]


UNITS = re.compile(r'(?<![^\W\d_])(m²|м²|m2|km|км|min|h|га|млн)(?![^\W\d_])')


def has_words(s):
    """True when the text has words, not only figures such as 78 m², 1.3 h or €149,000."""
    text = re.sub(r'<[^>]+>', ' ', s)
    text = re.sub(r'&[#\w]+;', ' ', text)
    text = UNITS.sub(' ', text)
    return any(ch.isalpha() for ch in text)


class Node:
    __slots__ = ('tag', 'start', 'open_end', 'close_start', 'close_end', 'text', 'children', 'parent', 'notrans')

    def __init__(self, tag, start, open_end, parent, notrans):
        self.tag, self.start, self.open_end, self.parent = tag, start, open_end, parent
        self.close_start = self.close_end = None
        self.text = False
        self.children = []
        self.notrans = notrans


class Tree(HTMLParser):
    """Records where every element starts and ends in the source."""

    def __init__(self, src):
        super().__init__(convert_charrefs=False)
        self.src = src
        self.line_starts = [0]
        for m in re.finditer('\n', src):
            self.line_starts.append(m.end())
        self.root = Node('#root', 0, 0, None, False)
        self.stack = [self.root]
        self.tags = []  # (start, end, tagname) of every start tag, for attributes
        self.feed(src)
        self.close()

    def off(self):
        line, col = self.getpos()
        return self.line_starts[line - 1] + col

    def handle_starttag(self, tag, attrs):
        start = self.off()
        raw = self.get_starttag_text()
        end = start + len(raw)
        self.tags.append((start, end, tag))
        if tag in VOID:
            return
        parent = self.stack[-1]
        notrans = parent.notrans or dict(attrs).get('translate') == 'no'
        node = Node(tag, start, end, parent, notrans)
        parent.children.append(node)
        self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        start = self.off()
        raw = self.get_starttag_text()
        self.tags.append((start, start + len(raw), tag))

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        start = self.off()
        end = self.src.index('>', start) + 1
        while len(self.stack) > 1:
            node = self.stack.pop()
            node.close_start, node.close_end = start, end
            if node.tag == tag:
                return
            print(f'  warning: <{node.tag}> closed by </{tag}> at {start}', file=sys.stderr)

    def _text(self):
        top = self.stack[-1]
        if top.tag not in SKIP:
            top.text = True

    def handle_data(self, data):
        if has_words(data):
            self._text()


def blocks_inside(node):
    for ch in node.children:
        if ch.tag not in INLINE:
            yield ch
        else:
            yield from blocks_inside(ch)


def collect(src):
    """Every translatable piece: (start, end, english) in source order."""
    tree = Tree(src)
    units = []

    def walk(node):
        for ch in node.children:
            if ch.tag in SKIP or ch.notrans:
                continue
            if ch.text:
                inner = src[ch.open_end:ch.close_start]
                bad = [b.tag for b in blocks_inside(ch)]
                if bad:
                    raise SystemExit(f'<{ch.tag}> at {ch.start} mixes text with block elements {bad}: wrap the text')
                units.append((ch.open_end, ch.close_start, inner, ch.tag))
            else:
                walk(ch)

    walk(tree.root)

    notrans_spans = []

    def mark(node):
        for ch in node.children:
            if ch.notrans and not node.notrans:
                notrans_spans.append((ch.start, ch.close_end or ch.open_end))
            mark(ch)

    mark(tree.root)

    attrs = []
    for start, end, tag in tree.tags:
        if any(a <= start < b for a, b in notrans_spans):
            continue
        raw = src[start:end]
        if tag == 'meta':
            m = re.search(r'\s(?:name|property)="([^"]*)"', raw)
            if not (m and m.group(1) in META_NAMES + ('og:title', 'og:description')):
                continue
            names = ('content',)
        else:
            names = ATTRS
        for m in re.finditer(r'\s(%s)="([^"]*)"' % '|'.join(map(re.escape, names)), raw):
            attrs.append((start + m.start(2), start + m.end(2), m.group(2), tag + '@' + m.group(1)))
    pieces = sorted(units + attrs)
    out = []
    for start, end, text, where in pieces:
        n = norm(text)
        if not n or not has_words(n) or KEEP.match(n):
            continue
        out.append((start, end, text, where))
    return out


def load(lang):
    p = HERE / f'{lang}.json'
    return json.loads(p.read_text('utf-8')) if p.exists() else {}


def extract(src):
    seen = {}
    for _s, _e, text, where in collect(src):
        seen.setdefault(sid(text), {'where': where, 'en': norm(text)})
    (HERE / 'ru.json').write_text(json.dumps({k: v['en'] for k, v in seen.items()}, ensure_ascii=False, indent=1) + '\n', 'utf-8')
    print(f'{len(seen)} strings -> i18n/ru.json')
    for lang in LANGS:
        d = load(lang)
        missing = [k for k in seen if k not in d]
        unused = [k for k in d if k not in seen]
        print(f'  {lang}: {len(seen) - len(missing)} translated, {len(missing)} missing, {len(unused)} unused')


def build(src, lang, conf, strict=True):
    d = load(lang)
    pieces = collect(src)
    missing = {}
    out, pos = [], 0
    for start, end, text, where in pieces:
        k = sid(text)
        t = d.get(k)
        if t is None:
            missing[k] = norm(text)
            continue
        if t == '=':  # same in this language
            t = norm(text)
        lead = text[:len(text) - len(text.lstrip())]
        trail = text[len(text.rstrip()):]
        if '@' in where:  # attribute value: keep it a valid attribute
            t = t.replace('"', '&quot;')
        out.append(src[pos:start])
        out.append(lead + t + trail)
        pos = end
    out.append(src[pos:])
    page = ''.join(out)
    if missing:
        print(f'{lang}: {len(missing)} strings have no translation:', file=sys.stderr)
        for k, v in missing.items():
            print(f'  "{k}": {json.dumps(v, ensure_ascii=False)[:140]}', file=sys.stderr)
        if strict:
            return False

    page = localise_figures(page, lang)

    # page-level switches
    page = page.replace('<html lang="ru">', f'<html lang="{lang}">', 1)
    page = page.replace(' aria-current="true"', '')
    page = re.sub(r'(<a href="[^"]*" hreflang="%s")' % lang, r'\1 aria-current="true"', page)
    page = page.replace('<a href="./" hreflang="ru">', '<a href="./" hreflang="ru" lang="ru" data-keep-utm>')
    page = re.sub(r'(<a href="[^"]*" hreflang="%s"[^>]*?) lang="%s" data-keep-utm' % (lang, lang), r'\1', page)
    fonts = {
        'ka': 'family=Noto+Sans+Georgian:wght@300;400;700&family=Manrope:wght@400;700',
        'en': 'family=Albert+Sans:wght@300&family=Manrope:wght@400;700',
    }[lang]
    page = page.replace('family=Onest:wght@300&family=Manrope:wght@400;700', fonts)
    gal = d.get('gallery')
    if 'id="gallery-data"' not in page:
        pass  # the gallery is plain markup now: its captions are ordinary strings
    elif gal:
        page = re.sub(r'(<script type="application/json" id="gallery-data">)[\s\S]*?(</script>)',
                      lambda m: m.group(1) + json.dumps(gal, ensure_ascii=False, indent=1) + m.group(2), page)
    elif strict:
        print(f'{lang}: the "gallery" captions are missing', file=sys.stderr)
        return False
    (ROOT / conf['file']).write_text(page, 'utf-8')
    print(f'{lang}: {conf["file"]} written ({len(pieces) - len(missing)} strings)')
    return not missing


def localise_figures(page, lang):
    """Figures that stand alone ($174&nbsp;000, 5,2, 18,4) follow the language:
    English takes a comma for thousands and a decimal point. Georgian keeps the
    Russian style. Figures inside sentences are written in the translations."""
    units = {
        'en': [('км', 'km'), ('га', 'ha'), ('м²', 'm²'), ('млн', 'm'), ('№', 'No.')],
        'ka': [('км', 'კმ'), ('га', 'ჰა'), ('м²', 'მ²'), ('млн', 'მლნ')],
    }[lang]

    def fix(m):
        t = m.group(1)
        if has_words(t):
            return m.group(0)
        for a, b in units:
            t = re.sub(r'(?<![^\W\d_])%s(?![^\W\d_])' % a, b, t)
        if lang == 'en' and re.search(r'\d', t):
            t = re.sub(r'(\d)(?:&nbsp;| |\u202f)(\d{3})(?!\d)', r'\1,\2', t)
            t = re.sub(r'(\d),(\d)(?!\d{2})', r'\1.\2', t)
        return '>' + t + '<'

    parts = re.split(r'(<(?:script|style)\b[\s\S]*?</(?:script|style)>)', page)
    for i in range(0, len(parts), 2):
        parts[i] = re.sub(r'>([^<>]+)<', fix, parts[i])
    return ''.join(parts)


def review(src):
    rows = ['id\twhere\tru\t' + '\t'.join(LANGS)]
    dicts = {l: load(l) for l in LANGS}
    seen = set()
    for _s, _e, text, where in collect(src):
        k = sid(text)
        if k in seen:
            continue
        seen.add(k)
        cells = [k, where, norm(text)] + [dicts[l].get(k, '') for l in LANGS]
        rows.append('\t'.join(c.replace('\t', ' ') for c in cells))
    (HERE / 'review.tsv').write_text('\n'.join(rows) + '\n', 'utf-8')
    print(f'{len(rows) - 1} rows -> i18n/review.tsv')


def main():
    src = SRC.read_text('utf-8')
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'build'
    if cmd == 'extract':
        extract(src)
    elif cmd == 'review':
        review(src)
    elif cmd == 'build':
        only = sys.argv[2:] or list(LANGS)
        ok = all([build(src, l, LANGS[l]) for l in only])
        sys.exit(0 if ok else 1)
    else:
        raise SystemExit(__doc__)


if __name__ == '__main__':
    main()
