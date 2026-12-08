import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

d = start('Panelka')
BLUE = '#1F4E9C'

NOISE = ('<svg xmlns="http://www.w3.org/2000/svg" width="160" height="160"><filter id="n"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" stitchTiles="stitch"/>'
         '<feColorMatrix values="0 0 0 0 0.25  0 0 0 0 0.24  0 0 0 0 0.22  0 0 0 0.55 0"/></filter><rect width="160" height="160" filter="url(#n)"/></svg>')
TILES = ('<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24">'
         '<rect width="24" height="24" fill="#E9EEF2"/><rect x="1" y="1" width="10" height="10" fill="#3D74B8"/><rect x="13" y="1" width="10" height="10" fill="#E9EEF2"/>'
         '<rect x="1" y="13" width="10" height="10" fill="#E9EEF2"/><rect x="13" y="13" width="10" height="10" fill="#7FA7D6"/>'
         '<path d="M0 12H24M12 0V24" stroke="#9A9A92" stroke-width="2"/></svg>')
DOOR = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><rect x="5" y="3" width="14" height="19" rx="1" fill="#FFFFFF"/>'
        '<rect x="7" y="5" width="10" height="7" fill="%s"/><circle cx="15.5" cy="15" r="1.2" fill="%s"/>'
        '<rect x="8" y="14" width="3" height="5" rx="0.5" fill="%s" opacity="0.5"/></svg>' % (BLUE, BLUE, BLUE))

ICON = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><rect width="24" height="24" rx="5" fill="#16213A"/>'
        '<rect x="5" y="4" width="14" height="19" fill="#B9B6AC"/>' +
        ''.join('<rect x="%g" y="%g" width="2.2" height="2" fill="%s"/>' % (6.5 + c * 3.1, 5.5 + r * 3.4, '#FFD36B' if (r * 4 + c) % 3 == 0 else '#3B4660')
                for r in range(5) for c in range(4)) +
        '<path d="M8 4V2M8 2.6L10 2.6M15 4V1.5" stroke="#B9B6AC" stroke-width="0.8"/></svg>')
write(d, 'icon.svg', ICON)

make_fonts(d, [('Podkova', 'podkova', [600, 700]), ('Roboto Condensed', 'roboto-condensed', [400, 700])])

make_manifest(d, 'Панелька', 'Panel Block', {
    'Color': '#1E1E1C', 'ColorUserName': '#2B2B28', 'AccentColor': BLUE, 'BackgroundColor': '#BDB9AE',
    'BackgroundOpacity': 100, 'BorderRadius': 2, 'BorderWidth': 3, 'Padding': 11, 'TextSize': 18,
    'TextShadow': 'none', 'SoundScheme': 'classic', 'ShowEffect': 'fadeInUp', 'HideEffect': 'fadeOutDown',
    'AvatarShape': 'square',
}, [
    ('ShowBuilding', toggle('Девятиэтажка сбоку (окна зажигаются от сообщений)', True)),
    ('Floors', select('Этажей', '9', [('5', '5 — хрущёвка'), ('9', '9 — девятиэтажка'), ('12', '12 — высотка')])),
    ('HousePlate', toggle('Адресная табличка', True)),
    ('PlateText', text('Текст таблички', 'ул. Стримеров, 12')),
    ('Mosaic', toggle('Плитка-мозаика на карточках', True)),
    ('Intercom', toggle('Донат: звонок в домофон', True)),
], [
    ('ShowBuilding', 'Panel block on the side (windows light up from messages)'),
    ('Floors', en_select('Floors', [('5', '5 — khrushchyovka'), ('9', '9 — nine-storey'), ('12', '12 — high-rise')])),
    ('HousePlate', 'Address plate'),
    ('PlateText', en_text('Plate text', 'Streamers St, 12')),
    ('Mosaic', 'Tile mosaic on the cards'),
    ('Intercom', 'Donation: intercom call'),
])

make_index(d, 'Панелька',
           '''            <div class="fx-deco pa-house" v-if="ShowBuilding" :class="{ 'pa-all': FlashOn }" aria-hidden="true">
                <div class="pa-roof"><i></i><i></i></div>
                <div class="pa-wall" :style="{ gridTemplateRows: 'repeat(' + FloorCount + ', 1fr)' }">
                    <span v-for="(w, i) in WindowList" :key="i" :class="{ lit: w }" :style="{ animationDelay: (i %% 7) * 0.08 + 's' }"></span>
                </div>
                <div class="pa-ground"><b></b><b></b></div>
            </div>
            <div class="fx-deco pa-plate" v-if="HousePlate" aria-hidden="true">{{ PlateText || 'ул. Стримеров, 12' }}</div>
'''.replace('%%', '%'), '''            <div class="fx-deco fx-oneshot pa-intercom" v-if="FlashOn && Intercom" :key="FlashKey" aria-hidden="true">
                <span class="pa-led"></span>
                <span class="pa-screen"><small>ВЫЗОВ</small><b>КВ. {{ Flat }}</b></span>
                <span class="pa-who" v-if="DonorName">{{ DonorName }}</span>
                <span class="pa-keys"><i v-for="n in 12" :key="n"></i></span>
            </div>
''')

make_template(d, BLUE,
    helpers='''	function rnd(n) {
		return Math.floor(Math.random() * n);
	}
''',
    donation='''		vm.Flat = 1 + rnd(4 * vm.FloorCount * 6);
		vm.DonorName = lastDonor(vm);
		flash(vm, 3200);''',
    data=''', Windows: [], Flat: 42, DonorName: \'\'''',
    classes='''					'pa-mosaic': this.Mosaic !== false,''',
    computed='''			FloorCount: function () {
				var n = parseInt(this.Floors, 10);
				return n === 5 || n === 12 ? n : 9;
			},
			WindowList: function () {
				var total = this.FloorCount * 6;
				var w = this.Windows.slice(0, total);
				while (w.length < total) w.push(seeded(w.length + 3) < 0.32);
				return w;
			},''',
    mounted='''			var self = this;
			/* новое сообщение — где-то зажигается (или гаснет) окно */
			this.$watch(function () {
				var m = self.Messages;
				for (var i = m.length - 1; i >= 0; i--) if (!m[i].type) return String(m[i].GUID);
				return '';
			}, function (val, old) {
				if (!val || val === old) return;
				var w = self.WindowList.slice();
				var i = rnd(w.length);
				var litCount = w.filter(Boolean).length;
				w[i] = litCount > w.length * 0.6 ? !w[i] : true;
				self.Windows = w;
			});''')

css = '''
:root {
  --font: 'Roboto Condensed', 'Segoe UI', Arial, sans-serif;
  --font-weight: 400;
  --pa-blue: %(blue)s;
}

/* ---------- Бетонная панель ---------- */
.div_message {
  color: #1E1E1C;
  background: %(noise)s 0 0 / 160px 160px, linear-gradient(180deg, rgba(255, 255, 255, 0.18), rgba(0, 0, 0, 0.06)), var(--bg, #BDB9AE);
  border: var(--borderw, 3px) solid #77736A;
  box-shadow:
    inset 0 0 0 1px rgba(255, 255, 255, 0.35),
    0 3px 0 #3C3A35,
    0 6px 14px rgba(0, 0, 0, 0.35);
  margin-top: 12px;
  line-height: 1.32;
}

/* чёрные «заделанные швы» по углам */
.div_message::after {
  content: "";
  position: absolute;
  inset: -3px;
  pointer-events: none;
  background:
    linear-gradient(#2A2925, #2A2925) left top / 0.9em 3px no-repeat,
    linear-gradient(#2A2925, #2A2925) left top / 3px 0.9em no-repeat,
    linear-gradient(#2A2925, #2A2925) right bottom / 0.9em 3px no-repeat,
    linear-gradient(#2A2925, #2A2925) right bottom / 3px 0.9em no-repeat;
}

/* плитка-мозаика слева */
.pa-mosaic .div_message {
  padding-left: calc(var(--pad, 11px) + 0.95em);
}

.pa-mosaic .div_message::before {
  content: "";
  position: absolute;
  left: 0;
  top: 0;
  bottom: 0;
  width: 0.6em;
  background: %(tiles)s 0 0 / 0.6em 0.6em repeat;
  border-right: 2px solid #77736A;
}

.username {
  font-family: 'Podkova', var(--font);
  font-weight: 700;
}

.timestamp {
  color: #5C5950;
}

.avatar img {
  box-shadow: 0 0 0 2px #77736A;
  filter: saturate(0.6);
}

.text-message.reply {
  color: #4F4C45 !important;
}

/* Донат: синяя эмалевая табличка */
.text-message.highlighted {
  color: #FFFFFF !important;
  background: var(--pa-blue);
  padding: 0.04em 0.45em;
  border-radius: 0.2em;
  box-shadow: inset 0 0 0 0.12em #FFFFFF, 0 0 0 0.08em var(--pa-blue);
  -webkit-box-decoration-break: clone;
  box-decoration-break: clone;
}

.text-message.deleted {
  color: #7A766C !important;
}

.message-image {
  border: 3px solid #77736A;
  border-radius: 0;
}

/* ---------- Live-события: адресная табличка ---------- */
.live_event {
  color: #FFFFFF;
  background: linear-gradient(180deg, #2A60B6, var(--pa-blue));
  border: 0.18em solid #FFFFFF;
  border-radius: 0.35em;
  box-shadow: 0 0 0 0.12em var(--pa-blue), 0 4px 12px rgba(0, 0, 0, 0.35);
  padding-left: calc(var(--pad, 11px) + 1.6em);
  margin-top: 12px;
  font-family: 'Podkova', var(--font);
  font-weight: 600;
}

.live_event::before {
  content: "";
  position: absolute;
  left: var(--pad, 11px);
  top: 50%%;
  width: 1.2em;
  height: 1.2em;
  margin-top: -0.6em;
  background: %(door)s center / contain no-repeat;
}

/* ---------- Дом ---------- */
.pa-house {
  right: 2vw;
  bottom: 0;
  z-index: 0;
  width: clamp(120px, 20vw, 300px);
  height: 74vh;
  display: flex;
  flex-direction: column;
  filter: drop-shadow(0 0 10px rgba(0, 0, 0, 0.35));
}

.pa-roof {
  position: relative;
  height: 4%%;
  background: #6F6B62;
  border-bottom: 3px solid #4B4842;
}

.pa-roof i {
  position: absolute;
  bottom: 100%%;
  width: 2px;
  height: 3vh;
  background: #6F6B62;
}

.pa-roof i::before {
  content: "";
  position: absolute;
  top: 0.4vh;
  left: -0.8vw;
  width: 1.8vw;
  height: 2px;
  background: #6F6B62;
  box-shadow: 0 0.6vh 0 #6F6B62;
}

.pa-roof i:nth-child(1) { left: 22%%; }
.pa-roof i:nth-child(2) { left: 70%%; height: 2.2vh; }

.pa-wall {
  flex: 1;
  display: grid;
  grid-template-columns: repeat(6, 1fr);
  gap: 0.9vh 0.5vw;
  padding: 1vh 0.7vw;
  background:
    linear-gradient(90deg, transparent 49.6%%, #8E8A80 49.6%% 50.4%%, transparent 50.4%%),
    %(noise)s 0 0 / 160px 160px,
    #A9A59B;
}

.pa-wall span {
  background: #2F3A52;
  box-shadow: inset 0 0 0 2px #E2DED4;
  transition: background 0.6s ease;
}

.pa-wall span.lit {
  background: radial-gradient(circle at 50%% 40%%, #FFE7A3, #F2B648 80%%);
  box-shadow: inset 0 0 0 2px #E2DED4, 0 0 8px rgba(255, 200, 90, 0.55);
}

/* донат: все окна загораются волной */
.pa-all .pa-wall span {
  animation: pa-wave 3.2s ease both;
}

@keyframes pa-wave {
  10%%, 75%% { background: radial-gradient(circle at 50%% 40%%, #FFF2C7, #FFC657 80%%); box-shadow: inset 0 0 0 2px #E2DED4, 0 0 12px rgba(255, 210, 100, 0.8); }
}

.pa-ground {
  height: 6%%;
  display: flex;
  justify-content: space-around;
  align-items: flex-end;
  background: #8E8A80;
  border-top: 3px solid #5C5950;
}

.pa-ground b {
  width: 14%%;
  height: 80%%;
  background: #3D3A34;
  border-top: 0.6vh solid #5C5950;
  box-shadow: 0 -1.4vh 0 -0.5vh rgba(255, 220, 120, 0.7);
}

/* ---------- Адресная табличка ---------- */
.pa-plate {
  top: 2.5vh;
  left: 2.5vw;
  z-index: 3;
  padding: 0.3em 0.8em;
  font-family: 'Podkova', var(--font);
  font-weight: 600;
  font-size: clamp(14px, 2.6vmin, 30px);
  color: #FFFFFF;
  background: linear-gradient(180deg, #2A60B6, var(--pa-blue));
  border: 0.16em solid #FFFFFF;
  border-radius: 0.4em;
  box-shadow: 0 0 0 0.12em var(--pa-blue), 0 3px 10px rgba(0, 0, 0, 0.4);
  white-space: nowrap;
}

/* ---------- Донат: домофон ---------- */
.pa-intercom {
  top: 10vh;
  left: 50%%;
  z-index: 50;
  display: grid;
  grid-template-columns: auto 1fr;
  grid-template-areas: "led screen" "who who" "keys keys";
  gap: 0.5em 0.7em;
  width: 13em;
  margin-left: -6.5em;
  padding: 0.9em;
  font-family: 'Roboto Condensed', sans-serif;
  font-size: clamp(14px, 2.6vmin, 30px);
  color: #DADADA;
  background: linear-gradient(180deg, #5E5E5E, #3A3A3A);
  border-radius: 0.5em;
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.25), 0 8px 24px rgba(0, 0, 0, 0.5);
  animation: pa-pop 3.2s ease both;
}

.pa-led {
  grid-area: led;
  align-self: center;
  width: 0.6em;
  height: 0.6em;
  border-radius: 50%%;
  background: #FF3B30;
  box-shadow: 0 0 8px #FF3B30;
  animation: pa-led 0.4s steps(1) infinite;
}

.pa-screen {
  grid-area: screen;
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  padding: 0.25em 0.5em;
  font-family: 'Podkova', monospace;
  color: #9CFF7A;
  background: #0E1A0B;
  border-radius: 0.2em;
  text-shadow: 0 0 6px rgba(156, 255, 122, 0.7);
}

.pa-screen small {
  font-size: 0.7em;
  animation: pa-led 0.8s steps(1) infinite;
}

.pa-screen b {
  font-weight: 400;
  font-size: 1.25em;
}

.pa-who {
  grid-area: who;
  font-weight: 700;
  text-align: center;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.pa-keys {
  grid-area: keys;
  display: grid;
  grid-template-columns: repeat(6, 1fr);
  gap: 0.3em;
}

.pa-keys i {
  height: 0.9em;
  border-radius: 0.2em;
  background: linear-gradient(180deg, #8A8A8A, #5A5A5A);
  box-shadow: inset 0 -2px 0 rgba(0, 0, 0, 0.35);
}

@keyframes pa-led {
  50%% { opacity: 0.25; }
}

@keyframes pa-pop {
  0%%   { opacity: 0; transform: translateY(-1.2em) scale(0.9); }
  10%%, 88%% { opacity: 1; transform: none; }
  100%% { opacity: 0; transform: translateY(-0.6em); }
}

/* раскладки */
html.fx-layout-ticker .pa-house { display: none; }
html.fx-layout-vertical .pa-house { width: 30vw; height: 50vh; }
html.fx-layout-vertical .pa-plate { top: 8vh; }
''' % dict(blue=BLUE, noise=svg_uri(NOISE), tiles=svg_uri(TILES), door=svg_uri(DOOR))
make_style(d, 'Панелька', css)
print('Panelka ok')
