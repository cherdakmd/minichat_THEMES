"""Генератор тем Minichat (служебный, для разработки).

Каждая тема — скрипт <тема>.py, который вызывает функции отсюда:
  d = start('Folder')                      — папка темы + effects.* из Autumn
  make_manifest(d, ru, en, overrides, props, props_en)
  make_fonts(d, [(family, fontsource_pkg, [weights])])
  make_index(d, title, deco_before, deco_after)
  make_template(d, accent, helpers=, donation=, live=, data=, classes=, style=, computed=, methods=, mounted=)
  make_style(d, title, css)                — css в %-формате: литеральный % пишется как %%

Шрифты берутся из npm-пакетов @fontsource (npm pack в кэш /tmp/fsrc).
manifest.json и .lng пишутся с CRLF (так требует Minichat), JS/CSS — LF.
"""
import json
import re
import os
import shutil
import subprocess
import tarfile
from urllib.parse import quote

from unify import unify, THEME_DEFAULT_KEYS

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
FSRC = '/tmp/fsrc'
CYR = 'U+0301, U+0400-045F, U+0490-0491, U+04B0-04B1, U+2116'
LAT = ('U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, '
       'U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD')

# Свойства эталонной темы Winter, которых не должно быть в новых темах
WINTER_ONLY = ['ShowSnowfall', 'SnowfallAmount', 'WindStrength', 'WindDirection', 'ShowMoon', 'FrostCorners',
               'SnowDrift', 'SnowCaps', 'Icicles', 'FrostFlash']


# Общие свойства ThemeFX, которые стоят сразу после ShowLive
# (v1.6 — Live-значки, v1.7 — роли и фильтры, v1.8 — значки площадок)
FX_SHARED_AFTER_LIVE = ('LiveTypeStyle', 'LiveTypeColors', 'RoleBadges', 'HighlightMentions', 'MentionColor',
                        'StreamerNames', 'HideCommands', 'HideBots', 'BotNames', 'ServiceIconStyle')

# Темы со строгой палитрой: значки площадок по умолчанию — в цвет текста
SERVICE_ICONS_THEME = {'Matrix', 'Mono', 'GameBoy', 'CRT', 'Dos', 'Electronika', 'Noir', 'Blueprint', 'Newspaper'}
# ... и цвета Live-событий — в цвет темы
LIVE_COLORS_THEME = SERVICE_ICONS_THEME | {'Gzhel', 'Minimal', 'SplitFlap'}


def read(p):
    return open(p, encoding='utf-8-sig').read()


def write(d, name, content, crlf=False):
    p = os.path.join(d, name)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    if crlf:
        content = content.replace('\r\n', '\n').replace('\n', '\r\n')
    open(p, 'w', encoding='utf-8', newline='').write(content)


def start(folder):
    d = os.path.join(ROOT, folder)
    os.makedirs(os.path.join(d, 'Localization'), exist_ok=True)
    os.makedirs(os.path.join(d, 'fonts'), exist_ok=True)
    for f in ('effects.js', 'effects.css'):
        shutil.copy(os.path.join(ROOT, 'Autumn', f), os.path.join(d, f))
    return d


# ---------- свойства манифеста ----------
def toggle(label, val):
    return {'Type': 'Toggle', 'Label': label, 'Value': bool(val)}


def slider(label, val, mn, mx, step=None):
    p = {'Type': 'Slider', 'Label': label, 'Value': val, 'Min': mn, 'Max': mx}
    if step:
        p['Step'] = step
    return p


def select(label, val, options):
    return {'Type': 'Select', 'Label': label, 'Value': val,
            'Enumerate': [{'Value': v, 'Label': l} for v, l in options]}


def text(label, val):
    return {'Type': 'Text', 'Label': label, 'Value': val}


def color(label, val):
    return {'Type': 'Color', 'Label': label, 'Value': val}


def en_select(label, options):
    return {'Label': label, 'Enumerate': [{'Value': v, 'Label': l} for v, l in options]}


def en_text(label, val):
    return {'Label': label, 'Value': val}


def make_manifest(d, ru, en, overrides, props, props_en):
    m = json.loads(read(os.path.join(ROOT, 'Winter', 'manifest.json')))
    e = json.loads(read(os.path.join(ROOT, 'Winter', 'Localization', 'en.lng')))
    for k in WINTER_ONLY:
        m['Properties'].pop(k, None)
        e['Properties'].pop(k, None)
    for k, v in overrides.items():
        assert k in m['Properties'], k
        pr = m['Properties'][k]
        if pr.get('Type') == 'Select':
            assert v in [x['Value'] for x in pr['Enumerate']], (k, v)
        pr['Value'] = v
    # подсветка обращений по умолчанию — в цвет акцента темы
    if 'MentionColor' in m['Properties'] and 'MentionColor' not in overrides and 'AccentColor' in overrides:
        m['Properties']['MentionColor']['Value'] = overrides['AccentColor'][:7]
    if 'LiveTypeColors' in m['Properties'] and 'LiveTypeColors' not in overrides:
        m['Properties']['LiveTypeColors']['Value'] = (
            'theme' if os.path.basename(os.path.normpath(d)) in LIVE_COLORS_THEME else 'types')
    if 'ServiceIconStyle' in m['Properties'] and 'ServiceIconStyle' not in overrides:
        m['Properties']['ServiceIconStyle']['Value'] = (
            'theme' if os.path.basename(os.path.normpath(d)) in SERVICE_ICONS_THEME else 'badge')
    # свойства темы — сразу после ShowLive (как у остальных тем)
    keys = list(m['Properties'])
    at = keys.index('ShowLive') + 1
    while at < len(keys) and keys[at] in FX_SHARED_AFTER_LIVE:
        at += 1  # общие свойства ThemeFX v1.6+ идут сразу за ShowLive
    newp, newe = {}, {}
    for k in keys[:at]:
        newp[k] = m['Properties'][k]
    for k, v in props:
        if v['Type'] == 'Select':
            assert v['Value'] in [x['Value'] for x in v['Enumerate']], (k, v['Value'])
        newp[k] = v
    for k in keys[at:]:
        newp.setdefault(k, m['Properties'][k])  # своё значение темы важнее эталона
    ekeys = list(e['Properties'])
    eat = ekeys.index('ShowLive') + 1 if 'ShowLive' in ekeys else len(ekeys)
    while eat < len(ekeys) and ekeys[eat] in FX_SHARED_AFTER_LIVE:
        eat += 1
    for k in ekeys[:eat]:
        newe[k] = e['Properties'][k]
    pd = dict(props)
    for k, v in props_en:
        if pd[k]['Type'] == 'Select':
            assert [x['Value'] for x in v['Enumerate']] == [x['Value'] for x in pd[k]['Enumerate']], k
        newe[k] = v
    for k in ekeys[eat:]:
        newe.setdefault(k, e['Properties'][k])
    assert set(k for k, _ in props) == set(k for k, _ in props_en)
    m['Name'] = ru
    m['Icon'] = 'icon.svg'
    e['Name'] = en
    # единый набор и порядок настроек всех тем (v1.13); значения по теме — из unify.THEME_DEFAULTS
    own = set(overrides) | set(k for k, _ in props)
    for k in THEME_DEFAULT_KEYS:
        if k not in own:
            newp.pop(k, None)
    m['Properties'], e['Properties'] = unify(os.path.basename(os.path.normpath(d)), newp, newe)
    write(d, 'manifest.json', json.dumps(m, ensure_ascii=False, indent=2) + '\n', crlf=True)
    write(d, 'Localization/en.lng', json.dumps(e, ensure_ascii=False, indent=2) + '\n', crlf=True)


# ---------- шрифты ----------
def _fontsource(pkg):
    os.makedirs(FSRC, exist_ok=True)
    dest = os.path.join(FSRC, pkg)
    if not os.path.isdir(dest):
        out = subprocess.check_output(['npm', 'pack', '@fontsource/' + pkg, '--silent'], cwd=FSRC, text=True).strip().splitlines()[-1]
        with tarfile.open(os.path.join(FSRC, out)) as tf:
            tf.extractall(dest)
    return os.path.join(dest, 'package', 'files')


def make_fonts(d, fonts):
    css = []
    os.makedirs(os.path.join(d, 'fonts'), exist_ok=True)
    for family, pkg, weights in fonts:
        files = _fontsource(pkg)
        for w in weights:
            for sub, rng in (('cyrillic', CYR), ('latin', LAT)):
                fn = '%s-%s-%d-normal.woff2' % (pkg, sub, w)
                src = os.path.join(files, fn)
                assert os.path.exists(src), src
                shutil.copy(src, os.path.join(d, 'fonts', fn))
                css.append("@font-face {\n  font-family: '%s';\n  src: url(%s) format('woff2');\n  font-weight: %d;\n"
                           "  font-style: normal;\n  font-display: swap;\n  unicode-range: %s;\n}\n" % (family, fn, w, rng))
    write(d, 'fonts/fonts.css', ''.join(css))


# ---------- index.html / template.js / style.css ----------
def make_index(d, title, before='', after=''):
    s = read(os.path.join(HERE, 'index.tpl.html'))
    s = s.replace('{TITLE}', title).replace('{BEFORE}', before).replace('{AFTER}', after)
    write(d, 'index.html', s)


def make_template(d, accent, helpers='', donation='', live='', data='', classes='', style='', computed='',
                  methods='', mounted=''):
    s = read(os.path.join(HERE, 'template.tpl.js'))
    for k, v in (('HELPERS', helpers), ('DONATION', donation), ('LIVE', live), ('DATA', data),
                 ('CLASSES', classes), ('STYLE', style), ('COMPUTED', computed), ('METHODS', methods),
                 ('MOUNTED', mounted)):
        mark = '/*@%s@*/' % k
        assert mark in s, mark
        if not v.strip():
            s = re.sub(r'[ \t]*' + re.escape(mark) + r'\n', '', s)
        s = s.replace(mark, v)
    s = s.replace('/*@ACCENT@*/', "'%s'" % accent)
    assert '/*@' not in s
    write(d, 'template.js', s)


def make_style(d, title, css):
    base = read(os.path.join(HERE, 'base.css'))
    write(d, 'style.css', base + '/* ================= Стили темы «%s» ================= */' % title + css.rstrip() + '\n')


def svg_uri(svg):
    return 'url("data:image/svg+xml;utf8,%s")' % quote(svg, safe='')


def pixel_svg(art, colors, px=1):
    rows = [r for r in art.strip('\n').splitlines()]
    w = max(len(r) for r in rows)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" shape-rendering="crispEdges">' % (w * px, len(rows) * px)]
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch in colors:
                out.append('<rect x="%d" y="%d" width="%d" height="%d" fill="%s"/>' % (x * px, y * px, px, px, colors[ch]))
    out.append('</svg>')
    return ''.join(out)
