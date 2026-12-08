#!/usr/bin/env python3
"""Добавляет общее свойство ThemeFX во все темы (manifest.json + Localization/en.lng).

Использование (из корня репозитория):
    python3 .github/scripts/add_shared_prop.py <после-какого-свойства> <имя> '<json манифеста>' '<json en.lng>' [Тема=значение ...]

Свойство вставляется сразу после указанного; формат файлов (отступ 2, CRLF) сохраняется.
Тема Custom пропускается — её генерирует themegen/custom.py.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def insert_after(d, after, name, value):
    if name in d:
        return d  # уже добавлено (повторный запуск безопасен)
    if after not in d:
        raise SystemExit('нет свойства ' + after)
    out = {}
    for k, v in d.items():
        out[k] = v
        if k == after:
            out[name] = value
    return out


def rewrite(path, fn):
    with open(path, 'rb') as f:
        raw = f.read().decode('utf-8')
    d = fn(json.loads(raw))
    text = json.dumps(d, ensure_ascii=False, indent=2).replace('\n', '\r\n')
    if raw.endswith('\r\n'):
        text += '\r\n'
    with open(path, 'wb') as f:
        f.write(text.encode('utf-8'))


def main():
    after, name, man, lng = sys.argv[1:5]
    per_theme = dict(a.split('=', 1) for a in sys.argv[5:])
    man, lng = json.loads(man), json.loads(lng)
    n = 0
    for t in sorted(os.listdir(ROOT)):
        mpath = os.path.join(ROOT, t, 'manifest.json')
        if t == 'Custom' or not os.path.isfile(mpath):
            continue
        val = dict(man)
        if t in per_theme:
            val['Value'] = per_theme[t]

        def fm(d):
            d['Properties'] = insert_after(d['Properties'], after, name, val)
            return d
        rewrite(mpath, fm)
        lpath = os.path.join(ROOT, t, 'Localization', 'en.lng')
        if os.path.isfile(lpath):
            def fl(d):
                key = 'Properties' if 'Properties' in d else None
                if key:
                    d[key] = insert_after(d[key], after, name, lng)
                    return d
                return insert_after(d, after, name, lng)
            rewrite(lpath, fl)
        n += 1
    print('Тем обновлено:', n)


if __name__ == '__main__':
    main()
