"""Тема «Конструктор» (Custom) — собери свою тему из настроек.

Шрифт из набора, стиль карточек, заливка и узор, вид ника, оформление доната,
баннер благодарности и фоновый декор ThemeFX. В онлайн-галерее её можно
настроить и скачать готовой папкой (.zip) под своим названием.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

d = start('Custom')

# (значение, подпись, семейство, пакет @fontsource, начертания, запасной стек)
FONTS = [
    ('rubik',   'Rubik — округлый гротеск',        'Rubik',          'rubik',          [400, 700], 'sans-serif'),
    ('jost',    'Jost — геометрический',           'Jost',           'jost',           [400, 700], 'sans-serif'),
    ('exo2',    'Exo 2 — технологичный',           'Exo 2',          'exo-2',          [400, 700], 'sans-serif'),
    ('oswald',  'Oswald — узкий, плакатный',       'Oswald',         'oswald',         [400, 700], 'sans-serif'),
    ('russo',   'Russo One — спортивный',          'Russo One',      'russo-one',      [400],      'sans-serif'),
    ('pixel',   'Pixelify Sans — пиксельный',      'Pixelify Sans',  'pixelify-sans',  [400, 700], 'monospace'),
    ('mono',    'JetBrains Mono — моноширинный',   'JetBrains Mono', 'jetbrains-mono', [400, 700], 'monospace'),
    ('lora',    'Lora — книжный с засечками',      'Lora',           'lora',           [400, 700], 'serif'),
    ('yeseva',  'Yeseva One — изящный, заголовки', 'Yeseva One',     'yeseva-one',     [400],      'serif'),
    ('caveat',  'Caveat — рукописный',             'Caveat',         'caveat',         [400, 700], 'cursive'),
    ('onest',   'Onest — современный, чистый',     'Onest',          'onest',          [400, 700], 'sans-serif'),
    ('comfortaa', 'Comfortaa — мягкий, уютный',    'Comfortaa',      'comfortaa',      [400, 700], 'sans-serif'),
    ('unbounded', 'Unbounded — широкий, броский',  'Unbounded',      'unbounded',      [400, 700], 'sans-serif'),
    ('tektur',  'Tektur — киберпанк',              'Tektur',         'tektur',         [400, 700], 'sans-serif'),
    ('press',   'Press Start 2P — 8-бит',          'Press Start 2P', 'press-start-2p', [400],      'monospace'),
    ('ruslan',  'Ruslan Display — старорусский',   'Ruslan Display', 'ruslan-display', [400],      'serif'),
    ('neucha',  'Neucha — от руки, простой',       'Neucha',         'neucha',         [400],      'cursive'),
    ('marck',   'Marck Script — каллиграфия',      'Marck Script',   'marck-script',   [400],      'cursive'),
]
FONTS_EN = {
    'rubik': 'Rubik — rounded sans', 'jost': 'Jost — geometric', 'exo2': 'Exo 2 — techy', 'oswald': 'Oswald — condensed poster',
    'russo': 'Russo One — sporty', 'pixel': 'Pixelify Sans — pixel', 'mono': 'JetBrains Mono — monospace',
    'lora': 'Lora — bookish serif', 'yeseva': 'Yeseva One — elegant display', 'caveat': 'Caveat — handwritten',
    'onest': 'Onest — modern, clean', 'comfortaa': 'Comfortaa — soft, cosy', 'unbounded': 'Unbounded — wide, bold',
    'tektur': 'Tektur — cyberpunk', 'press': 'Press Start 2P — 8-bit', 'ruslan': 'Ruslan Display — Old Russian',
    'neucha': 'Neucha — simple handwriting', 'marck': 'Marck Script — calligraphy',
}

CARDS = [('solid', 'Плашка'), ('glass', 'Матовое стекло'), ('outline', 'Только рамка'), ('bubble', 'Пузырь мессенджера'),
         ('sticker', 'Стикер с жёсткой тенью'), ('line', 'Полоса акцента слева'), ('none', 'Без плашки — только текст')]
CARDS_EN = [('solid', 'Box'), ('glass', 'Frosted glass'), ('outline', 'Outline only'), ('bubble', 'Messenger bubble'),
            ('sticker', 'Sticker with hard shadow'), ('line', 'Accent bar on the left'), ('none', 'No box, text only')]
FILLS = [('flat', 'Ровный цвет'), ('gradient', 'Градиент в цвет акцента'), ('duo', 'Акцент сверху вниз')]
FILLS_EN = [('flat', 'Flat colour'), ('gradient', 'Gradient to the accent'), ('duo', 'Accent top to bottom')]
PATTERNS = [('none', 'Нет'), ('dots', 'Точки'), ('grid', 'Клетка'), ('stripes', 'Полосы'), ('waves', 'Волны'),
            ('checker', 'Шахматка'), ('cross', 'Косая клетка'), ('zigzag', 'Зигзаг'), ('confetti', 'Конфетти'),
            ('ruled', 'Линейка, как в тетради')]
PATTERNS_EN = [('none', 'None'), ('dots', 'Dots'), ('grid', 'Grid'), ('stripes', 'Stripes'), ('waves', 'Waves'),
               ('checker', 'Checkerboard'), ('cross', 'Diagonal grid'), ('zigzag', 'Zigzag'), ('confetti', 'Confetti'),
               ('ruled', 'Ruled lines, like a notebook')]
BACKDROPS = [('none', 'Нет — прозрачный'), ('shade', 'Затемнение снизу (для яркой игры)'), ('vignette', 'Виньетка по краям'),
             ('glow', 'Свечение акцента снизу'), ('solid', 'Сплошной фон цвета карточек')]
BACKDROPS_EN = [('none', 'None — transparent'), ('shade', 'Dark fade from the bottom (for bright games)'),
                ('vignette', 'Vignette'), ('glow', 'Accent glow from the bottom'), ('solid', 'Solid, card colour')]
NAMES = [('plain', 'Цветной текст'), ('pill', 'Плашка цвета ника'), ('underline', 'Подчёркнутый акцентом')]
NAMES_EN = [('plain', 'Coloured text'), ('pill', 'Pill in the username colour'), ('underline', 'Accent underline')]
NAMEPOS = [('inline', 'В строку с текстом'), ('above', 'Над текстом')]
NAMEPOS_EN = [('inline', 'Inline with the text'), ('above', 'Above the text')]
DONS = [('glow', 'Свечение акцентом'), ('rainbow', 'Радужная рамка'), ('gold', 'Золотая карточка с бликом'),
        ('pulse', 'Пульсация'), ('neon', 'Неоновое мерцание'), ('plain', 'Как обычное сообщение')]
DONS_EN = [('glow', 'Accent glow'), ('rainbow', 'Rainbow border'), ('gold', 'Golden card with a shine'),
           ('pulse', 'Pulse'), ('neon', 'Neon flicker'), ('plain', 'Same as a normal message')]
BANNERPOS = [('top', 'Сверху по центру'), ('center', 'В центре экрана'), ('chat', 'Под чатом')]
BANNERPOS_EN = [('top', 'Top centre'), ('center', 'Screen centre'), ('chat', 'Below the chat')]

ICON = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">'
        '<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#7C5CFF"/><stop offset="1" stop-color="#FF5C9A"/></linearGradient></defs>'
        '<rect width="24" height="24" rx="5.5" fill="url(#g)"/>'
        '<rect x="3.5" y="4" width="11" height="4.2" rx="2.1" fill="#FFFFFF"/>'
        '<rect x="6.5" y="10" width="14" height="4.2" rx="1" fill="none" stroke="#FFFFFF" stroke-width="1.3"/>'
        '<rect x="3.5" y="16" width="9" height="4.2" rx="0.6" fill="#15131F"/>'
        '<rect x="4.6" y="16.9" width="9" height="4.2" rx="0.6" fill="#FFD84D" transform="translate(-1.1 -0.9)"/>'
        '<circle cx="18.2" cy="18.1" r="2.4" fill="#FFFFFF"/><circle cx="18.2" cy="18.1" r="1" fill="#7C5CFF"/></svg>')
write(d, 'icon.svg', ICON)

make_fonts(d, [(f[2], f[3], f[4]) for f in FONTS])

make_manifest(d, 'Конструктор', 'Constructor', {
    'Color': '#F4F2FF', 'ColorUserName': '#B7A6FF', 'UseColorUserName': True, 'AccentColor': '#7C5CFF',
    'BackgroundColor': '#15131F', 'BackgroundOpacity': 82, 'BorderRadius': 14, 'BorderWidth': 1, 'Padding': 11,
    'TextSize': 18, 'TextShadow': 'none', 'TextShadowColor': '#000000', 'SoundScheme': 'bubble',
    'ShowEffect': 'fadeInUp', 'HideEffect': 'fadeOut', 'AnimationSpeed': 500, 'MaxMessages': 8,
    'GlitchDonations': False, 'ShowConfetti': True, 'EnableSnow': False,
}, [
    ('FontFace', select('Шрифт', 'rubik', [(f[0], f[1]) for f in FONTS])),
    ('NameFont', select('Шрифт ника', 'same', [('same', 'Как у текста')] + [(f[0], f[1]) for f in FONTS])),
    ('CustomFont', text('Свой шрифт с ПК (название, например Comic Sans MS) — вместо выбранного', '')),
    ('CardStyle', select('Стиль карточки', 'solid', CARDS)),
    ('CardFill', select('Заливка карточки', 'gradient', FILLS)),
    ('CardPattern', select('Узор на карточке', 'none', PATTERNS)),
    ('ChatBackdrop', select('Фон за чатом', 'none', BACKDROPS)),
    ('NameLook', select('Вид ника', 'plain', NAMES)),
    ('NamePosition', select('Положение ника', 'inline', NAMEPOS)),
    ('DonationStyle', select('Сообщение с донатом', 'glow', DONS)),
    ('DonationBanner', toggle('Баннер благодарности при донате', True)),
    ('DonationBannerText', text('Текст баннера (имя донатера — перед ним)', 'спасибо за донат!')),
    ('DonationBannerPosition', select('Где показывать баннер', 'top', BANNERPOS)),
    ('EnablePetals', toggle('Лепестки сакуры на фоне', False)),
    ('PetalAmount', slider('Количество лепестков', 5, 1, 10)),
    ('EnableStars', toggle('Звёзды на фоне', False)),
    ('StarAmount', slider('Плотность звёзд', 4, 1, 10)),
    ('EnableBats', toggle('Летучие мыши на фоне', False)),
    ('BatAmount', slider('Количество мышей', 3, 1, 10)),
    ('EnableFireworks', toggle('Фейерверки на фоне', False)),
    ('FireworkRate', slider('Частота фейерверков', 3, 1, 10)),
    ('EnableMeteors', toggle('Падающие звёзды (метеоры)', False)),
], [
    ('FontFace', en_select('Font', [(f[0], FONTS_EN[f[0]]) for f in FONTS])),
    ('NameFont', en_select('Username font', [('same', 'Same as the text')] + [(f[0], FONTS_EN[f[0]]) for f in FONTS])),
    ('CustomFont', en_text('Your own installed font (name, e.g. Comic Sans MS) — overrides the choice above', '')),
    ('CardStyle', en_select('Card style', CARDS_EN)),
    ('CardFill', en_select('Card fill', FILLS_EN)),
    ('CardPattern', en_select('Card pattern', PATTERNS_EN)),
    ('ChatBackdrop', en_select('Backdrop behind the chat', BACKDROPS_EN)),
    ('NameLook', en_select('Username style', NAMES_EN)),
    ('NamePosition', en_select('Username position', NAMEPOS_EN)),
    ('DonationStyle', en_select('Donation message', DONS_EN)),
    ('DonationBanner', 'Thank-you banner on donation'),
    ('DonationBannerText', en_text('Banner text (the donor name goes before it)', 'thanks for the donation!')),
    ('DonationBannerPosition', en_select('Banner position', BANNERPOS_EN)),
    ('EnablePetals', 'Sakura petals'),
    ('PetalAmount', 'Petal count'),
    ('EnableStars', 'Star field background'),
    ('StarAmount', 'Star density'),
    ('EnableBats', 'Bats flying'),
    ('BatAmount', 'Bat count'),
    ('EnableFireworks', 'Fireworks'),
    ('FireworkRate', 'Firework rate'),
    ('EnableMeteors', 'Shooting stars (meteors)'),
])

make_index(d, 'Конструктор', '', '''            <div class="fx-deco fx-oneshot cu-banner" v-if="FlashOn && DonationBanner !== false" :key="FlashKey" :style="TextStyle" aria-hidden="true"><b>{{ CuDonor || 'Донатер' }}</b><span>{{ DonationBannerText || 'спасибо за донат!' }}</span></div>
''')
p = os.path.join(d, 'index.html')
s = read(p)
for a, b in (
    # ник без двоеточия (его рисует CSS только в строчном режиме) и свой стиль ника
    ('<span class="username" :style="NameStyle(message)">{{ message.UserName }}:</span>',
     '<span class="username" :style="CuNameStyle(message)">{{ message.UserName }}</span>'),
    # карточка доната получает класс (без :has — OBS CEF)
    ('<div class="div_message">',
     '<div class="div_message" :class="{ \'cu-don\': message.Meta && message.Meta.Highlighted && !message.isDeleted }">'),
    # переменные цветов нужны и Live-событиям
    ('<div class="live-events" v-if="ShowLive && LiveEvents.length">',
     '<div class="live-events" v-if="ShowLive && LiveEvents.length" :style="TextStyle">'),
):
    assert s.count(a) == 1, a
    s = s.replace(a, b)
write(d, 'index.html', s)

font_js = ',\n'.join("\t\t%s: \"'%s', %s\"" % (f[0], f[2], f[5]) for f in FONTS)

make_template(d, '#7C5CFF',
    helpers='''\tvar FONTS = {
%(fonts)s
\t};
\tvar OPTS = {
\t\tcard: ['solid', 'glass', 'outline', 'bubble', 'sticker', 'line', 'none'],
\t\tfill: ['flat', 'gradient', 'duo'],
\t\tpat: ['none', 'dots', 'grid', 'stripes', 'waves', 'checker', 'cross', 'zigzag', 'confetti', 'ruled'],
\t\tbd: ['none', 'shade', 'vignette', 'glow', 'solid'],
\t\tname: ['plain', 'pill', 'underline'],
\t\tnp: ['inline', 'above'],
\t\tdon: ['glow', 'rainbow', 'gold', 'pulse', 'neon', 'plain'],
\t\tbp: ['top', 'center', 'chat']
\t};
\tvar DEF = { card: 'solid', fill: 'gradient', pat: 'none', bd: 'none', name: 'plain', np: 'inline', don: 'glow', bp: 'top' };

\t/* Свой шрифт с ПК: только безопасные символы, запасной — выбранный из набора */
\tfunction fontStack(own, base) {
\t\town = String(own || '').replace(/[^0-9A-Za-zА-Яа-яЁё _.\-]/g, '').trim().slice(0, 60);
\t\treturn own ? \"'\" + own + \"', \" + base : base;
\t}

\t/* Тёмный или светлый текст поверх цвета (по яркости) */
\tfunction onColor(hex) {
\t\thex = String(hex || '').replace('#', '');
\t\tif (hex.length === 3) hex = hex[0] + hex[0] + hex[1] + hex[1] + hex[2] + hex[2];
\t\tif (!/^[0-9a-fA-F]{6}/.test(hex)) return '#FFFFFF';
\t\tvar r = parseInt(hex.slice(0, 2), 16), g = parseInt(hex.slice(2, 4), 16), b = parseInt(hex.slice(4, 6), 16);
\t\treturn (r * 0.299 + g * 0.587 + b * 0.114) > 150 ? '#14121C' : '#FFFFFF';
\t}
''' % dict(fonts=font_js),
    donation='''\t\tvm.$nextTick(function () { vm.CuDonor = lastDonor(vm); });
\t\tif (vm.DonationBanner !== false) flash(vm, 3800);''',
    data=''', CuDonor: \'\'''',
    style='''style['--font'] = fontStack(this.CustomFont, FONTS[this.FontFace] || FONTS.rubik);
\t\t\t\tstyle['--name-font'] = FONTS[this.NameFont] || null;
\t\t\t\tstyle['--accent-soft'] = hexToRgba(this.AccentColor || '#7C5CFF', 0.26);
\t\t\t\tstyle['--accent-line'] = hexToRgba(this.AccentColor || '#7C5CFF', 0.22);
\t\t\t\tstyle['--on-accent'] = onColor(this.AccentColor || '#7C5CFF');
\t\t\t\tstyle['--card-solid'] = this.BackgroundColor || '#15131F';
''',
    methods='''\t\t\tCuNameStyle: function (m) {
\t\t\t\tvar st = this.NameStyle(m);
\t\t\t\tif (this.NameLook === 'pill') {
\t\t\t\t\tvar c = st.color || this.ColorUserName || '#FFFFFF';
\t\t\t\t\treturn { background: c, color: /^#/.test(c) ? onColor(c) : '#FFFFFF' };
\t\t\t\t}
\t\t\t\treturn st;
\t\t\t},''',
    mounted='''\t\t\tvar self = this;
\t\t\tvar pick = function (kind, v) { return OPTS[kind].indexOf(v) >= 0 ? v : DEF[kind]; };
\t\t\tvar apply = function () {
\t\t\t\tvar cl = document.documentElement.classList;
\t\t\t\tvar cur = { card: pick('card', self.CardStyle), fill: pick('fill', self.CardFill), pat: pick('pat', self.CardPattern),
\t\t\t\t\tbd: pick('bd', self.ChatBackdrop),
\t\t\t\t\tname: pick('name', self.NameLook), np: pick('np', self.NamePosition), don: pick('don', self.DonationStyle),
\t\t\t\t\tbp: pick('bp', self.DonationBannerPosition) };
\t\t\t\tObject.keys(OPTS).forEach(function (kind) {
\t\t\t\t\tOPTS[kind].forEach(function (v) { cl.toggle('cu-' + kind + '-' + v, cur[kind] === v); });
\t\t\t\t});
\t\t\t\t// фон за чатом рисуется на body — ему нужны цвета темы
\t\t\t\tvar rs = document.documentElement.style;
\t\t\t\trs.setProperty('--cu-bd', self.BackgroundColor || '#15131F');
\t\t\t\trs.setProperty('--cu-bd-accent', hexToRgba(self.AccentColor || '#7C5CFF', 0.45));
\t\t\t};
\t\t\tapply();
\t\t\tthis.$watch(function () {
\t\t\t\treturn [self.CardStyle, self.CardFill, self.CardPattern, self.NameLook, self.NamePosition,
\t\t\t\t\tself.DonationStyle, self.DonationBannerPosition, self.ChatBackdrop, self.BackgroundColor, self.AccentColor].join('|');
\t\t\t}, apply);''')

css = '''
:root {
  --font: 'Rubik', sans-serif;
  --font-weight: 400;
}

/* ---------- Карточка: общая основа (сообщения и Live-события) ---------- */
.div_message,
.live_event {
  --cu-pat: none;
  --cu-patsize: auto;
  --cu-fill: none;
  color: inherit;
  background: var(--cu-pat), var(--cu-fill), var(--bg);
  background-size: var(--cu-patsize), auto, auto;
  border: var(--borderw, 1px) solid var(--accent-weak);
  line-height: 1.35;
}

.live_event {
  color: var(--accent);
  font-weight: 700;
  font-size: 0.92em;
  --cu-fill: linear-gradient(90deg, var(--accent-soft), transparent 75%%);
}

/* заливка */
html.cu-fill-gradient .div_message { --cu-fill: linear-gradient(135deg, var(--accent-soft), transparent 70%%); }
html.cu-fill-duo .div_message { --cu-fill: linear-gradient(180deg, var(--accent-soft), transparent 85%%); }

/* узор — тонкий, цвета акцента */
html.cu-pat-dots .div_message,
html.cu-pat-dots .live_event {
  --cu-pat: radial-gradient(var(--accent-line) 1.1px, transparent 1.6px);
  --cu-patsize: 9px 9px;
}

html.cu-pat-grid .div_message,
html.cu-pat-grid .live_event {
  --cu-pat: linear-gradient(var(--accent-line) 1px, transparent 1px), linear-gradient(90deg, var(--accent-line) 1px, transparent 1px);
  --cu-patsize: 14px 14px, 14px 14px;
}

html.cu-pat-stripes .div_message,
html.cu-pat-stripes .live_event {
  --cu-pat: repeating-linear-gradient(135deg, var(--accent-line) 0 2px, transparent 2px 9px);
}

html.cu-pat-waves .div_message,
html.cu-pat-waves .live_event {
  --cu-pat: radial-gradient(circle at 50%% 120%%, transparent 6px, var(--accent-line) 6.5px 7.5px, transparent 8px);
  --cu-patsize: 16px 9px;
}

html.cu-pat-checker .div_message,
html.cu-pat-checker .live_event {
  --cu-pat: conic-gradient(var(--accent-line) 25%%, transparent 0 50%%, var(--accent-line) 0 75%%, transparent 0);
  --cu-patsize: 14px 14px;
}

html.cu-pat-cross .div_message,
html.cu-pat-cross .live_event {
  --cu-pat: repeating-linear-gradient(45deg, var(--accent-line) 0 1px, transparent 1px 10px),
    repeating-linear-gradient(-45deg, var(--accent-line) 0 1px, transparent 1px 10px);
  --cu-patsize: auto, auto;
}

html.cu-pat-zigzag .div_message,
html.cu-pat-zigzag .live_event {
  --cu-pat: linear-gradient(135deg, transparent 40%%, var(--accent-line) 40%% 60%%, transparent 60%%),
    linear-gradient(45deg, transparent 40%%, var(--accent-line) 40%% 60%%, transparent 60%%);
  --cu-patsize: 12px 12px, 12px 12px;
}

html.cu-pat-confetti .div_message,
html.cu-pat-confetti .live_event {
  --cu-pat: radial-gradient(circle at 20%% 30%%, var(--accent-line) 1.6px, transparent 2.2px),
    radial-gradient(circle at 70%% 15%%, var(--accent-soft) 2.4px, transparent 3px),
    radial-gradient(circle at 55%% 75%%, var(--accent-line) 1.2px, transparent 1.8px),
    radial-gradient(circle at 90%% 60%%, var(--accent-soft) 1.8px, transparent 2.4px);
  --cu-patsize: 34px 30px, 34px 30px, 34px 30px, 34px 30px;
}

html.cu-pat-ruled .div_message,
html.cu-pat-ruled .live_event {
  --cu-pat: linear-gradient(transparent calc(1.35em - 1px), var(--accent-line) 0);
  --cu-patsize: 100%% 1.35em;
}

/* ---------- Фон за чатом (на body, под всеми слоями) ---------- */
body::before {
  content: "";
  position: fixed;
  inset: 0;
  z-index: -1;
  pointer-events: none;
  display: none;
}

html.cu-bd-shade body::before {
  display: block;
  background: linear-gradient(to top, rgba(0, 0, 0, 0.72), rgba(0, 0, 0, 0.35) 45%%, transparent 85%%);
}

html.cu-bd-vignette body::before {
  display: block;
  background: radial-gradient(ellipse at center, transparent 45%%, rgba(0, 0, 0, 0.7) 100%%);
}

html.cu-bd-glow body::before {
  display: block;
  background: radial-gradient(120%% 60%% at 50%% 105%%, var(--cu-bd-accent), transparent 70%%);
}

html.cu-bd-solid body::before {
  display: block;
  background: var(--cu-bd, #15131F);
}

/* ---------- Стили карточек ---------- */
html.cu-card-glass .div_message,
html.cu-card-glass .live_event {
  border-color: rgba(255, 255, 255, 0.22);
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.25), 0 6px 18px rgba(0, 0, 0, 0.22);
  -webkit-backdrop-filter: blur(10px) saturate(1.3);
  backdrop-filter: blur(10px) saturate(1.3);
}

html.fx-lite.cu-card-glass .div_message,
html.fx-lite.cu-card-glass .live_event {
  -webkit-backdrop-filter: none;
  backdrop-filter: none;
}

html.cu-card-outline .div_message,
html.cu-card-outline .live_event {
  background: var(--cu-pat), var(--cu-fill);
  background-size: var(--cu-patsize), auto;
  border: max(2px, var(--borderw, 2px)) solid var(--accent);
}

html.cu-card-bubble .div_message {
  margin-bottom: 9px;
  border-bottom-left-radius: min(var(--radius, 14px), 4px);
}

html.cu-card-bubble .div_message::after {
  content: "";
  position: absolute;
  left: -1px;
  bottom: -9px;
  width: 14px;
  height: 10px;
  background: var(--bg);
  clip-path: polygon(0 0, 100%% 0, 0 100%%);
}

html.cu-card-sticker .div_message,
html.cu-card-sticker .live_event {
  border: max(2px, var(--borderw, 2px)) solid var(--accent);
  box-shadow: 4px 4px 0 var(--accent);
  margin-right: 4px;
  margin-bottom: 4px;
}

html.cu-card-line .div_message,
html.cu-card-line .live_event {
  border: 0;
  border-left: 4px solid var(--accent);
  border-radius: 0 min(var(--radius, 14px), 8px) min(var(--radius, 14px), 8px) 0;
}

html.cu-card-none .div_message,
html.cu-card-none .live_event {
  background: none;
  border: 0;
  box-shadow: none;
  padding-top: 0.15em;
  padding-bottom: 0.15em;
}

html.cu-card-none .live_event {
  border-left: 3px solid var(--accent);
  border-radius: 0;
}

/* ---------- Ник ---------- */
.username {
  font-weight: 700;
  font-family: var(--name-font, inherit);
}

html.cu-np-inline .username::after {
  content: ":";
}

/* ник над текстом: значки и ник — первая строка, текст — блоком под ней */
html.cu-np-above .username {
  font-size: 0.86em;
}

html.cu-np-above .text-message {
  display: block;
  margin-top: 0.12em;
}

html.cu-name-pill .username {
  padding: 0.04em 0.42em;
  border-radius: min(var(--radius, 14px), 0.5em);
  text-shadow: none;
}

html.cu-name-pill .username::after {
  content: "" !important;
}

html.cu-name-underline .username {
  box-shadow: inset 0 -0.14em 0 var(--accent);
}


.timestamp {
  opacity: 0.7;
}

.text-message.reply {
  opacity: 0.8;
}

.text-message.deleted {
  opacity: 0.55;
}

/* ---------- Донат ---------- */
html.cu-don-glow .div_message.cu-don {
  border-color: var(--accent);
  animation: cu-glow 1.6s ease-in-out 4;
  box-shadow: 0 0 14px var(--accent-weak), inset 0 0 12px var(--accent-soft);
}

@keyframes cu-glow {
  50%% { box-shadow: 0 0 26px var(--accent), inset 0 0 18px var(--accent-weak); }
}

html.cu-don-rainbow .div_message.cu-don::before {
  content: "";
  position: absolute;
  inset: calc(-1 * var(--borderw, 1px) - 2px);
  padding: 3px;
  border-radius: calc(var(--radius, 14px) + 2px);
  background: linear-gradient(90deg, #FF4D6D, #FF9F1C, #FFE14D, #4DFF88, #4DD9FF, #7C5CFF, #FF4DD2, #FF4D6D) 0 0 / 200%% 100%%;
  -webkit-mask: linear-gradient(#000 0 0) content-box, linear-gradient(#000 0 0);
  -webkit-mask-composite: xor;
  mask-composite: exclude;
  animation: cu-rainbow 2.4s linear infinite;
  pointer-events: none;
}

@keyframes cu-rainbow {
  to { background-position: -200%% 0; }
}

html.cu-don-gold .div_message.cu-don {
  overflow: hidden;
  background: linear-gradient(135deg, #FFE9A3, #F5C04A 45%%, #D99A1E);
  border-color: #FFF3C4;
  box-shadow: 0 4px 16px rgba(217, 154, 30, 0.45);
}

html.cu-don-gold .div_message.cu-don .text-message,
html.cu-don-gold .div_message.cu-don .timestamp {
  color: #3A2600 !important;
  text-shadow: none;
}

html.cu-don-gold .div_message.cu-don .username {
  color: #3A2600 !important;
  text-shadow: none;
}

html.cu-don-gold .div_message.cu-don::before {
  content: "";
  position: absolute;
  top: 0;
  bottom: 0;
  left: -40%%;
  width: 30%%;
  background: linear-gradient(100deg, transparent, rgba(255, 255, 255, 0.75), transparent);
  animation: cu-shine 2.6s ease-in-out 3;
  pointer-events: none;
}

@keyframes cu-shine {
  0%% { left: -40%%; }
  60%%, 100%% { left: 120%%; }
}

html.cu-don-pulse .div_message.cu-don {
  border-color: var(--accent);
  background: var(--cu-pat), linear-gradient(135deg, var(--accent-weak), var(--accent-soft)), var(--bg);
  animation: cu-pulse 0.9s ease-in-out 5;
}

@keyframes cu-pulse {
  50%% { transform: scale(1.035); }
}

html.cu-don-neon .div_message.cu-don {
  border-color: var(--accent);
  box-shadow: 0 0 8px var(--accent), inset 0 0 8px var(--accent-soft);
  animation: cu-neon 3s steps(1) 2;
}

html.cu-don-neon .div_message.cu-don .text-message {
  text-shadow: 0 0 6px var(--accent), 0 0 14px var(--accent);
}

@keyframes cu-neon {
  0%%, 18%%, 22%%, 60%%, 64%%, 100%% { box-shadow: 0 0 10px var(--accent), inset 0 0 8px var(--accent-soft); }
  20%%, 62%% { box-shadow: none; }
}

/* ---------- Баннер благодарности ---------- */
.cu-banner {
  z-index: 55;
  left: 50%%;
  top: 6vh;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 0.1em;
  width: -webkit-max-content;
  width: max-content;
  max-width: 86vw;
  box-sizing: border-box;
  padding: 0.55em 1.4em 0.6em;
  font-family: var(--font);
  font-size: clamp(18px, 4.2vmin, 54px);
  line-height: 1.15;
  text-align: center;
  color: var(--on-accent);
  background: linear-gradient(135deg, var(--accent), var(--accent-weak)), var(--card-solid);
  border-radius: var(--radius, 14px);
  box-shadow: 0 10px 34px rgba(0, 0, 0, 0.4), 0 0 0 3px var(--accent-weak);
  animation: cu-banner 3.8s cubic-bezier(.2, .9, .3, 1.2) forwards;
  transform: translateX(-50%%);
}

.cu-banner b {
  font-size: 1.25em;
  font-weight: 700;
  overflow-wrap: anywhere;
}

.cu-banner span {
  font-size: 0.72em;
  opacity: 0.92;
}

html.cu-bp-center .cu-banner {
  top: 50%%;
  margin-top: -1.4em;
}

html.cu-bp-chat .cu-banner {
  position: relative;
  left: auto;
  top: auto;
  margin: 8px auto 0;
  max-width: 100%%;
  transform: none;
  font-size: 1em;
  animation-name: cu-banner-chat;
}

@keyframes cu-banner {
  0%%   { opacity: 0; transform: translateX(-50%%) translateY(-30px) scale(0.85); }
  10%%  { opacity: 1; transform: translateX(-50%%) translateY(0) scale(1); }
  85%%  { opacity: 1; transform: translateX(-50%%) translateY(0) scale(1); }
  100%% { opacity: 0; transform: translateX(-50%%) translateY(-14px) scale(0.96); }
}

@keyframes cu-banner-chat {
  0%%   { opacity: 0; transform: scale(0.85); }
  10%%, 85%% { opacity: 1; transform: scale(1); }
  100%% { opacity: 0; transform: scale(0.96); }
}

/* ---------- Раскладки ---------- */
html.fx-layout-ticker.cu-card-bubble .div_message::after { display: none; }
html.fx-layout-ticker.cu-card-bubble .div_message { margin-bottom: 0; }
html.fx-layout-ticker.cu-np-above .text-message { display: inline; }
html.fx-layout-ticker.cu-np-above .username::after { content: ":"; }
html.fx-layout-ticker .cu-banner { top: 4vh; }
html.fx-layout-ticker.cu-bp-chat .cu-banner { display: none; }
'''
make_style(d, 'Конструктор', css % {})
print('Custom ok')
