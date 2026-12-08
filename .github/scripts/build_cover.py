# -*- coding: utf-8 -*-
"""Генерация баннера docs/cover.svg из иконок тем.

Запуск: python3 .github/scripts/build_cover.py
Иконки берутся из <Тема>/icon.svg (любой viewBox), id внутри иконок
префиксуются именем темы, чтобы не конфликтовать в одном SVG.
Порядок и подписи — в THEMES ниже (новую тему достаточно дописать туда).
"""
import math
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, 'docs', 'cover.svg')

# (папка, короткая подпись под иконкой)
THEMES = [
    ('Matrix', 'Матрица'), ('Arcade', 'Аркада'), ('Windows95', 'Win95'), ('Neon', 'Неон'),
    ('Vaporwave', 'Вейпор'), ('Comic', 'Комикс'), ('Minecraft', 'Mine'), ('CRT', 'CRT'),
    ('SplitFlap', 'Табло'), ('Space', 'Космос'), ('Cyberpunk', 'Сибер'), ('Halloween', 'Хэллоуин'),
    ('NewYear', 'НГ'), ('Neubrutalism', 'Брутал'), ('Sakura', 'Сакура'), ('Steampunk', 'Стимпанк'),
    ('Ocean', 'Океан'), ('Fantasy', 'Фэнтези'), ('Aurora', 'Сияние'), ('Notebook', 'Тетрадь'),
    ('GameBoy', 'Game Boy'), ('WildWest', 'Запад'), ('Blueprint', 'Чертёж'), ('Messenger', 'Чат'),
    ('Lofi', 'Lo-fi'), ('Valentine', 'Валентин'),
    ('Autumn', 'Осень'), ('Summer', 'Лето'), ('Egypt', 'Египет'), ('Manga', 'Манга'),
    ('Stadium', 'Стадион'), ('Casino', 'Казино'), ('Racing', 'Гонки'), ('Tactical', 'HUD'),
    ('Newspaper', 'Газета'), ('Noir', 'Нуар'), ('Metro', 'Метро'), ('Winter', 'Зима'), ('Khokhloma', 'Хохлома'), ('Agitprop', 'Плакат'), ('Farm', 'Ферма'), ('PixelRPG', 'RPG'), ('Glass', 'Стекло'), ('Minimal', 'Минимал'),
    ('Gzhel', 'Гжель'), ('Electronika', 'Погоди!'), ('Panelka', 'Панелька'), ('KillFeed', 'Киллфид'), ('Sandbox', 'Песочн.'), ('Abyss', 'Бездна'), ('Corporate', 'Корпорат'), ('Mono', 'Mono'),
    ('Custom', 'Конструктор'),
    ('Dos', 'DOS'),
]

TILE = 66
PER_ROW = 13
ROW_Y0, ROW_STEP = 212, 118          # верх первого ряда и шаг между рядами
ROWS = int(math.ceil(len(THEMES) / float(PER_ROW)))
W, H = 1200, ROW_Y0 + ROWS * ROW_STEP + 22   # 2 ряда → 470, 3 ряда → 588
FONT = "Arial, 'Segoe UI', sans-serif"


def icon_inner(theme):
    svg = open(os.path.join(ROOT, theme, 'icon.svg'), encoding='utf-8').read()
    m = re.search(r'viewBox="([-\d.\s]+)"', svg)
    vb = [float(x) for x in m.group(1).split()] if m else [0, 0, 24, 24]
    inner = re.sub(r'^.*?<svg[^>]*>', '', svg, flags=re.S)
    inner = re.sub(r'</svg>\s*$', '', inner.strip())
    ids = re.findall(r'id="([^"]+)"', inner)
    for i in ids:
        new = theme + '-' + i if not i.startswith(theme + '-') else i
        inner = inner.replace('id="%s"' % i, 'id="%s"' % new)
        inner = inner.replace('url(#%s)' % i, 'url(#%s)' % new)
        inner = inner.replace('href="#%s"' % i, 'href="#%s"' % new)
    return vb, inner


def tile(idx, theme, label):
    row, col = divmod(idx, PER_ROW)
    n_in_row = min(PER_ROW, len(THEMES) - row * PER_ROW)
    step = (W - 40) / PER_ROW
    x0 = (W - step * n_in_row) / 2 + (step - TILE) / 2
    x = x0 + col * step
    y = ROW_Y0 + row * ROW_STEP
    vb, inner = icon_inner(theme)
    scale = TILE / max(vb[2], vb[3])
    tx, ty = x - vb[0] * scale, y - vb[1] * scale
    return (
        '  <g>\n'
        '    <clipPath id="clip-%d"><rect x="%.1f" y="%d" width="%d" height="%d" rx="14"/></clipPath>\n'
        '    <g clip-path="url(#clip-%d)"><g transform="translate(%.2f,%.2f) scale(%.4f)">%s</g></g>\n'
        '    <rect x="%.1f" y="%.2f" width="%.1f" height="%.1f" rx="14" fill="none" stroke="#ffffff" stroke-opacity="0.14" stroke-width="1.5"/>\n'
        '    <text x="%.1f" y="%d" text-anchor="middle" font-family="%s" font-size="12" font-weight="600" fill="#c9d1d9">%s</text>\n'
        '  </g>\n'
    ) % (idx, x, y, TILE, TILE, idx, tx, ty, scale, inner,
         x + 0.75, y + 0.75, TILE - 1.5, TILE - 1.5, x + TILE / 2, y + TILE + 18, FONT, label)


def main():
    grid = ' '.join('M%d 0 V%d' % (x, H) for x in range(60, W, 60)) + ' ' + \
           ' '.join('M0 %d H%d' % (y, W) for y in range(50, H, 50))
    head = '''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
  <defs>
    <linearGradient id="tg" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#00F0FF"/>
      <stop offset="0.55" stop-color="#4F8CFF"/>
      <stop offset="1" stop-color="#FF3EF0"/>
    </linearGradient>
    <linearGradient id="lg" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#00F0FF" stop-opacity="0"/>
      <stop offset="0.5" stop-color="#FF3EF0"/>
      <stop offset="1" stop-color="#00F0FF" stop-opacity="0"/>
    </linearGradient>
    <filter id="glowT" x="-40%" y="-40%" width="180%" height="180%">
      <feDropShadow dx="0" dy="0" stdDeviation="14" flood-color="#4F8CFF" flood-opacity="0.55"/>
    </filter>
    <filter id="blurBig" x="-60%" y="-60%" width="220%" height="220%">
      <feGaussianBlur stdDeviation="46"/>
    </filter>
  </defs>
  <rect width="{W}" height="{H}" fill="#0B0E14"/>
  <ellipse cx="170" cy="70" rx="230" ry="120" fill="#7B2FF7" opacity="0.28" filter="url(#blurBig)"/>
  <ellipse cx="1040" cy="{H1}" rx="250" ry="130" fill="#00C2CC" opacity="0.20" filter="url(#blurBig)"/>
  <ellipse cx="620" cy="{H2}" rx="260" ry="110" fill="#FF3EF0" opacity="0.10" filter="url(#blurBig)"/>
  <path d="{grid}" stroke="#ffffff" stroke-opacity="0.035" stroke-width="1" fill="none"/>
  <text x="600" y="100" text-anchor="middle" font-family="{F}" font-size="58" font-weight="800" letter-spacing="7" fill="#FFFFFF" filter="url(#glowT)"><tspan>MINICHAT </tspan><tspan fill="url(#tg)">THEMES</tspan></text>
  <text x="600" y="145" text-anchor="middle" font-family="{F}" font-size="20" fill="#8b949e">{N} тем-оверлеев для чата стрима</text>
  <rect x="390" y="168" width="420" height="2.5" rx="1.25" fill="url(#lg)"/>
'''.format(W=W, H=H, H1=H - 50, H2=H + 10, grid=grid, F=FONT, N=len(THEMES))
    body = ''.join(tile(i, t, l) for i, (t, l) in enumerate(THEMES))
    with open(OUT, 'w', encoding='utf-8', newline='\n') as f:
        f.write(head + body + '</svg>\n')
    print('docs/cover.svg: %d тем' % len(THEMES))


if __name__ == '__main__':
    missing = [t for t, _ in THEMES if not os.path.exists(os.path.join(ROOT, t, 'icon.svg'))]
    if missing:
        raise SystemExit('нет иконок: %s' % missing)
    main()
