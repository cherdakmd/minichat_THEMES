import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

d = start('Sandbox')
PAL = {'G': '#5DBB3B', 'g': '#3E8E2A', 'd': '#8A5A35', 'D': '#6B4426', 's': '#8C8C8C', 'S': '#6A6A6A', 'o': '#E3A23A',
       'c': '#46C4E0', 'k': '#2A1B10'}

GRASS = pixel_svg('''
GGGGGGGGGGGGGGGG
GgGGGGgGGGGgGGGg
gdGgdGdgGdgdGgdG
ddddDdddddDdddDd
dDddddDddddddddd
ddddddddDddDdddd
dddDdddddddddDdd
dddddddDdddddddd
''', PAL)
DIRT = pixel_svg('''
ddddDddddddddDdd
ddssddddDddddddd
dsSsdddddddDdddd
ddsddDdddddddddd
dddddddddoodDddd
ddDdddddoooddddd
ddddddddddddddsd
dddDddddddDddssS
ddddddddddddddsd
dDddcddddddddddd
dddcccdddDdddddd
ddddcdddddddDddd
ddddddDddddddddd
dddddddddddddDdd
dDdddddsdddddddd
dddddddssddddddd
''', PAL)
CHEST = pixel_svg('''
.kkkkkkkkkkkk.
kDDDDDDDDDDDDk
kDddddddddddDk
kDddddddddddDk
kkkkkkoookkkkk
kDdddkoyokdddDk
kDddddkkkddddDk
kDddddddddddDk
kDddddddddddDk
kkkkkkkkkkkkkk
'''.replace('y', 'o'), PAL)
HEART = pixel_svg('''
.rr..rr.
rRRrrRRr
rRRRRRRr
rRRRRRRr
.rRRRRr.
..rRRr..
...rr...
''', {'r': '#7A0E1A', 'R': '#FF3D5A'})


def coin(c1, c2):
    return pixel_svg('''
.aaa.
abbba
abaaa
abbba
.aaa.
''', {'a': c1, 'b': c2})


GOLD, SILVER, COPPER = coin('#F7C948', '#B8860B'), coin('#E6E6E6', '#9A9A9A'), coin('#E08A4A', '#9A4E1F')

ITEMS = [
    pixel_svg('''
......ss
.....sws
....sws.
.k.sws..
..kws...
..kk....
.k..k...
k.......
''', {'s': '#9FD6FF', 'w': '#FFFFFF', 'k': '#6B4426'}),     # меч
    pixel_svg('''
.sssss..
s.....s.
...kk..s
...k....
..k.....
.k......
k.......
........
''', {'s': '#A9A9A9', 'k': '#8A5A35'}),                       # кирка
    pixel_svg('''
...kk...
...ww...
..wRRw..
.wRRRRw.
.wRRRRw.
.wRRRRw.
..wwww..
........
''', {'k': '#8A5A35', 'w': '#D9F2FF', 'R': '#FF3D5A'}),     # зелье
    pixel_svg('''
...y....
..yoy...
...o....
...k....
...k....
...k....
...k....
........
''', {'y': '#FFE36B', 'o': '#FF8A1F', 'k': '#8A5A35'}),     # факел
    pixel_svg('''
...c....
..ccc...
.cCcCc..
ccCcCcc.
.cCcCc..
..ccc...
...c....
........
''', {'c': '#46C4E0', 'C': '#BDF3FF'}),                       # кристалл
]

ICON = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" shape-rendering="crispEdges"><rect width="24" height="24" rx="5" fill="#6FB7F2"/>'
        '<rect x="0" y="15" width="24" height="9" fill="#8A5A35"/><rect x="0" y="14" width="24" height="2.5" fill="#5DBB3B"/>'
        '<rect x="4" y="19" width="2" height="2" fill="#8C8C8C"/><rect x="15" y="18" width="2" height="2" fill="#E3A23A"/>'
        '<circle cx="18" cy="6" r="3" fill="#FFE36B"/>'
        '<rect x="5" y="7" width="8" height="6" fill="#1E3A8A" stroke="#7FA8F5" stroke-width="1"/></svg>')
write(d, 'icon.svg', ICON)

make_fonts(d, [('Pixelify Sans', 'pixelify-sans', [500, 700])])

make_manifest(d, 'Песочница', 'Sandbox', {
    'Color': '#FFFFFF', 'ColorUserName': '#FFE36B', 'AccentColor': '#FFE36B', 'BackgroundColor': '#1E2F6E',
    'BackgroundOpacity': 78, 'BorderRadius': 6, 'BorderWidth': 2, 'Padding': 10, 'TextSize': 18,
    'TextShadow': 'outline', 'TextShadowColor': '#0A0F24', 'SoundScheme': 'retro', 'ShowEffect': 'bounceInLeft',
    'HideEffect': 'fadeOutLeft', 'AvatarShape': 'square',
}, [
    ('ShowTerrain', toggle('Земля внизу: трава, грунт, руда', True)),
    ('DayCycle', toggle('Солнце и луна по реальному времени', True)),
    ('ShowHotbar', toggle('Панель предметов (выбор сдвигается от сообщений)', True)),
    ('DamageNumbers', toggle('Всплывающие числа от сообщений', True)),
    ('ChestOnDonation', toggle('Донат: сундук и фонтан монет', True)),
    ('ChestText', text('Надпись над сундуком', 'Найден сундук!')),
], [
    ('ShowTerrain', 'Ground at the bottom: grass, dirt, ore'),
    ('DayCycle', 'Sun and moon by real time'),
    ('ShowHotbar', 'Hotbar (selection moves with messages)'),
    ('DamageNumbers', 'Pop-up numbers from messages'),
    ('ChestOnDonation', 'Donation: chest and coin fountain'),
    ('ChestText', en_text('Chest caption', 'Chest found!')),
])

coins_html = ''.join('<i class="sb-coin sb-%s" style="--x:%d;--h:%d;animation-delay:%.2fs"></i>' % (
    ('g', 's', 'c')[i % 3], (i * 37) % 120 - 60, 40 + (i * 53) % 50, 0.5 + (i % 9) * 0.05) for i in range(22))
make_index(d, 'Песочница',
           '''            <div class="fx-deco sb-sky" v-if="DayCycle" aria-hidden="true"><i :class="SkyBody.cls" :style="{ left: SkyBody.x + '%', top: SkyBody.y + '%' }"></i></div>
            <div class="fx-deco sb-ground" v-if="ShowTerrain" aria-hidden="true"></div>
            <div class="fx-deco sb-hotbar" v-if="ShowHotbar" aria-hidden="true">
                <span v-for="n in 10" :key="n" :class="['sb-it' + ((n - 1) % 5), { sel: (n - 1) === Slot }]"><small>{{ n % 10 }}</small></span>
            </div>
            <div class="fx-deco sb-pops" v-if="DamageNumbers" aria-hidden="true">
                <b v-for="p in Pops" :key="p.k" :style="{ left: p.x + '%', top: p.y + '%' }" :class="{ crit: p.crit }">{{ p.v }}</b>
            </div>
''', '''            <div class="fx-deco fx-oneshot sb-chest" v-if="FlashOn && ChestOnDonation" :key="FlashKey" aria-hidden="true">
                <span class="sb-chest-text">{{ ChestText || 'Найден сундук!' }}</span>
                <i class="sb-box"></i>%s
            </div>
''' % coins_html)

make_template(d, '#FFE36B',
    helpers='''	var popKey = 0;
''',
    donation='''		if (vm.ChestOnDonation !== false) flash(vm, 2800);''',
    data=''', Slot: 0, Pops: [], Now: new Date()''',
    computed='''			/* солнце днём (6–20 ч), луна ночью; дуга по небу */
			SkyBody: function () {
				var h = this.Now.getHours() + this.Now.getMinutes() / 60;
				var day = h >= 6 && h < 20;
				var t = day ? (h - 6) / 14 : ((h + 4) %% 24) / 10;
				return { cls: day ? 'sb-sun' : 'sb-moon', x: 6 + t * 88, y: 4 + Math.pow(t - 0.5, 2) * 4 * 14 };
			},'''.replace('%%', '%'),
    mounted='''			var self = this;
			this.$watch(function () {
				var m = self.Messages;
				for (var i = m.length - 1; i >= 0; i--) if (!m[i].type) return m[i];
				return null;
			}, function (msg, old) {
				if (!msg || msg === old) return;
				self.Slot = (self.Slot + 1) %% 10;
				if (self.DamageNumbers === false) return;
				/* «урон» = длина сообщения; донат — критический */
				var len = 0;
				(msg.MessageKit || []).forEach(function (k) { len += String(k.Data || '').length; });
				if (!len && msg.Text) len = String(msg.Text).length;
				var crit = !!(msg.Meta && msg.Meta.Highlighted);
				var pop = { k: ++popKey, v: Math.max(1, len) * (crit ? 10 : 1), crit: crit, x: 62 + Math.random() * 30, y: 30 + Math.random() * 30 };
				self.Pops = self.Pops.concat([pop]).slice(-6);
				setTimeout(function () { self.Pops = self.Pops.filter(function (p) { return p.k !== pop.k; }); }, 1400);
			});
			setInterval(function () { self.Now = new Date(); }, 30000);'''.replace('%%', '%'))

items_css = ''.join('.sb-it%d::before { background-image: %s; }\n' % (i, svg_uri(s)) for i, s in enumerate(ITEMS))

css = '''
:root {
  --font: 'Pixelify Sans', 'Segoe UI', Arial, sans-serif;
  --font-weight: 500;
}

/* ---------- Панель интерфейса ---------- */
.div_message {
  color: #FFFFFF;
  background: linear-gradient(180deg, rgba(255, 255, 255, 0.08), rgba(0, 0, 0, 0.12)), var(--bg, rgba(30, 47, 110, 0.78));
  border: var(--borderw, 2px) solid #7FA8F5;
  box-shadow: inset 0 0 0 2px rgba(10, 15, 36, 0.55), 0 3px 0 rgba(10, 15, 36, 0.55);
  margin-top: 8px;
  line-height: 1.3;
}

.username {
  font-weight: 700;
}

.timestamp {
  color: #B9CBFF;
}

.avatar img {
  image-rendering: pixelated;
  box-shadow: 0 0 0 2px #7FA8F5;
}

.text-message.reply {
  color: #C9D6FF !important;
}

/* Донат: «редкий предмет» — переливающийся текст */
.text-message.highlighted {
  font-weight: 700;
  animation: sb-rare 1.6s linear infinite;
}

@keyframes sb-rare {
  0%%, 100%% { color: #FFE36B; }
  33%%  { color: #FF8AD8; }
  66%%  { color: #7CF2FF; }
}

.text-message.deleted {
  color: #8C97C4 !important;
}

.message-image {
  image-rendering: pixelated;
  border: 2px solid #7FA8F5;
}

/* ---------- Live-события: кристалл жизни ---------- */
.live_event {
  color: #FFFFFF;
  background: linear-gradient(180deg, rgba(122, 14, 26, 0.85), rgba(70, 8, 16, 0.85));
  border: 2px solid #FF8A9A;
  border-radius: var(--radius, 6px);
  box-shadow: inset 0 0 0 2px rgba(10, 15, 36, 0.5);
  padding-left: calc(var(--pad, 10px) + 1.5em);
  margin-top: 8px;
}

.live_event::before {
  content: "";
  position: absolute;
  left: var(--pad, 10px);
  top: 50%%;
  width: 1.1em;
  height: 1em;
  margin-top: -0.5em;
  background: %(heart)s center / contain no-repeat;
  image-rendering: pixelated;
  animation: sb-beat 0.9s steps(2) infinite;
}

@keyframes sb-beat {
  50%% { transform: scale(1.15); }
}

/* ---------- Небо и земля ---------- */
.sb-sky {
  inset: 0 0 auto 0;
  height: 40vh;
  z-index: 0;
}

.sb-sky i {
  position: absolute;
  width: clamp(36px, 7vmin, 90px);
  height: clamp(36px, 7vmin, 90px);
  margin-left: calc(clamp(36px, 7vmin, 90px) / -2);
  image-rendering: pixelated;
}

.sb-sun {
  background: #FFE36B;
  box-shadow: 0 0 0 0.6vmin #FFC531, 0 0 4vmin rgba(255, 227, 107, 0.7);
}

.sb-moon {
  background: #E8ECF5;
  box-shadow: inset -1.6vmin -0.6vmin 0 #B9C1D6, 0 0 3vmin rgba(232, 236, 245, 0.5);
}

.sb-ground {
  left: 0;
  right: 0;
  bottom: 0;
  z-index: 0;
  height: 11vh;
  background:
    %(grass)s 0 0 / 6vh 3vh repeat-x,
    %(dirt)s 0 3vh / 6vh 6vh repeat;
  image-rendering: pixelated;
}

/* ---------- Панель предметов ---------- */
.sb-hotbar {
  top: 2.5vh;
  left: 2.5vw;
  z-index: 0;
  display: flex;
  gap: 0.25em;
  font-family: var(--font);
  font-size: clamp(12px, 2.2vmin, 26px);
}

.sb-hotbar span {
  position: relative;
  width: 2.1em;
  height: 2.1em;
  background: rgba(30, 47, 110, 0.75);
  border: 2px solid #7FA8F5;
  border-radius: 0.3em;
  transition: transform 0.15s ease;
}

.sb-hotbar span::before {
  content: "";
  position: absolute;
  inset: 0.35em;
  background: center / contain no-repeat;
  image-rendering: pixelated;
}

%(items)s
.sb-hotbar span.sel {
  border-color: #FFE36B;
  background: rgba(70, 84, 160, 0.85);
  transform: scale(1.15);
  box-shadow: 0 0 8px rgba(255, 227, 107, 0.6);
}

.sb-hotbar small {
  position: absolute;
  left: 0.2em;
  top: 0;
  font-size: 0.6em;
  color: #FFFFFF;
  text-shadow: 1px 1px 0 #0A0F24;
}

/* ---------- Всплывающие числа ---------- */
.sb-pops {
  inset: 0;
  z-index: 3;
}

.sb-pops b {
  position: absolute;
  font-family: var(--font);
  font-weight: 700;
  font-size: clamp(16px, 3.4vmin, 40px);
  color: #FF8A1F;
  text-shadow: 2px 2px 0 #0A0F24, -1px -1px 0 #0A0F24;
  animation: sb-pop 1.4s ease-out forwards;
}

.sb-pops b.crit {
  color: #FF3D5A;
  font-size: clamp(22px, 5vmin, 60px);
}

@keyframes sb-pop {
  0%%   { opacity: 0; transform: translateY(0.6em) scale(0.6); }
  15%%  { opacity: 1; transform: translateY(0) scale(1.1); }
  100%% { opacity: 0; transform: translateY(-2.2em) scale(1); }
}

/* ---------- Донат: сундук ---------- */
.sb-chest {
  left: 50%%;
  bottom: 30vh;
  z-index: 50;
  width: 0;
  height: 0;
  animation: sb-chest-out 2.8s steps(1) forwards;
}

.sb-box {
  position: absolute;
  left: -11vmin;
  top: -16vmin;
  width: 22vmin;
  height: 15.7vmin;
  background: %(chest)s center / contain no-repeat;
  image-rendering: pixelated;
  animation: sb-shake 0.5s steps(2) 1;
}

.sb-chest-text {
  position: absolute;
  left: 0;
  top: -27vmin;
  transform: translateX(-50%%);
  white-space: nowrap;
  font-family: var(--font);
  font-weight: 700;
  font-size: clamp(22px, 7vmin, 80px);
  color: #FFE36B;
  text-shadow: 3px 3px 0 #0A0F24, -2px -2px 0 #0A0F24, 2px -2px 0 #0A0F24, -2px 2px 0 #0A0F24;
  animation: sb-text 2.8s ease forwards;
}

.sb-coin {
  position: absolute;
  left: -2vmin;
  top: -15vmin;
  width: 4vmin;
  height: 4vmin;
  image-rendering: pixelated;
  opacity: 0;
  animation: sb-fly 1.6s cubic-bezier(0.2, 0.7, 0.4, 1) forwards;
}

.sb-g { background: %(gold)s center / contain no-repeat; }
.sb-s { background: %(silver)s center / contain no-repeat; }
.sb-c { background: %(copper)s center / contain no-repeat; }

@keyframes sb-fly {
  0%%   { opacity: 1; transform: translate(0, 0); }
  45%%  { opacity: 1; transform: translate(calc(var(--x) * 0.4vmin), calc(var(--h) * -0.7vmin)); }
  100%% { opacity: 0; transform: translate(calc(var(--x) * 0.7vmin), 16vmin); }
}

@keyframes sb-shake {
  50%% { transform: rotate(-6deg); }
}

@keyframes sb-text {
  0%%, 15%% { opacity: 0; transform: translate(-50%%, 1em); }
  25%%, 85%% { opacity: 1; transform: translate(-50%%, 0); }
  100%% { opacity: 0; transform: translate(-50%%, -0.5em); }
}

@keyframes sb-chest-out {
  0%%, 97%% { opacity: 1; }
  100%% { opacity: 0; }
}

/* раскладки */
html.fx-layout-ticker .sb-ground { height: 4vh; }
html.fx-layout-ticker .sb-hotbar { display: none; }
html.fx-layout-vertical .sb-hotbar { top: 8vh; font-size: 1.6vmin; }
''' % dict(heart=svg_uri(HEART), grass=svg_uri(GRASS), dirt=svg_uri(DIRT), chest=svg_uri(CHEST), items=items_css,
           gold=svg_uri(GOLD), silver=svg_uri(SILVER), copper=svg_uri(COPPER))
make_style(d, 'Песочница', css)
print('Sandbox ok')
