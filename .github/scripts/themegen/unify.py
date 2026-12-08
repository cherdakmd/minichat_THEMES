#!/usr/bin/env python3
"""Единые настройки всех тем (v1.13): общий набор свойств, порядок групп и подписи.

Порядок групп в каждой теме:
  Чат → Текст и цвета → Карточки → Донаты и события → Роли и фильтры →
  Декор → Звук → Производительность → Настройки темы (свои свойства темы).

Модуль используют генераторы (common.make_manifest) и запуск из корня:
    python3 .github/scripts/themegen/unify.py           — привести все темы
    python3 .github/scripts/themegen/unify.py --check   — только проверить (для CI)

Существующие значения не меняются: недостающие свойства добавляются
со значениями по умолчанию, подписи общих свойств выравниваются.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))

GROUPS = [
    ('Чат', ['HideMessages', 'MaxMessages', 'DeleteMessageText', 'ShowEffect', 'HideEffect', 'Layout',
             'VerticalOffset', 'VerticalHeight', 'ChatAlign', 'NewestOnTop', 'ChatScale',
             'IdlePrompt', 'IdleMinutes', 'IdleSeconds', 'IdleTexts']),
    ('Текст и цвета', ['TextSize', 'Font', 'FontWeight', 'LetterSpacing', 'Color', 'ColorUserName',
                       'UseColorUserName', 'AutoNameColor', 'TextShadow', 'TextShadowColor']),
    ('Карточки', ['ShowServiceIcons', 'ServiceIconStyle', 'ShowAvatars', 'AvatarSize', 'AvatarShape', 'ShowBadges',
                  'ShowTimestamps', 'BorderRadius', 'BorderWidth', 'BackgroundColor', 'BackgroundOpacity',
                  'AccentColor', 'Padding', 'MaxWidth', 'AnimationSpeed']),
    ('Донаты и события', ['ShowLive', 'LiveTypeStyle', 'LiveTypeColors', 'DonationEffects', 'DonationMinAmount',
                          'ShowConfetti', 'ShakeOnDonation', 'GlitchDonations']),
    ('Роли и фильтры', ['RoleBadges', 'HighlightMentions', 'MentionColor', 'StreamerNames', 'HideCommands',
                        'HideBots', 'BotNames']),
    ('Декор', ['ThemeDecor', 'EnableSnow', 'SnowAmount', 'EnableStars', 'StarAmount', 'EnableMeteors',
               'EnablePetals', 'PetalAmount', 'EnableLeaves', 'LeavesAmount', 'EnableRainfall', 'RainfallAmount',
               'EnableBats', 'BatAmount', 'EnableFireworks', 'FireworkRate']),
    ('Звук', ['EnableSound', 'SoundVolume', 'SoundScheme']),
    ('Производительность', ['MaxFPS', 'LightMode']),
]
ORDER = [k for _, ks in GROUPS for k in ks]
# первые свойства групп — для заголовков в редакторе галереи
GROUP_FIRST = {ks[0]: g for g, ks in GROUPS}


def _t(ru, en, val):
    return {'Type': 'Toggle', 'Label': ru, 'Value': val}, en


def _s(ru, en, val, mn, mx, step=None):
    p = {'Type': 'Slider', 'Label': ru, 'Value': val, 'Min': mn, 'Max': mx}
    if step:
        p['Step'] = step
    return p, en


# Свойства, которые есть во всех темах (добавляются, если их нет)
SHARED = {
    'ChatAlign': ({'Type': 'Select', 'Label': 'Выравнивание чата', 'Value': 'theme', 'Enumerate': [
        {'Value': 'theme', 'Label': 'Как в теме'}, {'Value': 'left', 'Label': 'По левому краю'},
        {'Value': 'center', 'Label': 'По центру'}, {'Value': 'right', 'Label': 'По правому краю'}]},
        {'Label': 'Chat alignment', 'Enumerate': [
            {'Value': 'theme', 'Label': 'Theme default'}, {'Value': 'left', 'Label': 'Left'},
            {'Value': 'center', 'Label': 'Center'}, {'Value': 'right', 'Label': 'Right'}]}),
    'NewestOnTop': _t('Новые сообщения сверху (чат растёт вниз)', 'Newest messages on top (chat grows down)', False),
    'ChatScale': _s('Масштаб чата (%)', 'Chat scale (%)', 100, 50, 200, 5),
    'DonationEffects': _t('Донат: эффекты (конфетти, тряска, глитч, звук, эффекты темы)',
                          'Donation: effects (confetti, shake, glitch, sound, theme effects)', True),
    'DonationMinAmount': _s('Донат: эффекты от суммы (0 — от любой)', 'Donation: effects from amount (0 — any)',
                            0, 0, 5000, 10),
    'ThemeDecor': _t('Декор темы (выкл. — только сообщения)', 'Theme decor (off — messages only)', True),
    'EnableSnow': _t('Декор: снегопад', 'Decor: snowfall', False),
    'SnowAmount': _s('Декор: плотность снега', 'Decor: snow density', 5, 1, 10),
    'EnableStars': _t('Декор: звёздное небо', 'Decor: starry sky', False),
    'StarAmount': _s('Декор: плотность звёзд', 'Decor: star density', 5, 1, 10),
    'EnableMeteors': _t('Декор: метеоры', 'Decor: meteors', False),
    'EnablePetals': _t('Декор: лепестки сакуры', 'Decor: sakura petals', False),
    'PetalAmount': _s('Декор: количество лепестков', 'Decor: petal amount', 5, 1, 10),
    'EnableLeaves': _t('Декор: осенние листья', 'Decor: autumn leaves', False),
    'LeavesAmount': _s('Декор: количество листьев', 'Decor: leaf amount', 5, 1, 10),
    'EnableRainfall': _t('Декор: дождь', 'Decor: rain', False),
    'RainfallAmount': _s('Декор: сила дождя', 'Decor: rain strength', 5, 1, 10),
    'EnableBats': _t('Декор: летучие мыши', 'Decor: bats', False),
    'BatAmount': _s('Декор: количество мышей', 'Decor: bat amount', 4, 1, 10),
    'EnableFireworks': _t('Декор: фейерверки', 'Decor: fireworks', False),
    'FireworkRate': _s('Декор: частота фейерверков', 'Decor: firework rate', 3, 1, 10),
}

# Подписи общих свойств, которые выравниваются во всех темах (ru, en)
LABELS = {
    'IdlePrompt': ('Тишина: подсказка, когда в чате тихо', 'Quiet chat: show a prompt'),
    'ShowConfetti': ('Донат: конфетти', 'Donation: confetti'),
    'ShakeOnDonation': ('Донат: трясти экран', 'Donation: shake the screen'),
    'GlitchDonations': ('Донат: глитч-эффект сообщения', 'Donation: glitch effect on the message'),
}
for _k, (_p, _en) in SHARED.items():
    LABELS[_k] = (_p['Label'], _en if isinstance(_en, str) else _en['Label'])

# Свои значения по умолчанию для отдельных тем (только для новых свойств)
THEME_DEFAULTS = {
    'Windows95': {'MaxWidth': 100},
}
# Пробелы в наборе общих свойств, которые закрываются здесь
EXTRA = {
    'Windows95': {'MaxWidth': ({'Type': 'Slider', 'Label': 'Максимальная ширина сообщений (%)', 'Value': 100,
                                'Min': 40, 'Max': 100}, 'Maximum messages width')},
}


def unify(theme, props, en):
    """Возвращает (props, en) с общими свойствами в едином порядке."""
    props, en = dict(props), dict(en)
    add = dict(SHARED)
    add.update(EXTRA.get(theme, {}))
    for k, (p, e) in add.items():
        if k not in props:
            p = json.loads(json.dumps(p))
            if k in THEME_DEFAULTS.get(theme, {}):
                p['Value'] = THEME_DEFAULTS[theme][k]
            props[k] = p
        if k not in en:
            en[k] = json.loads(json.dumps(e))
    for k, (ru, eng) in LABELS.items():
        if k in props:
            props[k]['Label'] = ru
        if k in en:
            if isinstance(en[k], dict):
                en[k]['Label'] = eng
            else:
                en[k] = eng
    keys = [k for k in ORDER if k in props] + [k for k in props if k not in ORDER]
    ekeys = [k for k in ORDER if k in en] + [k for k in en if k not in ORDER]
    return {k: props[k] for k in keys}, {k: en[k] for k in ekeys}


def _load(path):
    with open(path, 'rb') as f:
        raw = f.read().decode('utf-8-sig')
    return raw, json.loads(raw)


def _dump(d, raw):
    text = json.dumps(d, ensure_ascii=False, indent=2).replace('\n', '\r\n')
    if raw.endswith('\n'):
        text += '\r\n'
    return text


def main(check=False):
    bad = []
    n = 0
    for t in sorted(os.listdir(ROOT)):
        mp = os.path.join(ROOT, t, 'manifest.json')
        lp = os.path.join(ROOT, t, 'Localization', 'en.lng')
        if not os.path.isfile(mp) or not os.path.isfile(lp):
            continue
        mraw, m = _load(mp)
        lraw, e = _load(lp)
        m['Properties'], e['Properties'] = unify(t, m['Properties'], e['Properties'])
        mt, lt = _dump(m, mraw), _dump(e, lraw)
        for path, raw, text in ((mp, mraw, mt), (lp, lraw, lt)):
            if raw != text:
                if check:
                    bad.append(os.path.relpath(path, ROOT))
                else:
                    with open(path, 'wb') as f:
                        f.write(text.encode('utf-8'))
        n += 1
    if check:
        if bad:
            print('Не приведены к единому набору настроек (запусти themegen/unify.py):')
            for b in bad:
                print('  ' + b)
            sys.exit(1)
        print('Единые настройки: OK,', n, 'тем')
    else:
        print('Тем приведено:', n)


if __name__ == '__main__':
    main('--check' in sys.argv)
