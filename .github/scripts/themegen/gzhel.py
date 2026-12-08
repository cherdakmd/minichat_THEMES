import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

d = start('Gzhel')
CO = '#1B3FA0'      # кобальт
DEEP = '#0E2466'


def grad(gid):
    return ('<radialGradient id="%s" cx="50%%" cy="90%%" r="85%%"><stop offset="0" stop-color="%s"/>'
            '<stop offset="0.55" stop-color="#2F57C2"/><stop offset="1" stop-color="#E4ECFF"/></radialGradient>' % (gid, DEEP))


def rose(cx, cy, s, gid, rot=0):
    """Гжельская роза: пять «мазков»-лепестков, сердцевина-спираль."""
    out = ['<g transform="translate(%g %g) scale(%g) rotate(%g)">' % (cx, cy, s, rot)]
    for a in (0, 72, 144, 216, 288):
        out.append('<ellipse cx="0" cy="-15" rx="13" ry="17" fill="url(#%s)" transform="rotate(%d)"/>' % (gid, a))
    for a in (36, 108, 180, 252, 324):
        out.append('<ellipse cx="0" cy="-9" rx="9" ry="12" fill="url(#%s)" transform="rotate(%d)"/>' % (gid, a))
    out.append('<circle r="8" fill="%s"/><path d="M-4 1 a4 4 0 1 1 6 -3 a2.4 2.4 0 1 1 -3 2" fill="none" stroke="#E4ECFF" stroke-width="1.6" stroke-linecap="round"/>' % DEEP)
    out.append('</g>')
    return ''.join(out)


def leaf(x, y, s, rot):
    return ('<g transform="translate(%g %g) scale(%g) rotate(%g)"><path d="M0 0 C8 -9 24 -9 34 0 C24 9 8 9 0 0z" fill="%s"/>'
            '<path d="M3 0 L28 0" stroke="#E4ECFF" stroke-width="1.3" stroke-linecap="round" opacity="0.85"/></g>' % (x, y, s, rot, CO))


def curl(dpath, w=2.2):
    return '<path d="%s" fill="none" stroke="%s" stroke-width="%g" stroke-linecap="round"/>' % (dpath, CO, w)


BOUQUET = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200"><defs>%s</defs>' % grad('gz') +
           curl('M20 20 C60 30 90 60 104 104') + curl('M30 12 C80 8 130 30 150 70', 1.6) + curl('M12 40 C14 90 40 130 80 150', 1.6) +
           leaf(104, 104, 1.3, 30) + leaf(150, 70, 1.0, -10) + leaf(80, 150, 1.0, 80) + leaf(60, 40, 0.8, 200) + leaf(40, 80, 0.8, 120) +
           '<circle cx="168" cy="92" r="5" fill="%s"/><circle cx="96" cy="170" r="5" fill="%s"/><circle cx="178" cy="78" r="3" fill="%s"/>' % (CO, CO, CO) +
           rose(52, 52, 1.55, 'gz', 10) + rose(122, 38, 0.8, 'gz', -20) + rose(36, 122, 0.8, 'gz', 30) + '</svg>')

CARD_ROSE = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 80 50"><defs>%s</defs>' % grad('gc') +
             leaf(40, 30, 0.9, 200) + leaf(42, 30, 0.9, -20) + rose(40, 28, 0.85, 'gc') + '</svg>')

TILE = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 60 60" fill="none" stroke="%s" stroke-width="1.4">' % CO +
        '<rect x="0.7" y="0.7" width="58.6" height="58.6"/>'
        '<path d="M30 12 C36 20 36 24 30 30 C24 24 24 20 30 12z M30 48 C36 40 36 36 30 30 C24 36 24 40 30 48z '
        'M12 30 C20 24 24 24 30 30 C24 36 20 36 12 30z M48 30 C40 24 36 24 30 30 C36 36 40 36 48 30z"/>'
        '<circle cx="30" cy="30" r="2.4" fill="%s"/>' % CO +
        '<path d="M0 8 Q8 8 8 0 M60 8 Q52 8 52 0 M0 52 Q8 52 8 60 M60 52 Q52 52 52 60"/></svg>')

FLOWER = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="#FFFFFF">'
          '<circle cx="12" cy="6" r="4"/><circle cx="18" cy="12" r="4"/><circle cx="12" cy="18" r="4"/><circle cx="6" cy="12" r="4"/>'
          '<circle cx="12" cy="12" r="3" fill="%s"/></svg>' % CO)

ICON = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><defs>%s</defs>' % grad('gi') +
        '<rect width="24" height="24" rx="5" fill="#F4F7FF"/><rect x="1.6" y="1.6" width="20.8" height="20.8" rx="3.8" fill="none" stroke="%s" stroke-width="1.1"/>' % CO +
        leaf(12, 13, 0.32, 210) + leaf(12, 13, 0.32, -30) + rose(12, 11, 0.36, 'gi') + '</svg>')
write(d, 'icon.svg', ICON)

make_fonts(d, [('Oranienbaum', 'oranienbaum', [400]), ('Alice', 'alice', [400])])

make_manifest(d, 'Гжель', 'Gzhel', {
    'Color': '#13286B', 'ColorUserName': CO, 'AccentColor': CO, 'BackgroundColor': '#F7F9FF',
    'BackgroundOpacity': 94, 'BorderRadius': 14, 'BorderWidth': 2, 'Padding': 12, 'TextSize': 18,
    'TextShadow': 'none', 'SoundScheme': 'crystal', 'ShowEffect': 'fadeInUp', 'HideEffect': 'fadeOut',
}, [
    ('CornerRoses', toggle('Букеты роз по углам', True)),
    ('CardRose', toggle('Роза на каждой карточке', True)),
    ('DotBorder', toggle('Кайма из капель по низу карточки', True)),
    ('Tiles', toggle('Фон — изразцы', False)),
    ('TileOpacity', slider('Яркость изразцов', 3, 1, 10)),
    ('DonationRose', toggle('Донат: кистью рисуется роза', True)),
], [
    ('CornerRoses', 'Rose bouquets in the corners'),
    ('CardRose', 'A rose on every card'),
    ('DotBorder', 'Dotted border along the card bottom'),
    ('Tiles', 'Tiled background'),
    ('TileOpacity', 'Tile brightness'),
    ('DonationRose', 'Donation: a rose is painted with a brush'),
])

petals = ''.join('<ellipse class="gz-p" pathLength="1" cx="0" cy="-15" rx="13" ry="17" transform="rotate(%d)" style="animation-delay:%.2fs"/>' % (a, i * 0.12)
                 for i, a in enumerate((0, 72, 144, 216, 288)))
inner = ''.join('<ellipse class="gz-p gz-in" pathLength="1" cx="0" cy="-9" rx="9" ry="12" transform="rotate(%d)" style="animation-delay:%.2fs"/>' % (a, 0.6 + i * 0.08)
                for i, a in enumerate((36, 108, 180, 252, 324)))
make_index(d, 'Гжель',
           '''            <div class="fx-deco gz-tiles" v-if="Tiles" :style="{ opacity: TileOpacity * 0.03 }" aria-hidden="true"></div>
            <div class="fx-deco gz-corner gz-tl" v-if="CornerRoses" aria-hidden="true"></div>
            <div class="fx-deco gz-corner gz-br" v-if="CornerRoses" aria-hidden="true"></div>
''', '''            <div class="fx-deco fx-oneshot gz-bloom" v-if="FlashOn && DonationRose" :key="FlashKey" aria-hidden="true">
                <svg viewBox="-40 -40 80 80"><defs>%s</defs>
                    <circle class="gz-plate" r="38"/>
                    <path class="gz-p gz-leaf" pathLength="1" d="M0 0 C8 -9 24 -9 34 0 C24 9 8 9 0 0z" transform="translate(6 10) rotate(30)"/>
                    <path class="gz-p gz-leaf" pathLength="1" d="M0 0 C8 -9 24 -9 34 0 C24 9 8 9 0 0z" transform="translate(-6 10) rotate(150)"/>
                    %s%s
                    <circle class="gz-core" r="8"/>
                    <path class="gz-spiral" pathLength="1" d="M-4 1 a4 4 0 1 1 6 -3 a2.4 2.4 0 1 1 -3 2"/>
                </svg>
            </div>
''' % (grad('gzb'), petals, inner))

make_template(d, CO,
    donation='''		if (vm.DonationRose !== false) flash(vm, 2600);''',
    classes='''					'gz-card-rose': this.CardRose !== false,
					'gz-dots': this.DotBorder !== false,''')

css = '''
:root {
  --font: 'Alice', 'Segoe UI', Georgia, serif;
  --font-weight: 400;
  --gz-co: %(co)s;
}

/* ---------- Фарфоровые карточки ---------- */
.div_message {
  color: #13286B;
  background:
    linear-gradient(160deg, rgba(255, 255, 255, 0.95) 0%%, rgba(255, 255, 255, 0) 38%%),
    var(--bg, rgba(247, 249, 255, 0.94));
  border: var(--borderw, 2px) solid var(--gz-co);
  box-shadow:
    inset 0 0 0 3px #FFFFFF,
    inset 0 0 0 4.2px rgba(27, 63, 160, 0.55),
    0 4px 14px rgba(14, 36, 102, 0.28);
  margin-top: 10px;
  line-height: 1.35;
}

.username {
  font-family: 'Oranienbaum', var(--font);
  font-size: 1.08em;
  letter-spacing: 0.01em;
}

.timestamp {
  color: #6E8FD6;
}

.avatar img {
  box-shadow: 0 0 0 2px #FFFFFF, 0 0 0 3.5px var(--gz-co);
}

/* роза в углу карточки */
.gz-card-rose .div_message {
  padding-right: calc(var(--pad, 12px) + 2.5em);
}

.gz-card-rose .div_message::after {
  content: "";
  position: absolute;
  right: 0.3em;
  bottom: 0.15em;
  width: 2.6em;
  height: 1.65em;
  background: %(card_rose)s center / contain no-repeat;
}

/* кайма из капель */
.gz-dots .div_message {
  padding-bottom: calc(var(--pad, 12px) + 0.45em);
}

.gz-dots .div_message::before {
  content: "";
  position: absolute;
  left: 0.9em;
  right: 0.9em;
  bottom: 0.35em;
  height: 0.38em;
  background: radial-gradient(circle at 50%% 50%%, var(--gz-co) 0 32%%, transparent 36%%) 0 0 / 0.75em 100%% repeat-x;
  opacity: 0.75;
}

.gz-card-rose.gz-dots .div_message::before {
  right: 2.6em;
}

.text-message.reply {
  color: #4C6BC4 !important;
  font-style: italic;
}

/* Донат: кобальтовая плашка с белым текстом */
.text-message.highlighted {
  color: #FFFFFF !important;
  background: linear-gradient(180deg, #2F57C2, var(--gz-co));
  padding: 0.05em 0.45em;
  border-radius: 0.5em;
  box-shadow: inset 0 0 0 1.5px rgba(255, 255, 255, 0.55);
  -webkit-box-decoration-break: clone;
  box-decoration-break: clone;
}

.text-message.deleted {
  color: #8FA3D8 !important;
}

.message-image {
  border: 2px solid var(--gz-co);
}

/* ---------- Live-события ---------- */
.live_event {
  color: #FFFFFF;
  background: linear-gradient(180deg, #2F57C2, %(deep)s);
  border: 2px solid #FFFFFF;
  border-radius: var(--radius, 14px);
  box-shadow: 0 0 0 2px var(--gz-co), 0 4px 14px rgba(14, 36, 102, 0.3);
  padding-left: calc(var(--pad, 12px) + 1.6em);
  margin-top: 10px;
}

.live_event::before {
  content: "";
  position: absolute;
  left: var(--pad, 12px);
  top: 50%%;
  width: 1.1em;
  height: 1.1em;
  margin-top: -0.55em;
  background: %(flower)s center / contain no-repeat;
  animation: gz-spin 8s linear infinite;
}

@keyframes gz-spin {
  to { transform: rotate(360deg); }
}

/* ---------- Декор ---------- */
.gz-tiles {
  inset: 0;
  z-index: 0;
  background: %(tile)s 0 0 / 120px 120px repeat;
}

.gz-corner {
  z-index: 0;
  width: clamp(100px, 19vmin, 260px);
  height: clamp(100px, 19vmin, 260px);
  background: %(bouquet)s center / contain no-repeat;
  filter: drop-shadow(0 0 1px #FFFFFF) drop-shadow(0 0 1px #FFFFFF) drop-shadow(0 0 4px rgba(255, 255, 255, 0.8));
}

.gz-tl {
  top: -1vmin;
  left: -1vmin;
}

.gz-br {
  right: -1vmin;
  bottom: -1vmin;
  transform: rotate(180deg);
  opacity: 0.85;
}

/* ---------- Донат: роза рисуется кистью ---------- */
.gz-bloom {
  inset: 0;
  z-index: 50;
  display: flex;
  align-items: center;
  justify-content: center;
  animation: gz-bloom-out 2.6s ease forwards;
}

.gz-bloom svg {
  width: 40vmin;
  height: 40vmin;
  overflow: visible;
  filter: drop-shadow(0 0.8vmin 2vmin rgba(14, 36, 102, 0.5));
}

.gz-p {
  fill: url(#gzb);
  fill-opacity: 0;
  stroke: %(co)s;
  stroke-width: 1.4;
  stroke-dasharray: 1;
  stroke-dashoffset: 1;
  animation: gz-draw 0.9s ease-out forwards;
}

.gz-leaf {
  fill: %(co)s;
  animation-delay: 0.9s;
}

.gz-plate {
  fill: #F7F9FF;
  stroke: %(co)s;
  stroke-width: 1.2;
  transform: scale(0);
  animation: gz-core 0.45s ease-out forwards;
}

.gz-spiral {
  fill: none;
  stroke: #E4ECFF;
  stroke-width: 1.6;
  stroke-linecap: round;
  stroke-dasharray: 1;
  stroke-dashoffset: 1;
  animation: gz-draw 0.6s 1.4s ease-out forwards;
}

.gz-core {
  fill: %(deep)s;
  transform: scale(0);
  animation: gz-core 0.5s 1.1s ease-out forwards;
}

@keyframes gz-draw {
  60%%  { stroke-dashoffset: 0; fill-opacity: 0; }
  100%% { stroke-dashoffset: 0; fill-opacity: 1; }
}

@keyframes gz-core {
  to { transform: scale(1); }
}

@keyframes gz-bloom-out {
  0%%, 80%% { opacity: 1; transform: none; }
  100%% { opacity: 0; transform: scale(1.08); }
}

/* раскладки */
html.fx-layout-ticker .gz-dots .div_message { padding-bottom: var(--pad, 12px); }
html.fx-layout-ticker .gz-dots .div_message::before { display: none; }
html.fx-layout-vertical .gz-corner { width: 16vmin; height: 16vmin; }
html.fx-layout-compact .gz-card-rose .div_message::after { width: 1.6em; height: 1em; }
html.fx-layout-compact .gz-card-rose .div_message { padding-right: calc(var(--pad, 12px) + 1.6em); }
''' % dict(co=CO, deep=DEEP, card_rose=svg_uri(CARD_ROSE), flower=svg_uri(FLOWER), tile=svg_uri(TILE), bouquet=svg_uri(BOUQUET))
make_style(d, 'Гжель', css)
print('Gzhel ok')
