import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

d = start('Abyss')
PALE = '#E8ECF2'

# тонкая орнаментальная линия: затухающие концы, ромб и завитки в центре
ORN = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 20" preserveAspectRatio="none">'
       '<defs><linearGradient id="f" x1="0" x2="1"><stop offset="0" stop-color="#E8ECF2" stop-opacity="0"/>'
       '<stop offset="0.3" stop-color="#E8ECF2" stop-opacity="0.9"/><stop offset="0.7" stop-color="#E8ECF2" stop-opacity="0.9"/>'
       '<stop offset="1" stop-color="#E8ECF2" stop-opacity="0"/></linearGradient></defs>'
       '<rect x="0" y="9.4" width="400" height="1.2" fill="url(#f)"/></svg>')
CREST = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 80 20" fill="none" stroke="#E8ECF2" stroke-width="1.3">'
         '<path d="M40 2 L46 10 L40 18 L34 10z" fill="#0B0F1A"/><circle cx="40" cy="10" r="1.8" fill="#E8ECF2" stroke="none"/>'
         '<path d="M33 10 C26 10 24 4 18 6 C14 7 15 12 19 11"/><path d="M47 10 C54 10 56 4 62 6 C66 7 65 12 61 11"/>'
         '<path d="M6 10 L16 10 M64 10 L74 10"/></svg>')
MASK = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 26"><path d="M10 1 C15 1 18 4 18 9 C18 15 15 20 10 25 C5 20 2 15 2 9 C2 4 5 1 10 1z" fill="#E8ECF2"/>'
        '<path d="M5 2 L3 -3 M15 2 L17 -3" stroke="#E8ECF2" stroke-width="2"/>'
        '<ellipse cx="6.8" cy="11" rx="2.4" ry="3.6" fill="#0B0F1A"/><ellipse cx="13.2" cy="11" rx="2.4" ry="3.6" fill="#0B0F1A"/></svg>')
LANTERN = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#E8ECF2" stroke-width="1.4">'
           '<path d="M12 1 V4"/><path d="M8 4 H16 L18 8 V17 L16 21 H8 L6 17 V8z"/><circle cx="12" cy="12.5" r="3" fill="#BFE6FF" stroke="none"/></svg>')

ICON = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><rect width="24" height="24" rx="5" fill="#0B0F1A"/>'
        '<circle cx="12" cy="12" r="9" fill="none" stroke="#E8ECF2" stroke-width="0.8" opacity="0.5"/>'
        '<path d="M12 4.5 C16 4.5 18 7 18 10.5 C18 15 15.5 18 12 21 C8.5 18 6 15 6 10.5 C6 7 8 4.5 12 4.5z" fill="#E8ECF2"/>'
        '<path d="M8.5 5.5 L7 2 M15.5 5.5 L17 2" stroke="#E8ECF2" stroke-width="1.3" stroke-linecap="round"/>'
        '<ellipse cx="9.6" cy="11.5" rx="1.7" ry="2.6" fill="#0B0F1A"/><ellipse cx="14.4" cy="11.5" rx="1.7" ry="2.6" fill="#0B0F1A"/>'
        '<circle cx="4" cy="18" r="0.8" fill="#BFE6FF"/><circle cx="20" cy="6" r="0.6" fill="#BFE6FF"/></svg>')
write(d, 'icon.svg', ICON)

make_fonts(d, [('Cormorant SC', 'cormorant-sc', [600]), ('Cormorant Garamond', 'cormorant-garamond', [500, 700])])

make_manifest(d, 'Бездна', 'Abyss', {
    'Color': PALE, 'ColorUserName': '#FFFFFF', 'AccentColor': '#BFE6FF', 'BackgroundColor': '#0B0F1A',
    'BackgroundOpacity': 80, 'BorderRadius': 2, 'BorderWidth': 0, 'Padding': 13, 'TextSize': 20,
    'TextShadow': 'soft', 'TextShadowColor': '#000000', 'SoundScheme': 'crystal', 'ShowEffect': 'fadeIn',
    'HideEffect': 'fadeOut', 'AnimationSpeed': 1100,
}, [
    ('Spores', toggle('Светящиеся споры поднимаются вверх', True)),
    ('SporeAmount', slider('Количество спор', 5, 1, 10)),
    ('SoulVessel', toggle('Сосуд души и маски (наполняется от сообщений)', True)),
    ('CardOrnament', toggle('Орнамент на карточках', True)),
    ('Vignette', toggle('Тёмная виньетка по краям', False)),
    ('TitleCard', toggle('Донат: имя донатера титром, как название локации', True)),
    ('TitleCaption', text('Подпись над именем', 'Щедрый странник')),
], [
    ('Spores', 'Glowing spores drift upwards'),
    ('SporeAmount', 'Spore amount'),
    ('SoulVessel', 'Soul vessel and masks (fills with messages)'),
    ('CardOrnament', 'Ornament on the cards'),
    ('Vignette', 'Dark vignette at the edges'),
    ('TitleCard', 'Donation: donor name as an area title'),
    ('TitleCaption', en_text('Caption above the name', 'Generous wanderer')),
])

spores = ''.join('<i style="left:%d%%;animation-duration:%ds;animation-delay:-%ds;--s:%.2f;--dx:%dvw" :class="{ off: %d > SporeAmount * 3 }"></i>' % (
    (i * 37 + 11) % 100, 14 + (i * 7) % 12, (i * 5) % 20, 0.5 + ((i * 13) % 10) / 10, ((i * 17) % 9) - 4, i) for i in range(30))
make_index(d, 'Бездна',
           '''            <div class="fx-deco ab-vignette" v-if="Vignette" aria-hidden="true"></div>
            <div class="fx-deco ab-spores" v-if="Spores" aria-hidden="true">%s</div>
            <div class="fx-deco ab-vessel" v-if="SoulVessel" :class="{ full: FlashOn }" aria-hidden="true">
                <span class="ab-orb"><i :style="{ height: SoulLevel + '%%' }"></i></span>
                <span class="ab-masks"><b v-for="n in 5" :key="n" :class="{ broken: n > Masks }"></b></span>
            </div>
''' % spores, '''            <div class="fx-deco fx-oneshot ab-title" v-if="FlashOn && TitleCard" :key="FlashKey" aria-hidden="true">
                <small>{{ TitleCaption || 'Щедрый странник' }}</small>
                <b>{{ DonorName || '???' }}</b>
                <i></i>
            </div>
''')

make_template(d, '#BFE6FF',
    donation='''		vm.DonorName = lastDonor(vm);
		vm.Soul = 10;
		vm.Masks = 5;
		if (vm.TitleCard !== false) flash(vm, 4200);''',
    data=''', Soul: 0, Masks: 5, DonorName: \'\'''',
    classes='''					'ab-orn': this.CardOrnament !== false,''',
    computed='''			SoulLevel: function () {
				return Math.round(Math.min(10, this.Soul) * 9.2);
			},''',
    mounted='''			var self = this;
			/* сообщение — частица души; полный сосуд лечит маску; долгая тишина — маска трескается */
			var quiet = null;
			var arm = function () {
				clearTimeout(quiet);
				quiet = setTimeout(function () { if (self.Masks > 1) self.Masks--; arm(); }, 120000);
			};
			arm();
			this.$watch(function () {
				var m = self.Messages;
				for (var i = m.length - 1; i >= 0; i--) if (!m[i].type) return String(m[i].GUID);
				return '';
			}, function (val, old) {
				if (!val || val === old) return;
				arm();
				self.Soul++;
				if (self.Soul > 10) {
					self.Soul = 1;
					if (self.Masks < 5) self.Masks++;
				}
			});''')

css = '''
:root {
  --font: 'Cormorant Garamond', 'Segoe UI', Georgia, serif;
  --font-weight: 500;
  --ab-pale: %(pale)s;
}

/* ---------- Карточки ---------- */
.div_message {
  color: var(--ab-pale);
  background: radial-gradient(120%% 140%% at 50%% 0%%, rgba(40, 52, 80, 0.35), rgba(0, 0, 0, 0) 60%%), var(--bg, rgba(11, 15, 26, 0.8));
  margin-top: 14px;
  line-height: 1.3;
}

.ab-orn .div_message {
  padding-top: calc(var(--pad, 13px) + 0.25em);
  padding-bottom: calc(var(--pad, 13px) + 0.25em);
}

.ab-orn .div_message::before,
.ab-orn .div_message::after {
  content: "";
  position: absolute;
  left: 0;
  right: 0;
  height: 0.7em;
  background: %(crest)s center / auto 100%% no-repeat, %(orn)s center / 100%% 100%% no-repeat;
}

.ab-orn .div_message::before {
  top: -0.35em;
}

.ab-orn .div_message::after {
  bottom: -0.35em;
  transform: scaleY(-1);
  background: %(orn)s center / 100%% 100%% no-repeat;
  opacity: 0.6;
}

.username {
  font-family: 'Cormorant SC', var(--font);
  font-weight: 600;
  letter-spacing: 0.05em;
}

.timestamp {
  color: #8E9AB0;
  font-style: italic;
}

.avatar img {
  filter: grayscale(0.6) brightness(0.9);
  box-shadow: 0 0 0 1px rgba(232, 236, 242, 0.6);
}

.text-message.reply {
  color: #A9B4C8 !important;
  font-style: italic;
}

/* Донат: светящийся «душевный» текст */
.text-message.highlighted {
  color: #FFFFFF !important;
  font-weight: 700;
  text-shadow: 0 0 6px rgba(191, 230, 255, 0.9), 0 0 16px rgba(191, 230, 255, 0.6) !important;
}

.text-message.deleted {
  color: #5E6A80 !important;
}

.message-image {
  border-radius: 2px;
  filter: brightness(0.9);
}

/* ---------- Live-события ---------- */
.live_event {
  color: #FFFFFF;
  font-style: italic;
  font-weight: 700;
  background: linear-gradient(90deg, rgba(11, 15, 26, 0), rgba(11, 15, 26, 0.85) 18%%, rgba(11, 15, 26, 0.85) 82%%, rgba(11, 15, 26, 0));
  border-radius: 0;
  padding-left: calc(var(--pad, 13px) + 1.6em);
  margin-top: 14px;
  text-shadow: 0 0 8px rgba(191, 230, 255, 0.55);
}

.live_event::before {
  content: "";
  position: absolute;
  left: var(--pad, 13px);
  top: 50%%;
  width: 1.15em;
  height: 1.15em;
  margin-top: -0.6em;
  background: %(lantern)s center / contain no-repeat;
  filter: drop-shadow(0 0 4px rgba(191, 230, 255, 0.8));
  animation: ab-sway 3s ease-in-out infinite;
  transform-origin: 50%% 0;
}

.live_event::after {
  content: "";
  position: absolute;
  left: 15%%;
  right: 15%%;
  bottom: 0;
  height: 1px;
  background: linear-gradient(90deg, transparent, rgba(232, 236, 242, 0.7), transparent);
}

@keyframes ab-sway {
  50%% { transform: rotate(8deg); }
}

/* ---------- Споры ---------- */
.ab-spores {
  inset: 0;
  z-index: 0;
  overflow: hidden;
}

.ab-spores i {
  position: absolute;
  bottom: -2vh;
  width: calc(0.8vmin * var(--s));
  height: calc(0.8vmin * var(--s));
  border-radius: 50%%;
  background: #DDF3FF;
  box-shadow: 0 0 1.2vmin 0.3vmin rgba(191, 230, 255, 0.7);
  opacity: 0;
  animation-name: ab-rise;
  animation-timing-function: linear;
  animation-iteration-count: infinite;
}

.ab-spores i.off {
  display: none;
}

@keyframes ab-rise {
  0%%   { opacity: 0; transform: translate(0, 0); }
  10%%  { opacity: 0.9; }
  50%%  { transform: translate(var(--dx), -55vh); opacity: 0.7; }
  90%%  { opacity: 0.4; }
  100%% { opacity: 0; transform: translate(calc(var(--dx) * -0.5), -108vh); }
}

.ab-vignette {
  inset: 0;
  z-index: 0;
  background: radial-gradient(ellipse at center, transparent 55%%, rgba(0, 0, 0, 0.75) 100%%);
}

/* ---------- Сосуд души ---------- */
.ab-vessel {
  top: 3vh;
  left: 2.5vw;
  z-index: 0;
  display: flex;
  align-items: center;
  gap: 0.6em;
  font-size: clamp(14px, 2.6vmin, 32px);
}

.ab-orb {
  position: relative;
  width: 3.4em;
  height: 3.4em;
  border-radius: 50%%;
  overflow: hidden;
  background: radial-gradient(circle at 50%% 40%%, #1A2236, #05070C);
  box-shadow: 0 0 0 0.12em var(--ab-pale), 0 0 0 0.3em #05070C, 0 0 0 0.38em rgba(232, 236, 242, 0.5);
}

.ab-orb i {
  position: absolute;
  left: 0;
  right: 0;
  bottom: 0;
  background: linear-gradient(180deg, #FFFFFF, #CFE3F2);
  box-shadow: 0 -0.1em 0.4em rgba(255, 255, 255, 0.8);
  transition: height 0.8s ease;
}

.ab-vessel.full .ab-orb {
  animation: ab-glow 1.4s ease-in-out 3;
}

@keyframes ab-glow {
  50%% { box-shadow: 0 0 0 0.12em #FFFFFF, 0 0 0 0.3em #05070C, 0 0 1.4em 0.6em rgba(191, 230, 255, 0.9); }
}

.ab-masks {
  display: flex;
  gap: 0.35em;
}

.ab-masks b {
  width: 1.05em;
  height: 1.35em;
  background: %(mask)s center / contain no-repeat;
  filter: drop-shadow(0 0 3px rgba(0, 0, 0, 0.9));
  transition: opacity 0.4s ease;
}

.ab-masks b.broken {
  opacity: 0.18;
}

/* ---------- Донат: титр локации ---------- */
.ab-title {
  top: 18vh;
  left: 0;
  right: 0;
  z-index: 50;
  display: flex;
  flex-direction: column;
  align-items: center;
  font-family: 'Cormorant SC', serif;
  color: #FFFFFF;
  text-shadow: 0 0 1vmin rgba(0, 0, 0, 0.95), 0 0 3vmin rgba(0, 0, 0, 0.8);
  animation: ab-title 4.2s ease forwards;
}

.ab-title small {
  font-family: 'Cormorant Garamond', serif;
  font-style: italic;
  font-weight: 500;
  font-size: clamp(16px, 3.4vmin, 42px);
  letter-spacing: 0.08em;
  color: var(--ab-pale);
}

.ab-title b {
  font-weight: 600;
  font-size: clamp(32px, 9vmin, 120px);
  letter-spacing: 0.12em;
  line-height: 1.05;
}

.ab-title i {
  width: clamp(200px, 50vmin, 640px);
  height: clamp(12px, 3vmin, 36px);
  background: %(crest)s center / auto 100%% no-repeat, %(orn)s center / 100%% 100%% no-repeat;
  filter: drop-shadow(0 0 0.6vmin rgba(0, 0, 0, 0.9));
  animation: ab-line 4.2s ease forwards;
}

@keyframes ab-title {
  0%%   { opacity: 0; }
  20%%, 78%% { opacity: 1; }
  100%% { opacity: 0; }
}

@keyframes ab-line {
  0%%   { transform: scaleX(0.2); }
  30%%  { transform: scaleX(1); }
}

/* раскладки */
html.fx-layout-ticker .ab-orn .div_message::before, html.fx-layout-ticker .ab-orn .div_message::after { display: none; }
html.fx-layout-ticker .ab-orn .div_message { padding-top: var(--pad, 13px); padding-bottom: var(--pad, 13px); }
html.fx-layout-vertical .ab-vessel { top: 8vh; }
''' % dict(pale=PALE, orn=svg_uri(ORN), crest=svg_uri(CREST), mask=svg_uri(MASK), lantern=svg_uri(LANTERN))
make_style(d, 'Бездна', css)
print('Abyss ok')
