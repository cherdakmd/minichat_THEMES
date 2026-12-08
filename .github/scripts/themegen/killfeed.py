import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

d = start('KillFeed')
RED = '#FF3B3B'


def w(path, vb='0 0 64 24'):
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="%s" fill="#FFFFFF">%s</svg>' % (vb, path)


WEAPONS = [
    # винтовка
    w('<path d="M2 9h34l2 -3h12v3h12v3H50l-2 2h-6l-1 6h-6l1 -6h-4l-3 4h-7l3 -4H2z"/><rect x="20" y="5" width="10" height="2"/>'),
    # пистолет
    w('<path d="M18 5h28v6H34l-2 2h-3l-2 9h-8l2 -9h-3z"/><rect x="44" y="4" width="3" height="2"/>'),
    # нож
    w('<path d="M6 12 C20 4 40 4 52 9 L36 13z"/><rect x="50" y="8" width="12" height="6" rx="2"/>'),
    # граната
    w('<circle cx="30" cy="14" r="8"/><rect x="26" y="3" width="8" height="4"/><path d="M34 5 C40 2 44 6 42 9" fill="none" stroke="#FFFFFF" stroke-width="2"/>'),
    # дробовик
    w('<path d="M2 10h40l3 -3h8v3h9v3H52l-4 3h-9l-1 5h-6l1 -5H2z"/><rect x="10" y="13" width="18" height="3"/>'),
    # снайперка
    w('<path d="M0 11h40l2 -2h22v3H48l-3 3h-5l-1 6h-6l1 -6H0z"/><rect x="22" y="4" width="14" height="4" rx="2"/><rect x="26" y="8" width="2" height="2"/>'),
]
SKULL = w('<path d="M12 2C6.5 2 3 5.8 3 10.4c0 2.8 1.3 4.6 3 5.6V19h3v-2h2v2h2v-2h2v2h3v-3c1.7 -1 3 -2.8 3 -5.6C21 5.8 17.5 2 12 2z"/>'
          '<circle cx="8.3" cy="10.8" r="2.3" fill="#C8102E"/><circle cx="15.7" cy="10.8" r="2.3" fill="#C8102E"/>', '0 0 24 24')
DIAMOND = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path d="M12 2 L22 12 L12 22 L2 12z" fill="#FFC531"/><path d="M12 7 L17 12 L12 17 L7 12z" fill="#1A1A1A"/></svg>'

ICON = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><rect width="24" height="24" rx="5" fill="#14171C"/>'
        '<rect x="2" y="5" width="20" height="5" rx="1" fill="rgba(0,0,0,0.6)" stroke="#FF3B3B" stroke-width="0.6"/>'
        '<rect x="3.2" y="6.7" width="5" height="1.6" fill="#5AB0FF"/><rect x="15.8" y="6.7" width="5" height="1.6" fill="#FF8A3D"/>'
        '<path d="M9.5 7.2h4l0.5 -0.6h1v1.8h-2l-0.6 0.9h-1.2l0.2 -0.9h-1.9z" fill="#FFFFFF"/>'
        '<rect x="2" y="12" width="20" height="5" rx="1" fill="rgba(0,0,0,0.6)"/><rect x="3.2" y="13.7" width="7" height="1.6" fill="#FF8A3D"/>'
        '<circle cx="18" cy="14.5" r="1.6" fill="#FFFFFF"/><path d="M4 21h6M14 21h6" stroke="#FFC531" stroke-width="1.2"/></svg>')
write(d, 'icon.svg', ICON)

make_fonts(d, [('Fira Sans Extra Condensed', 'fira-sans-extra-condensed', [500, 800])])

make_manifest(d, 'Киллфид', 'Kill Feed', {
    'Color': '#F2F4F7', 'ColorUserName': '#5AB0FF', 'AccentColor': RED, 'BackgroundColor': '#0B0D10',
    'BackgroundOpacity': 62, 'BorderRadius': 3, 'BorderWidth': 0, 'Padding': 8, 'TextSize': 19,
    'TextShadow': 'hard', 'SoundScheme': 'retro', 'ShowEffect': 'fadeInRight', 'HideEffect': 'fadeOutRight',
    'AvatarShape': 'square', 'AnimationSpeed': 450, 'MaxMessages': 8,
}, [
    ('TeamColors', toggle('Ники в цветах двух команд', True)),
    ('WeaponIcons', toggle('Значок оружия у каждого ника', True)),
    ('AlignRight', toggle('Лента справа, как в игре', False)),
    ('ShowRadar', toggle('Радар с точками-зрителями', True)),
    ('ShowAmmo', toggle('Счётчик патронов (сообщение — выстрел)', True)),
    ('MagSize', slider('Патронов в магазине', 30, 5, 100)),
    ('StreakBanner', toggle('Донат: баннер серии («ДВОЙНОЙ», «ТРОЙНОЙ»…)', True)),
], [
    ('TeamColors', 'Usernames in two team colours'),
    ('WeaponIcons', 'A weapon icon next to every username'),
    ('AlignRight', 'Feed on the right, like in-game'),
    ('ShowRadar', 'Radar with viewer dots'),
    ('ShowAmmo', 'Ammo counter (each message is a shot)'),
    ('MagSize', 'Magazine size'),
    ('StreakBanner', 'Donation: streak banner (“DOUBLE”, “TRIPLE”…)'),
])

make_index(d, 'Киллфид',
           '''            <div class="fx-deco kf-radar" v-if="ShowRadar" aria-hidden="true">
                <i class="kf-sweep"></i>
                <b v-for="(p, i) in RadarDots" :key="p.k" :class="p.team" :style="{ left: p.x + '%', top: p.y + '%', animationDelay: (i * 0.3) + 's' }"></b>
                <em></em>
            </div>
            <div class="fx-deco kf-ammo" v-if="ShowAmmo" :class="{ 'kf-low': Ammo <= MagCap * 0.2, 'kf-reload': Reloading }" aria-hidden="true">
                <span class="kf-mag">{{ Reloading ? '—' : Ammo }}</span><span class="kf-res">/ {{ MagCap * 3 }}</span>
                <small v-if="Reloading">ПЕРЕЗАРЯДКА</small>
                <i class="kf-bullets"><s v-for="n in Math.min(MagCap, 30)" :key="n" :class="{ off: n > Math.ceil(Ammo / MagCap * Math.min(MagCap, 30)) }"></s></i>
            </div>
''', '''            <div class="fx-deco fx-oneshot kf-streak" v-if="FlashOn && StreakBanner" :key="FlashKey" aria-hidden="true">
                <i></i><b>{{ StreakText }}</b><span v-if="DonorName">{{ DonorName }}</span>
            </div>
''')

make_template(d, RED,
    helpers='''	var STREAK = ['ДОНАТ!', 'ДВОЙНОЙ ДОНАТ!', 'ТРОЙНОЙ ДОНАТ!', 'МЕГА-ДОНАТ!', 'УЛЬТРА-ДОНАТ!', 'НЕУДЕРЖИМ!'];
	var streakTimer = null;
	var reloadTimer = null;

	/* Оружие и команда — по хешу ника (стабильно для зрителя) */
	function tagMessages(vm) {
		var list = document.querySelectorAll('.messages .display_message');
		for (var i = 0; i < list.length; i++) {
			var el = list[i];
			if (el.__kf) continue;
			el.__kf = true;
			var nameEl = el.querySelector('.username');
			var h = hashString(nameEl ? nameEl.textContent : '');
			el.classList.add('kf-w' + (h % 6));
			el.classList.add(h % 2 ? 'kf-blue' : 'kf-orange');
			if (el.querySelector('.text-message.highlighted')) el.classList.add('kf-hs');
		}
	}
''',
    donation='''		vm.Streak = Math.min(STREAK.length - 1, vm.Streak + 1);
		clearTimeout(streakTimer);
		streakTimer = setTimeout(function () { vm.Streak = -1; }, 30000);
		vm.DonorName = lastDonor(vm);
		/* донат — полный магазин */
		vm.Ammo = vm.MagCap;
		vm.Reloading = false;
		if (vm.StreakBanner !== false) flash(vm, 2400);''',
    data=''', Streak: -1, DonorName: \'\', Ammo: 30, Reloading: false, Dots: []''',
    classes='''					'kf-teams': this.TeamColors !== false,
					'kf-weapons': this.WeaponIcons !== false,''',
    computed='''			MagCap: function () {
				return clamp(this.MagSize, 30, 5, 100);
			},
			StreakText: function () {
				return STREAK[Math.max(0, this.Streak)];
			},
			RadarDots: function () {
				return this.Dots;
			},''',
    mounted='''			var self = this;
			this.Ammo = this.MagCap;
			var apply = function () {
				document.documentElement.classList.toggle('kf-right', self.AlignRight === true);
			};
			apply();
			this.$watch('AlignRight', apply);
			this.$watch('MagCap', function (v) { self.Ammo = Math.min(self.Ammo, v); });
			this.$watch(function () {
				var m = self.Messages;
				for (var i = m.length - 1; i >= 0; i--) if (!m[i].type) return String(m[i].GUID) + '|' + m[i].UserName;
				return '';
			}, function (val, old) {
				if (!val || val === old) return;
				self.$nextTick(function () { tagMessages(self); });
				/* выстрел */
				if (!self.Reloading) {
					self.Ammo--;
					if (self.Ammo <= 0) {
						self.Ammo = 0;
						self.Reloading = true;
						clearTimeout(reloadTimer);
						reloadTimer = setTimeout(function () { self.Ammo = self.MagCap; self.Reloading = false; }, 2200);
					}
				}
				/* точка на радаре (последние 8 зрителей) */
				var name = val.split('|').slice(1).join('|');
				var h = hashString(name);
				var dots = self.Dots.filter(function (p) { return p.n !== name; });
				dots.push({ n: name, k: val, x: 12 + (h %% 76), y: 12 + ((h >> 7) %% 76), team: h %% 2 ? 'b' : 'o' });
				self.Dots = dots.slice(-8);
			});
			this.$nextTick(function () { tagMessages(self); });'''.replace('%%', '%'))

weapon_css = ''.join('.kf-weapons .kf-w%d .username::after { -webkit-mask-image: %s; mask-image: %s; }\n' % (i, svg_uri(s), svg_uri(s)) for i, s in enumerate(WEAPONS))

css = '''
:root {
  --font: 'Fira Sans Extra Condensed', 'Segoe UI', Arial, sans-serif;
  --font-weight: 500;
  --kf-blue: #5AB0FF;
  --kf-orange: #FF8A3D;
}

/* ---------- Строки киллфида ---------- */
.div_message {
  color: #F2F4F7;
  background: linear-gradient(90deg, var(--bg, rgba(11, 13, 16, 0.62)) 0%%, var(--bg, rgba(11, 13, 16, 0.62)) 70%%, rgba(11, 13, 16, 0.25) 100%%);
  border-left: 3px solid rgba(255, 255, 255, 0.25);
  margin-top: 5px;
  line-height: 1.25;
}

html.kf-right .messages {
  text-align: right;
}

html.kf-right .div_message {
  border-left: 0;
  border-right: 3px solid rgba(255, 255, 255, 0.25);
  background: linear-gradient(270deg, var(--bg, rgba(11, 13, 16, 0.62)) 0%%, var(--bg, rgba(11, 13, 16, 0.62)) 70%%, rgba(11, 13, 16, 0.25) 100%%);
}

.username {
  font-weight: 800;
  letter-spacing: 0.02em;
  text-transform: uppercase;
}

.kf-teams .kf-blue .username { color: var(--kf-blue) !important; }
.kf-teams .kf-orange .username { color: var(--kf-orange) !important; }
.kf-teams .kf-blue .div_message { border-color: var(--kf-blue); }
.kf-teams .kf-orange .div_message { border-color: var(--kf-orange); }

/* значок оружия после ника (вместо двоеточия визуально) */
.kf-weapons .username::after {
  content: "";
  display: inline-block;
  width: 1.9em;
  height: 0.8em;
  margin: 0 0 0 0.35em;
  vertical-align: -0.05em;
  background: #FFFFFF;
  -webkit-mask: center / contain no-repeat;
  mask: center / contain no-repeat;
}

%(weapons)s
/* донат — «хедшот»: череп вместо оружия */
.kf-weapons .kf-hs .username::after {
  width: 1em;
  background: %(red)s;
  -webkit-mask-image: %(skull)s;
  mask-image: %(skull)s;
}

.timestamp {
  color: #9AA3AE;
  font-weight: 800;
}

.avatar img {
  box-shadow: 0 0 0 1.5px rgba(255, 255, 255, 0.5);
}

.text-message.reply {
  color: #B8C2CE !important;
}

/* Донат: красная полоса, как убийство игрока */
.text-message.highlighted {
  color: #FFFFFF !important;
  font-weight: 800;
}

.display_message.kf-hs .div_message {
  background: linear-gradient(90deg, rgba(200, 16, 46, 0.78), rgba(200, 16, 46, 0.35));
  border-color: #FFFFFF !important;
  box-shadow: inset 0 0 0 1.5px rgba(255, 90, 90, 0.9);
}

.text-message.deleted {
  color: #6E7781 !important;
}

.message-image {
  border-radius: 2px;
}

/* ---------- Live-события: задача ---------- */
.live_event {
  color: #FFE7A6;
  background: linear-gradient(90deg, rgba(26, 22, 8, 0.85), rgba(26, 22, 8, 0.4));
  border-left: 3px solid #FFC531;
  border-radius: 2px;
  padding-left: calc(var(--pad, 8px) + 1.5em);
  margin-top: 5px;
  font-weight: 800;
  text-transform: uppercase;
  letter-spacing: 0.04em;
}

.live_event::before {
  content: "";
  position: absolute;
  left: var(--pad, 8px);
  top: 50%%;
  width: 1em;
  height: 1em;
  margin-top: -0.5em;
  background: %(diamond)s center / contain no-repeat;
  animation: kf-obj 1.2s ease-in-out infinite;
}

@keyframes kf-obj {
  50%% { transform: scale(0.8); filter: brightness(1.4); }
}

/* ---------- Радар ---------- */
.kf-radar {
  top: 3vh;
  left: 2.5vw;
  z-index: 0;
  width: clamp(90px, 17vmin, 200px);
  height: clamp(90px, 17vmin, 200px);
  border-radius: 50%%;
  overflow: hidden;
  background:
    radial-gradient(circle, transparent 0 32%%, rgba(120, 255, 170, 0.18) 32.5%% 33.5%%, transparent 34%% 65%%, rgba(120, 255, 170, 0.18) 65.5%% 66.5%%, transparent 67%%),
    linear-gradient(transparent 49.6%%, rgba(120, 255, 170, 0.2) 49.6%% 50.4%%, transparent 50.4%%),
    linear-gradient(90deg, transparent 49.6%%, rgba(120, 255, 170, 0.2) 49.6%% 50.4%%, transparent 50.4%%),
    rgba(8, 18, 12, 0.72);
  box-shadow: 0 0 0 2px rgba(120, 255, 170, 0.45), 0 0 14px rgba(0, 0, 0, 0.5);
}

.kf-sweep {
  position: absolute;
  inset: 0;
  background: conic-gradient(from 0deg, rgba(120, 255, 170, 0.45), rgba(120, 255, 170, 0) 70deg);
  animation: kf-sweep 3s linear infinite;
}

@keyframes kf-sweep {
  to { transform: rotate(360deg); }
}

.kf-radar b {
  position: absolute;
  width: 7%%;
  height: 7%%;
  margin: -3.5%% 0 0 -3.5%%;
  border-radius: 50%%;
  animation: kf-ping 3s ease-in-out infinite;
}

.kf-radar b.b { background: var(--kf-blue); box-shadow: 0 0 6px var(--kf-blue); }
.kf-radar b.o { background: var(--kf-orange); box-shadow: 0 0 6px var(--kf-orange); }

@keyframes kf-ping {
  0%%, 100%% { opacity: 0.55; }
  10%% { opacity: 1; transform: scale(1.4); }
}

.kf-radar em {
  position: absolute;
  left: 50%%;
  top: 50%%;
  width: 0;
  height: 0;
  margin: -5px 0 0 -4px;
  border: 4px solid transparent;
  border-bottom: 9px solid #FFFFFF;
  border-top: 0;
}

/* ---------- Патроны ---------- */
.kf-ammo {
  right: 2.5vw;
  top: 3vh;
  z-index: 0;
  display: grid;
  grid-template-columns: auto auto;
  align-items: baseline;
  column-gap: 0.3em;
  font-family: var(--font);
  font-size: clamp(18px, 4vmin, 48px);
  color: #F2F4F7;
  text-shadow: 2px 2px 0 rgba(0, 0, 0, 0.7);
}

.kf-mag {
  font-weight: 800;
  font-size: 1.5em;
  line-height: 1;
  text-align: right;
}

.kf-res {
  font-weight: 500;
  color: #9AA3AE;
}

.kf-ammo small {
  grid-column: 1 / 3;
  justify-self: end;
  font-size: 0.42em;
  font-weight: 800;
  letter-spacing: 0.12em;
  color: #FFC531;
  animation: kf-blink 0.5s steps(1) infinite;
}

.kf-bullets {
  grid-column: 1 / 3;
  justify-self: end;
  display: flex;
  gap: 0.07em;
  margin-top: 0.15em;
}

.kf-bullets s {
  width: 0.13em;
  height: 0.5em;
  background: #F2C14E;
  border-radius: 0.06em 0.06em 0 0;
  box-shadow: 1px 1px 0 rgba(0, 0, 0, 0.6);
}

.kf-bullets s.off {
  background: rgba(255, 255, 255, 0.18);
}

.kf-low .kf-mag {
  color: %(red)s;
}

@keyframes kf-blink {
  50%% { opacity: 0.2; }
}

/* ---------- Донат: баннер серии ---------- */
.kf-streak {
  top: 14vh;
  left: 0;
  right: 0;
  z-index: 50;
  display: flex;
  flex-direction: column;
  align-items: center;
  font-family: var(--font);
  text-transform: uppercase;
  animation: kf-banner 2.4s ease forwards;
}

.kf-streak i {
  width: clamp(40px, 9vmin, 110px);
  height: clamp(40px, 9vmin, 110px);
  background: %(red)s;
  -webkit-mask: %(skull)s center / contain no-repeat;
  mask: %(skull)s center / contain no-repeat;
  filter: drop-shadow(0 0 10px rgba(255, 59, 59, 0.8));
}

.kf-streak b {
  margin-top: 0.1em;
  padding: 0.05em 0.6em;
  font-weight: 800;
  font-size: clamp(28px, 7vmin, 90px);
  font-style: italic;
  letter-spacing: 0.04em;
  color: #FFFFFF;
  background: linear-gradient(90deg, transparent, rgba(200, 16, 46, 0.85) 15%%, rgba(200, 16, 46, 0.85) 85%%, transparent);
  text-shadow: 3px 3px 0 rgba(0, 0, 0, 0.6);
}

.kf-streak span {
  margin-top: 0.3em;
  font-weight: 800;
  font-size: clamp(14px, 3vmin, 36px);
  letter-spacing: 0.12em;
  color: #FFE7A6;
  text-shadow: 2px 2px 0 rgba(0, 0, 0, 0.7);
}

@keyframes kf-banner {
  0%%   { opacity: 0; transform: scale(1.6); }
  10%%  { opacity: 1; transform: scale(0.96); }
  16%%  { transform: scale(1); }
  85%%  { opacity: 1; transform: none; }
  100%% { opacity: 0; transform: translateY(-1em); }
}

/* раскладки */
html.fx-layout-ticker .kf-radar { display: none; }
html.fx-layout-ticker .kf-ammo { top: 2vh; }
html.fx-layout-vertical .kf-radar, html.fx-layout-vertical .kf-ammo { top: 8vh; }
''' % dict(weapons=weapon_css, red=RED, skull=svg_uri(SKULL), diamond=svg_uri(DIAMOND))
make_style(d, 'Киллфид', css)
print('KillFeed ok')
