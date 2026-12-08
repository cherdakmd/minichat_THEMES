import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

d = start('Electronika')
INK = '#1D2216'
LCD = '#B7C3A3'

HEN = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 40 32" fill="%s">' % INK +
       '<path d="M8 22 C2 20 2 10 8 9 C10 14 14 15 18 14 C18 8 22 4 27 5 C30 6 31 9 30 11 L34 12 L30 14 C31 22 25 27 17 27 C13 27 10 25 8 22z"/>'
       '<path d="M24 4 L25 1 L27 3 L29 1 L29 5z"/><circle cx="26.5" cy="8.5" r="1.2" fill="%s"/>' % LCD +
       '<path d="M15 27 L14 31 M20 27 L21 31" stroke="%s" stroke-width="1.6"/></svg>' % INK)
EGG = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 24"><ellipse cx="10" cy="13" rx="8" ry="10" fill="%s"/><ellipse cx="7" cy="9" rx="2" ry="3" fill="%s"/></svg>' % (INK, LCD)
BELL = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="%s">' % INK +
        '<path d="M12 3c-3 0 -5 2.3 -5 5.2v3.6L5 15v1.4h14V15l-2 -3.2V8.2C17 5.3 15 3 12 3z"/><path d="M9.8 17.6h4.4a2.2 2.2 0 0 1 -4.4 0z"/>'
        '<path d="M3 6 L5 7 M2.5 10 L4.6 10 M21 6 L19 7 M21.5 10 L19.4 10" stroke="%s" stroke-width="1.4"/></svg>' % INK)
BASKET = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 40 24" fill="none" stroke="%s" stroke-width="2.4">' % INK +
          '<path d="M3 6 L37 6 L32 22 L8 22z"/><path d="M10 6 L13 22 M20 6 L20 22 M30 6 L27 22 M5 13 L35 13"/></svg>')

ICON = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><rect width="24" height="24" rx="5" fill="#E8742A"/>'
        '<rect x="2.5" y="4" width="19" height="13" rx="1.5" fill="#2B2B2B"/><rect x="4" y="5.5" width="16" height="10" fill="%s"/>' % LCD +
        '<path d="M5 8 L11 11" stroke="%s" stroke-width="1.2"/><ellipse cx="12.5" cy="11.8" rx="1.3" ry="1.6" fill="%s"/>' % (INK, INK) +
        '<rect x="14.5" y="6.3" width="4.6" height="2.2" fill="%s" opacity="0.8"/>' % INK +
        '<circle cx="5.5" cy="20" r="1.6" fill="#B3261E"/><circle cx="18.5" cy="20" r="1.6" fill="#B3261E"/><rect x="9" y="19.2" width="6" height="1.4" rx="0.7" fill="#2B2B2B"/></svg>')
write(d, 'icon.svg', ICON)

make_fonts(d, [('Handjet', 'handjet', [500, 700])])

make_manifest(d, 'Ну, погоди!', 'Egg Catcher (LCD)', {
    'Color': INK, 'ColorUserName': INK, 'AccentColor': '#E8742A', 'BackgroundColor': LCD,
    'BackgroundOpacity': 100, 'BorderRadius': 6, 'BorderWidth': 4, 'Padding': 10, 'TextSize': 21,
    'TextShadow': 'none', 'SoundScheme': 'retro', 'ShowEffect': 'fadeIn', 'HideEffect': 'fadeOut',
    'AvatarShape': 'square', 'AnimationSpeed': 300,
}, [
    ('Casing', select('Цвет корпуса', 'orange', [('orange', 'Оранжевый'), ('blue', 'Голубой'), ('red', 'Красный'), ('black', 'Чёрный')])),
    ('ShowScore', toggle('Табло очков (сообщения +1, донат +10)', True)),
    ('ShowClock', toggle('Часы на табло', True)),
    ('ShowChutes', toggle('Курятник: куры и жёлоба по бокам', True)),
    ('RollingEggs', toggle('Яйца катятся по жёлобам', True)),
    ('GhostSegments', toggle('Тени незажжённых сегментов', True)),
    ('CatchOnDonation', toggle('Донат: яйцо в корзину и «+10»', True)),
], [
    ('Casing', en_select('Casing colour', [('orange', 'Orange'), ('blue', 'Light blue'), ('red', 'Red'), ('black', 'Black')])),
    ('ShowScore', 'Score board (message +1, donation +10)'),
    ('ShowClock', 'Clock on the board'),
    ('ShowChutes', 'Hen house: hens and chutes on the sides'),
    ('RollingEggs', 'Eggs roll down the chutes'),
    ('GhostSegments', 'Unlit segment shadows'),
    ('CatchOnDonation', 'Donation: egg into the basket and “+10”'),
])

chutes = ''.join('''                <div class="el-chute el-%s"><i class="el-hen"></i><b class="el-rail"><em class="el-egg" style="animation-duration:%ss;animation-delay:%ss"></em></b></div>
''' % (pos, dur, dl) for pos, dur, dl in (('tl', 5.2, -1.3), ('bl', 6.4, -3.9), ('tr', 5.8, -2.6), ('br', 7.0, -0.4)))
make_index(d, 'Ну, погоди!',
           '''            <div class="fx-deco el-coop" v-if="ShowChutes" :class="{ 'el-rolling': RollingEggs }" aria-hidden="true">
%s            </div>
            <div class="fx-deco el-board" v-if="ShowScore || ShowClock" aria-hidden="true">
                <span class="el-cell" v-if="ShowClock"><small>ВРЕМЯ</small><span class="el-seg"><s>88:88</s>{{ ClockText }}</span></span>
                <span class="el-cell" v-if="ShowScore"><small>ОЧКИ</small><span class="el-seg" :key="ScoreKey" :class="{ 'el-up': ScoreKey > 0 }"><s>8888</s>{{ ScoreText }}</span></span>
            </div>
''' % chutes, '''            <div class="fx-deco fx-oneshot el-catch" v-if="FlashOn && CatchOnDonation" :key="FlashKey" aria-hidden="true">
                <b class="el-big-rail"><em></em></b><i class="el-basket"></i><span class="el-plus">+10</span>
            </div>
''')

make_template(d, '#E8742A',
    donation='''		vm.Score += 10;
		vm.ScoreKey++;
		if (vm.CatchOnDonation !== false) flash(vm, 2600);''',
    data=''', Score: 0, ScoreKey: 0, Now: new Date()''',
    classes='''					'el-ghost': this.GhostSegments !== false,''',
    computed='''			ScoreText: function () {
				var s = String(Math.min(9999, this.Score));
				while (s.length < 4) s = '0' + s;
				return s;
			},
			ClockText: function () {
				var h = this.Now.getHours(), m = this.Now.getMinutes();
				return (h < 10 ? '0' : '') + h + ':' + (m < 10 ? '0' : '') + m;
			},''',
    mounted='''			var self = this;
			var apply = function () {
				var cl = document.documentElement.classList;
				['orange', 'blue', 'red', 'black'].forEach(function (c) { cl.remove('el-case-' + c); });
				cl.add('el-case-' + (self.Casing || 'orange'));
			};
			apply();
			this.$watch('Casing', apply);
			/* очки: +1 за каждое новое сообщение чата */
			this.$watch(function () {
				var m = self.Messages;
				for (var i = m.length - 1; i >= 0; i--) if (!m[i].type) return String(m[i].GUID);
				return '';
			}, function (val, old) {
				if (val && val !== old) self.Score++;
			});
			setInterval(function () { self.Now = new Date(); }, 10000);''')

css = '''
:root {
  --font: 'Handjet', 'Segoe UI', Arial, sans-serif;
  --font-weight: 500;
  --el-ink: %(ink)s;
  --el-lcd: %(lcd)s;
  --el-case: #E8742A;
  --el-case2: #B9541A;
}

html.el-case-blue  { --el-case: #4FA3D9; --el-case2: #2D73A8; }
html.el-case-red   { --el-case: #C8322A; --el-case2: #8E1E18; }
html.el-case-black { --el-case: #3A3A3A; --el-case2: #1C1C1C; }

/* ---------- Экран LCD в корпусе ---------- */
.div_message {
  color: var(--el-ink);
  background:
    linear-gradient(135deg, rgba(255, 255, 255, 0.22), rgba(255, 255, 255, 0) 45%%),
    var(--bg, %(lcd)s);
  border: var(--borderw, 4px) solid #262626;
  box-shadow:
    inset 0 2px 6px rgba(0, 0, 0, 0.35),
    0 0 0 3px var(--el-case),
    0 0 0 5px var(--el-case2),
    0 4px 10px rgba(0, 0, 0, 0.45);
  margin-top: 14px;
  line-height: 1.15;
  letter-spacing: 0.03em;
}

/* тень незажжённых сегментов: тусклый отпечаток текста */
.el-ghost .div_message {
  text-shadow: 0.09em 0.09em 0 rgba(29, 34, 22, 0.16) !important;
}

.username {
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.06em;
}

.timestamp {
  font-weight: 700;
  opacity: 0.7;
}

.avatar img {
  filter: grayscale(1) contrast(1.4) brightness(0.9) sepia(0.4) hue-rotate(40deg);
  mix-blend-mode: multiply;
  image-rendering: pixelated;
}

.text-message.reply {
  opacity: 0.75;
}

/* Донат: «инверсные» сегменты — светлое на тёмном */
.text-message.highlighted {
  color: var(--el-lcd) !important;
  background: var(--el-ink);
  padding: 0 0.35em;
  text-shadow: none;
  -webkit-box-decoration-break: clone;
  box-decoration-break: clone;
  animation: el-blink 1s steps(1) 3;
}

@keyframes el-blink {
  50%% { color: var(--el-ink) !important; background: transparent; }
}

.text-message.deleted {
  opacity: 0.4;
}

.message-image {
  filter: grayscale(1) contrast(1.3);
  mix-blend-mode: multiply;
}

/* ---------- Live-события: значок будильника ---------- */
.live_event {
  color: var(--el-ink);
  background: var(--el-lcd);
  border: 4px solid #262626;
  border-radius: var(--radius, 6px);
  box-shadow: 0 0 0 3px var(--el-case), 0 0 0 5px var(--el-case2), 0 4px 10px rgba(0, 0, 0, 0.45);
  padding-left: calc(var(--pad, 10px) + 1.5em);
  margin-top: 14px;
  font-weight: 700;
  letter-spacing: 0.04em;
  text-shadow: 0.09em 0.09em 0 rgba(29, 34, 22, 0.16);
}

.live_event::before {
  content: "";
  position: absolute;
  left: var(--pad, 10px);
  top: 50%%;
  width: 1.15em;
  height: 1.15em;
  margin-top: -0.6em;
  background: %(bell)s center / contain no-repeat;
  animation: el-ring 0.5s steps(2) infinite;
}

@keyframes el-ring {
  50%% { transform: rotate(-14deg); }
}

/* ---------- Табло ---------- */
.el-board {
  top: 2.5vh;
  right: 2.5vw;
  z-index: 3;
  display: flex;
  gap: 0.6em;
  padding: 0.35em 0.6em;
  font-family: var(--font);
  font-size: clamp(16px, 3vmin, 36px);
  color: var(--el-ink);
  background: var(--el-lcd);
  border: 3px solid #262626;
  border-radius: 6px;
  box-shadow: 0 0 0 3px var(--el-case), 0 0 0 5px var(--el-case2), inset 0 2px 5px rgba(0, 0, 0, 0.3);
}

.el-cell {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  line-height: 1;
}

.el-cell small {
  font-size: 0.42em;
  font-weight: 700;
  letter-spacing: 0.12em;
}

.el-seg {
  position: relative;
  font-weight: 700;
  font-size: 1.15em;
  letter-spacing: 0.08em;
  font-variant-numeric: tabular-nums;
}

.el-seg s {
  position: absolute;
  right: 0;
  top: 0;
  text-decoration: none;
  opacity: 0.12;
}

.el-seg.el-up {
  animation: el-blink-num 0.25s steps(1) 4;
}

@keyframes el-blink-num {
  50%% { opacity: 0.15; }
}

/* ---------- Курятник ---------- */
.el-coop {
  inset: 0;
  z-index: 0;
}

.el-chute {
  position: absolute;
  width: 20vw;
  height: 9vh;
}

.el-tl { left: 1vw;  top: 14vh; }
.el-bl { left: 1vw;  top: 36vh; }
.el-tr { right: 1vw; top: 14vh; transform: scaleX(-1); }
.el-br { right: 1vw; top: 36vh; transform: scaleX(-1); }

.el-hen {
  position: absolute;
  left: 0;
  top: -1vh;
  width: 6vw;
  height: 5vw;
  max-height: 9vh;
  background: %(hen)s left bottom / contain no-repeat;
  opacity: 0.9;
  filter: drop-shadow(0 0 2px rgba(183, 195, 163, 0.9)) drop-shadow(0 0 2px rgba(183, 195, 163, 0.9));
}

.el-rail {
  position: absolute;
  left: 4vw;
  top: 4vh;
  width: 15vw;
  height: 0.6vh;
  background: repeating-linear-gradient(90deg, var(--el-case) 0 1.6vw, transparent 1.6vw 2vw);
  border-radius: 0.3vh;
  transform: rotate(18deg);
  transform-origin: left center;
  box-shadow: 0 0 0 1px rgba(0, 0, 0, 0.35);
}

.el-egg {
  position: absolute;
  left: 0;
  bottom: 0.5vh;
  width: 1.6vw;
  height: 2vw;
  background: #F2F0E6;
  border-radius: 50%% 50%% 50%% 50%% / 60%% 60%% 40%% 40%%;
  box-shadow: inset -0.2vw -0.2vw 0 rgba(0, 0, 0, 0.18), 0 0 0 1px rgba(0, 0, 0, 0.4);
  opacity: 0;
}

.el-rolling .el-egg {
  animation-name: el-roll;
  animation-iteration-count: infinite;
  animation-timing-function: linear;
}

/* по-«жидкокристаллически»: яйцо прыгает по 5 позициям, потом пропадает */
@keyframes el-roll {
  0%%    { opacity: 1; transform: translateX(0) rotate(0); }
  11.9%% { opacity: 1; transform: translateX(0) rotate(0); }
  12%%   { transform: translateX(3vw) rotate(90deg); }
  23.9%% { transform: translateX(3vw) rotate(90deg); }
  24%%   { transform: translateX(6vw) rotate(180deg); }
  35.9%% { transform: translateX(6vw) rotate(180deg); }
  36%%   { transform: translateX(9vw) rotate(270deg); }
  47.9%% { transform: translateX(9vw) rotate(270deg); }
  48%%   { transform: translateX(12vw) rotate(360deg); opacity: 1; }
  59.9%% { transform: translateX(12vw) rotate(360deg); opacity: 1; }
  60%%, 100%% { opacity: 0; transform: translateX(12vw); }
}

/* ---------- Донат: яйцо в корзину ---------- */
.el-catch {
  top: 12vh;
  left: 50%%;
  z-index: 50;
  width: 40vmin;
  height: 26vmin;
  margin-left: -20vmin;
  padding: 2vmin;
  background: var(--el-lcd);
  border: 0.6vmin solid #262626;
  border-radius: 1vmin;
  box-shadow: 0 0 0 0.6vmin var(--el-case), 0 0 0 1vmin var(--el-case2), 0 1vmin 3vmin rgba(0, 0, 0, 0.5);
  animation: el-catch-out 2.6s steps(1) forwards;
}

.el-big-rail {
  position: absolute;
  left: 3vmin;
  top: 5vmin;
  width: 24vmin;
  height: 0.9vmin;
  background: repeating-linear-gradient(90deg, var(--el-ink) 0 2.6vmin, transparent 2.6vmin 3.2vmin);
  transform: rotate(20deg);
  transform-origin: left center;
}

.el-big-rail em {
  position: absolute;
  left: 0;
  bottom: 0.9vmin;
  width: 3vmin;
  height: 3.8vmin;
  background: %(egg)s center / contain no-repeat;
  animation: el-big-roll 1.5s forwards;
}

@keyframes el-big-roll {
  0%%   { transform: translateX(0) rotate(0); }
  20%%  { transform: translateX(5vmin) rotate(90deg); }
  40%%  { transform: translateX(10vmin) rotate(180deg); }
  60%%  { transform: translateX(15vmin) rotate(270deg); }
  80%%  { transform: translateX(20vmin) rotate(360deg); opacity: 1; }
  100%% { transform: translateX(22vmin) translateY(8vmin) rotate(360deg); opacity: 0; }
}

.el-big-rail em { animation-timing-function: steps(1, end); }

.el-basket {
  position: absolute;
  right: 4vmin;
  bottom: 3vmin;
  width: 11vmin;
  height: 6.6vmin;
  background: %(basket)s center / contain no-repeat;
}

.el-plus {
  position: absolute;
  left: 3vmin;
  bottom: 2vmin;
  font-family: var(--font);
  font-weight: 700;
  font-size: 8vmin;
  line-height: 1;
  color: var(--el-ink);
  opacity: 0;
  animation: el-plus 2.6s steps(1) forwards;
}

@keyframes el-plus {
  0%%, 58%% { opacity: 0; }
  60%%, 68%% { opacity: 1; }
  70%%, 76%% { opacity: 0; }
  78%%, 100%% { opacity: 1; }
}

@keyframes el-catch-out {
  0%%, 96%% { opacity: 1; }
  100%% { opacity: 0; }
}

/* раскладки */
html.fx-layout-ticker .el-coop { display: none; }
html.fx-layout-vertical .el-chute { width: 34vw; }
html.fx-layout-vertical .el-board { top: 8vh; }
html.fx-layout-compact .div_message, html.fx-layout-compact .live_event { margin-top: 10px; }
''' % dict(ink=INK, lcd=LCD, bell=svg_uri(BELL), hen=svg_uri(HEN), egg=svg_uri(EGG), basket=svg_uri(BASKET))
make_style(d, 'Ну, погоди!', css)
print('Electronika ok')
