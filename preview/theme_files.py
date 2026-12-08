"""Список файлов каждой темы — для кнопки «Скачать тему (.zip)» в галерее.
Используют preview/serve.py (отдаёт /preview/files.json на лету) и build_pages.py (пишет файл)."""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP_DIRS = {'__pycache__', 'node_modules', '.git'}
SKIP_FILES = {'.DS_Store', 'Thumbs.db'}


def theme_files(root=ROOT):
    out = {}
    for name in sorted(os.listdir(root)):
        path = os.path.join(root, name)
        if name.startswith('.') or not os.path.isfile(os.path.join(path, 'manifest.json')):
            continue
        files = []
        for d, dirs, fs in os.walk(path):
            dirs[:] = sorted(x for x in dirs if x not in SKIP_DIRS)
            for f in sorted(fs):
                if f in SKIP_FILES or f.endswith('.pyc'):
                    continue
                files.append(os.path.relpath(os.path.join(d, f), path).replace(os.sep, '/'))
        out[name] = files
    return out


def files_json(root=ROOT):
    return json.dumps(theme_files(root), ensure_ascii=False, separators=(',', ':'))
