#!/bin/bash
# Снимок темы с готовой палитрой: palshot.sh <Тема> <id палитры|theme> <out.jpg>
# Запускать из каталога с chatshot.js и окружением как у shot.js (см. run.sh); нужен preview/serve.py.
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
v=$(python3 -c "
import json, sys
e = json.load(open('$ROOT/$1/manifest.json', encoding='utf-8-sig'))['Properties']['ColorScheme']['Enumerate']
print(json.dumps({'ColorScheme': [x['Value'] for x in e if x['Value'].split('|')[0] == '$2'][0]}))")
./run.sh chatshot.js "$1" "$3" "$v"
