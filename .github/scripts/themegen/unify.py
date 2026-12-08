#!/usr/bin/env python3
"""Единые настройки всех тем (v1.13): общий набор свойств, порядок групп и подписи.

Порядок групп в каждой теме:
  Чат → Текст и цвета → Карточки → Донаты и события → Роли и фильтры →
  Особые сообщения → Смайлы → Декор → Звук → Производительность → Настройки темы (свои свойства темы).

Модуль используют генераторы (common.make_manifest) и запуск из корня:
    python3 .github/scripts/themegen/unify.py           — привести все темы
    python3 .github/scripts/themegen/unify.py --check   — только проверить (для CI)

Существующие значения не меняются: недостающие свойства добавляются
со значениями по умолчанию, подписи общих свойств выравниваются.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palettes import KEYS as PAL_KEYS, PALETTES, scheme_prop  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))

GROUPS = [
    ('Чат', ['HideMessages', 'MaxMessages', 'DeleteMessageText', 'ShowEffect', 'HideEffect', 'Layout',
             'VerticalOffset', 'VerticalHeight', 'ChatAlign', 'NewestOnTop', 'ChatScale',
             'IdlePrompt', 'IdleMinutes', 'IdleSeconds', 'IdleTexts']),
    ('Текст и цвета', ['ColorScheme', 'Palette', 'TextSize', 'Font', 'FontWeight', 'LetterSpacing', 'Color', 'ColorUserName',
                       'UseColorUserName', 'AutoNameColor', 'TextShadow', 'TextShadowColor']),
    ('Карточки', ['ShowServiceIcons', 'ServiceIconStyle', 'ShowAvatars', 'AvatarSize', 'AvatarShape', 'ShowBadges',
                  'ShowTimestamps', 'BorderRadius', 'BorderWidth', 'BackgroundColor', 'BackgroundOpacity',
                  'AccentColor', 'Padding', 'MaxWidth', 'AnimationSpeed']),
    ('Донаты и события', ['ShowLive', 'LiveTypeStyle', 'LiveTypeColors', 'DonationEffects', 'DonationMinAmount',
                          'ShowConfetti', 'ShakeOnDonation', 'GlitchDonations']),
    ('Роли и фильтры', ['RoleBadges', 'HighlightMentions', 'MentionColor', 'StreamerNames', 'HideCommands',
                        'HideBots', 'BotNames']),
    ('Особые сообщения', ['SpecialAnnouncements', 'AnnouncementColor', 'SpecialMe', 'SpecialFirst',
                          'SpecialHighlights']),
    ('Смайлы', ['BigEmotes', 'BigEmoteSize', 'MaxEmotes', 'HideStickers']),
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
    'SpecialAnnouncements': _t('Особые: объявления (Twitch) — значок и рамка',
                               'Special: announcements (Twitch) — label and frame', True),
    'AnnouncementColor': ({'Type': 'Color', 'Label': 'Особые: цвет объявлений', 'Value': '#9147FF'},
                          'Special: announcement colour'),
    'SpecialMe': ({'Type': 'Select', 'Label': 'Особые: сообщения /me', 'Value': 'name', 'Enumerate': [
        {'Value': 'name', 'Label': 'Курсивом, цветом ника'}, {'Value': 'italic', 'Label': 'Только курсивом'},
        {'Value': 'off', 'Label': 'Как обычные'}]},
        {'Label': 'Special: /me messages', 'Enumerate': [
            {'Value': 'name', 'Label': 'Italic, in the name colour'}, {'Value': 'italic', 'Label': 'Italic only'},
            {'Value': 'off', 'Label': 'Like regular messages'}]}),
    'SpecialFirst': _t('Особые: первое сообщение зрителя — рамка', "Special: viewer's first message — frame", False),
    'SpecialHighlights': _t('Особые: выделения из настроек Minichat — рамка',
                            'Special: Minichat highlights (names, phrases) — frame', True),
    'BigEmotes': _t('Смайлы: крупно, если в сообщении только смайлы', 'Emotes: big when the message is emotes only',
                    True),
    'BigEmoteSize': _s('Смайлы: высота крупных (% от текста)', 'Emotes: big emote height (% of text)',
                       300, 150, 500, 10),
    'MaxEmotes': _s('Смайлы: не больше N в сообщении (0 — без лимита)', 'Emotes: at most N per message (0 — no limit)',
                    0, 0, 30),
    'HideStickers': _t('Смайлы: скрывать стикеры', 'Emotes: hide stickers', False),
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
THEME_DEFAULTS = {}
# Строгие палитры: /me без цвета ника (иначе розовый текст в Game Boy)
STRICT_PALETTE = {'Matrix', 'Mono', 'GameBoy', 'CRT', 'Dos', 'Electronika', 'Noir', 'Blueprint', 'Newspaper'}
for _t_name in STRICT_PALETTE:
    THEME_DEFAULTS.setdefault(_t_name, {})['SpecialMe'] = 'italic'
# свойства, у которых бывают свои значения по умолчанию для темы
THEME_DEFAULT_KEYS = sorted({k for v in THEME_DEFAULTS.values() for k in v})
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
    # готовые палитры (v1.15): пункты всегда из palettes.py, выбранная палитра сохраняется по id
    if theme in PALETTES:
        for _pid, _ru, _en, kv in PALETTES[theme]:
            for k in kv:
                assert PAL_KEYS.get(k, k) in props, (theme, _pid, k)
        sp, se = scheme_prop(theme, props)
        old = props.get('ColorScheme', {}).get('Value', 'theme')
        ids = {v['Value'].split('|')[0]: v['Value'] for v in sp['Enumerate']}
        sp['Value'] = ids.get(str(old).split('|')[0], 'theme')
        props['ColorScheme'] = sp
        en['ColorScheme'] = se
    else:  # генераторы копируют манифест Winter — чужая палитра не нужна
        props.pop('ColorScheme', None)
        en.pop('ColorScheme', None)
    if 'Palette' in props:
        props['Palette']['Label'] = 'Палитра темы'
        if isinstance(en.get('Palette'), dict):
            en['Palette']['Label'] = 'Theme palette'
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
