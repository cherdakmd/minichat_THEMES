#!/usr/bin/env python3
"""Собирает статический сайт-галерею для GitHub Pages.

Структура повторяет маршруты preview/serve.py (и каталоги Minichat):
  _site/index.html        -> редирект на preview/index.html
  _site/preview/          -> галерея и конструктор тем (+ files.json — список файлов тем для .zip)
  _site/Additions/, Images/ -> заглушки preview/stubs (имитация чата)
  _site/themes/<Имя>/     -> папки тем (все корневые папки с manifest.json)

Запуск:  python3 .github/scripts/build_pages.py [--out _site]
Проверка локально:  cd _site && python3 -m http.server 8000
"""
import argparse
import os
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SKIP = {'.git', '.github', 'preview', 'docs', 'node_modules', '_site'}

REDIRECT = """<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<title>Minichat THEMES — галерея тем</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="refresh" content="0; url=preview/index.html">
<link rel="canonical" href="preview/index.html">
<link rel="icon" href="themes/Neon/icon.svg">
<script>location.replace('preview/index.html' + location.hash);</script>
</head>
<body style="background:#0e0f14;color:#ddd;font-family:sans-serif">
<p><a href="preview/index.html" style="color:#8ab4ff">Открыть галерею тем Minichat THEMES →</a></p>
</body>
</html>
"""


def themes():
    for name in sorted(os.listdir(ROOT)):
        path = os.path.join(ROOT, name)
        if name in SKIP or name.startswith('.') or not os.path.isdir(path):
            continue
        if os.path.isfile(os.path.join(path, 'manifest.json')):
            yield name


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default=os.path.join(ROOT, '_site'))
    out = os.path.abspath(ap.parse_args().out)

    if os.path.exists(out):
        shutil.rmtree(out)
    os.makedirs(out)

    ignore = shutil.ignore_patterns('*.py', '__pycache__', '.DS_Store')
    shutil.copytree(os.path.join(ROOT, 'preview'), os.path.join(out, 'preview'),
                    ignore=shutil.ignore_patterns('*.py', '__pycache__', 'stubs'))
    for sub in ('Additions', 'Images'):
        shutil.copytree(os.path.join(ROOT, 'preview', 'stubs', sub), os.path.join(out, sub), ignore=ignore)

    names = list(themes())
    for name in names:
        shutil.copytree(os.path.join(ROOT, name), os.path.join(out, 'themes', name), ignore=ignore)

    sys.path.insert(0, os.path.join(ROOT, 'preview'))
    from theme_files import files_json
    with open(os.path.join(out, 'preview', 'files.json'), 'w', encoding='utf-8') as f:
        f.write(files_json(ROOT))

    with open(os.path.join(out, 'index.html'), 'w', encoding='utf-8') as f:
        f.write(REDIRECT)
    open(os.path.join(out, '.nojekyll'), 'w').close()

    size = sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(out) for f in fs)
    print('OK: %d тем, %.1f МБ -> %s' % (len(names), size / 1048576, out))
    if not names:
        sys.exit('нет тем')


if __name__ == '__main__':
    main()
