#!/usr/bin/env python3
"""Копирует общую библиотеку ThemeFX (effects.js + effects.css) из эталонной
темы во все остальные темы репозитория.

    python3 .github/scripts/sync_effects.py            # скопировать из Autumn/
    python3 .github/scripts/sync_effects.py --check    # только проверить (для CI)
    python3 .github/scripts/sync_effects.py --from Winter

Темой считается любая папка в корне репозитория, где есть manifest.json.
"""
import argparse
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
FILES = ('effects.js', 'effects.css')


def themes():
    for name in sorted(os.listdir(ROOT)):
        if os.path.isfile(os.path.join(ROOT, name, 'manifest.json')):
            yield name


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('--from', dest='src', default='Autumn', help='эталонная тема (по умолчанию Autumn)')
    ap.add_argument('--check', action='store_true', help='не копировать, а только сообщить о расхождениях')
    a = ap.parse_args()

    master = {}
    for f in FILES:
        with open(os.path.join(ROOT, a.src, f), 'rb') as fh:
            master[f] = fh.read()

    diff, total = [], 0
    for t in themes():
        total += 1
        for f in FILES:
            p = os.path.join(ROOT, t, f)
            cur = open(p, 'rb').read() if os.path.exists(p) else None
            if cur == master[f]:
                continue
            diff.append(t + '/' + f)
            if not a.check:
                with open(p, 'wb') as fh:
                    fh.write(master[f])

    if a.check:
        if diff:
            print('ThemeFX отличается от %s/ в %d файлах:' % (a.src, len(diff)))
            for d in diff:
                print('  ' + d)
            print('Исправить: python3 .github/scripts/sync_effects.py')
            return 1
        print('ThemeFX одинаковый во всех темах (%d).' % total)
        return 0
    print('Обновлено файлов: %d (тем: %d).' % (len(diff), total))
    return 0


if __name__ == '__main__':
    sys.exit(main())
