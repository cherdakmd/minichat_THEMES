"""Регистрация новых тем в README (RU/EN), build_cover.py и CHANGELOG [Unreleased].
Запуск: python3 register.py batch2   (описания — в batches.py)
Новые темы встают перед DOS (DOS всегда последняя). Галерею превью (preview/index.html)
и скриншоты (screenshots.js) обновляйте отдельно."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from batches import BATCHES

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE))) + '/'
items = BATCHES[sys.argv[1]]
PAGES = 'https://cherdakmd.github.io/minichat_THEMES/preview/index.html#t='


def rd(p):
    return open(ROOT + p, encoding='utf-8').read()


def wr(p, s):
    open(ROOT + p, 'w', encoding='utf-8', newline='\n').write(s)


def cell(t, lang):
    name, vibe = (t['ru'], t['vibe_ru']) if lang == 'ru' else (t['en'], t['vibe_en'])
    return ('<td align="center" width="33%%"><a href="%s%s"><img src="docs/screens/%s.jpg" alt="%s"></a>'
            '<br><img src="%s/icon.svg" width="16" height="16"> <b>%s</b><br><sub>%s</sub></td>'
            % (PAGES, t['dir'], t['dir'], name, t['dir'], name, vibe))


def readme(path, lang):
    s = rd(path)
    if ('#t=%s"' % items[0]['dir']) in s:
        print(path, 'уже содержит', items[0]['dir'])
        return
    m = re.search(r'(<table>\n)((?:<tr>\n(?:<td[^\n]*</td>\n)+</tr>\n)+)(</table>)', s)
    cells = re.findall(r'<td[^\n]*</td>', m.group(2))
    dos = [i for i, c in enumerate(cells) if '#t=Dos"' in c][0]
    cells[dos:dos] = [cell(t, lang) for t in items]
    rows = ''.join('<tr>\n' + ''.join(c + '\n' for c in cells[i:i + 3]) + '</tr>\n' for i in range(0, len(cells), 3))
    s = s[:m.start(2)] + rows + s[m.end(2):]
    total = len(cells)
    dosrow = re.search(r'\| <img src="Dos/icon.svg" width="40"> \|[^\n]*\n', s)
    rows = ''.join('| <img src="%s/icon.svg" width="40"> | **%s** | %s | %s |\n'
                   % (t['dir'], t['en' if lang == 'en' else 'ru'], t['vibe_' + lang], t['feat_' + lang]) for t in items)
    s = s[:dosrow.start()] + rows + s[dosrow.start():]
    if lang == 'ru':
        fm = re.search(r'\| Monocraft \|', s)
        fonts = ''.join('| %s | %s | SIL OFL (@fontsource) |\n' % (t['fonts'], t['ru']) for t in items)
        s = s[:fm.start()] + fonts + s[fm.start():]
    old = total - len(items)
    if lang == 'ru':
        pairs = [('— %d тем-оверлеев', ), ('— %d стилей для OBS', ), ('темы-%d-', )]
    else:
        pairs = [('— %d chat overlay themes', ), ('— %d styles for OBS', ), ('themes-%d-', )]
    for (f,) in pairs:
        assert (f % old) in s, (path, f % old)
        s = s.replace(f % old, f % total)
    wr(path, s)
    print(path, 'тем:', total)


readme('README.md', 'ru')
readme('README.en.md', 'en')

p = '.github/scripts/build_cover.py'
s = rd(p)
if "('%s'," % items[0]['dir'] not in s:
    add = ' '.join("('%s', '%s')," % (t['dir'], t['short']) for t in items)
    s = s.replace("('Dos', 'DOS'),", add + "\n    ('Dos', 'DOS'),", 1)
    wr(p, s)

p = 'CHANGELOG.md'
s = rd(p)
head = '## [Unreleased]\n'
i = s.index(head) + len(head)
nxt = s.index('\n## [', i)
block = s[i:nxt]
if items[0]['ru'] not in block:
    if '### Added' not in block:
        block = '\n### Added\n' + block.lstrip('\n')
    lines = ''.join('- Тема **%s** (`%s/`) — %s.\n' % (t['ru'], t['dir'], t['log']) for t in items)
    block = block.rstrip('\n') + '\n' + lines
    s = s[:i] + block + s[nxt:]
    wr(p, s)
print('ok')
