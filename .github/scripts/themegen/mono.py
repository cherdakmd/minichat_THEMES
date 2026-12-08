import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

d = start('Mono')

PALETTES = {
    'mono':      dict(fg='#D4D4D4', dim='#7A7A7A', bg='#111111', acc='#FFFFFF', sel='#D4D4D4',
                      nick=['#FFFFFF', '#BDBDBD', '#E0E0E0', '#A8A8A8', '#F2F2F2', '#C8C8C8', '#9E9E9E', '#D9D9D9']),
    'solarized': dict(fg='#93A1A1', dim='#586E75', bg='#002B36', acc='#B58900', sel='#93A1A1',
                      nick=['#B58900', '#CB4B16', '#DC322F', '#D33682', '#6C71C4', '#268BD2', '#2AA198', '#859900']),
    'gruvbox':   dict(fg='#EBDBB2', dim='#928374', bg='#282828', acc='#FABD2F', sel='#EBDBB2',
                      nick=['#FB4934', '#B8BB26', '#FABD2F', '#83A598', '#D3869B', '#8EC07C', '#FE8019', '#D5C4A1']),
    'phosphor':  dict(fg='#33FF66', dim='#1E9940', bg='#031A0A', acc='#B6FFC9', sel='#33FF66',
                      nick=['#7CFF9E', '#33FF66', '#B6FFC9', '#5CE68A', '#9DFFB8', '#2EE65C', '#C8FFD6', '#66FF8C']),
    'light':     dict(fg='#24292F', dim='#6E7781', bg='#FFFFFF', acc='#0550AE', sel='#24292F',
                      nick=['#0550AE', '#8250DF', '#CF222E', '#116329', '#953800', '#0A3069', '#BF3989', '#1A7F37']),
}

ICON = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><rect width="24" height="24" rx="5" fill="#1E1E1E"/>'
        '<rect x="3" y="6" width="3" height="1.6" fill="#7A7A7A"/><rect x="7" y="6" width="5" height="1.6" fill="#FABD2F"/><rect x="13" y="6" width="7" height="1.6" fill="#D4D4D4"/>'
        '<rect x="3" y="10" width="3" height="1.6" fill="#7A7A7A"/><rect x="7" y="10" width="4" height="1.6" fill="#83A598"/><rect x="12" y="10" width="5" height="1.6" fill="#D4D4D4"/>'
        '<rect x="3" y="14" width="3" height="1.6" fill="#7A7A7A"/><rect x="7" y="14" width="6" height="1.6" fill="#D3869B"/><rect x="14" y="14" width="4" height="1.6" fill="#D4D4D4"/>'
        '<rect x="3" y="17.6" width="1.6" height="1.6" fill="#D4D4D4"/><rect x="5.6" y="17.4" width="2.4" height="2" fill="#D4D4D4"/></svg>')
write(d, 'icon.svg', ICON)

make_fonts(d, [('IBM Plex Mono', 'ibm-plex-mono', [400, 600])])

make_manifest(d, 'Моноширинная', 'Monospace', {
    'Color': '#D4D4D4', 'ColorUserName': '#FFFFFF', 'AccentColor': '#FABD2F', 'BackgroundColor': '#111111',
    'BackgroundOpacity': 0, 'BorderRadius': 0, 'BorderWidth': 0, 'Padding': 1, 'TextSize': 17,
    'TextShadow': 'hard', 'TextShadowColor': '#000000', 'SoundScheme': 'classic', 'ShowEffect': 'null',
    'HideEffect': 'fadeOut', 'AnimationSpeed': 200, 'ShowAvatars': False, 'ShowServiceIcons': False,
    'ShowBadges': False, 'ShowTimestamps': True, 'MaxMessages': 14, 'GlitchDonations': False,
}, [
    ('LineFormat', select('Формат строки', 'irc', [('irc', '[12:34] <ник> текст'), ('shell', 'ник@чат:~$ текст'), ('log', '12:34 | ник | текст')])),
    ('Palette', select('Палитра', 'gruvbox', [('mono', 'Моно (серая)'), ('gruvbox', 'Gruvbox'), ('solarized', 'Solarized'), ('phosphor', 'Зелёный фосфор'), ('light', 'Светлая (для светлых сцен)')])),
    ('NickColors', toggle('Разные цвета ников (по нику)', True)),
    ('LineNumbers', toggle('Номера строк', False)),
    ('Window', toggle('Окно терминала с заголовком', False)),
    ('WindowTitle', text('Заголовок окна', 'minichat — bash — 80×24')),
    ('Cursor', toggle('Курсор-приглашение внизу', True)),
    ('VisualBell', toggle('Донат: «визуальный звонок» — экран мигает инверсией', True)),
], [
    ('LineFormat', en_select('Line format', [('irc', '[12:34] <nick> text'), ('shell', 'nick@chat:~$ text'), ('log', '12:34 | nick | text')])),
    ('Palette', en_select('Palette', [('mono', 'Mono (grey)'), ('gruvbox', 'Gruvbox'), ('solarized', 'Solarized'), ('phosphor', 'Green phosphor'), ('light', 'Light (for light scenes)')])),
    ('NickColors', 'Different username colours (by username)'),
    ('LineNumbers', 'Line numbers'),
    ('Window', 'Terminal window with a title bar'),
    ('WindowTitle', en_text('Window title', 'minichat — bash — 80×24')),
    ('Cursor', 'Prompt cursor at the bottom'),
    ('VisualBell', 'Donation: “visual bell”, the screen flashes inverted'),
])

make_index(d, 'Моноширинная',
           '''            <div class="fx-deco mo-window" v-if="Window" aria-hidden="true"><div class="mo-title"><i></i><i></i><i></i><span>{{ WindowTitle || 'minichat — bash — 80×24' }}</span></div></div>
''', '''            <div class="mo-prompt" v-if="Cursor" :style="{ fontSize: TextSize / 16 + 'em' }" aria-hidden="true"><span class="mo-ps">{{ PromptText }}</span><span class="mo-cur"></span></div>
            <div class="fx-deco fx-oneshot mo-bell" v-if="FlashOn && VisualBell" :key="FlashKey" aria-hidden="true"></div>
''')
# ник без двоеточия — разделители рисует формат строки
p = os.path.join(d, 'index.html')
s = read(p)
assert '{{ message.UserName }}:</span>' in s
s = s.replace('{{ message.UserName }}:</span>', '{{ message.UserName }}</span>')
write(d, 'index.html', s)

pal_css = ''
for name, p in PALETTES.items():
    pal_css += 'html.mo-pal-%s { --mo-fg: %s; --mo-dim: %s; --mo-bg: %s; --mo-acc: %s; --mo-sel: %s; %s }\n' % (
        name, p['fg'], p['dim'], p['bg'], p['acc'], p['sel'], ' '.join('--mo-c%d: %s;' % (i, c) for i, c in enumerate(p['nick'])))
nick_css = ''.join('.mo-nicks .mo-c%d .username { color: var(--mo-c%d) !important; }\n' % (i, i) for i in range(8))

make_template(d, '#FABD2F',
    helpers='''	var PAL = ['mono', 'gruvbox', 'solarized', 'phosphor', 'light'];
	var FMT = ['irc', 'shell', 'log'];

	function tagMessages() {
		var list = document.querySelectorAll('.messages .display_message');
		for (var i = 0; i < list.length; i++) {
			var el = list[i];
			if (el.__mo) continue;
			el.__mo = true;
			var nameEl = el.querySelector('.username');
			el.classList.add('mo-c' + (hashString(nameEl ? nameEl.textContent : '') %% 8));
		}
	}
'''.replace('%%', '%'),
    donation='''		if (vm.VisualBell !== false) flash(vm, 420);''',
    classes='''					'mo-nicks': this.NickColors !== false,
					'mo-lines': this.LineNumbers === true,
					'mo-noav': this.ShowAvatars === false,''',
    computed='''			PromptText: function () {
				var f = this.LineFormat;
				if (f === 'shell') return 'стример@чат:~$ ';
				if (f === 'log') return '>>> ';
				return '[' + (this.Now || '') + '] > ';
			},''',
    data=''', Now: \'\'''',
    mounted='''			var self = this;
			var apply = function () {
				var cl = document.documentElement.classList;
				PAL.forEach(function (p) { cl.remove('mo-pal-' + p); });
				FMT.forEach(function (f) { cl.remove('mo-fmt-' + f); });
				cl.add('mo-pal-' + (PAL.indexOf(self.Palette) >= 0 ? self.Palette : 'gruvbox'));
				cl.add('mo-fmt-' + (FMT.indexOf(self.LineFormat) >= 0 ? self.LineFormat : 'irc'));
				cl.toggle('mo-window-on', self.Window === true);
			};
			apply();
			this.$watch(function () { return [self.Palette, self.LineFormat, self.Window].join('|'); }, apply);
			var tick = function () {
				var t = new Date(), h = t.getHours(), m = t.getMinutes();
				self.Now = (h < 10 ? '0' : '') + h + ':' + (m < 10 ? '0' : '') + m;
			};
			tick();
			setInterval(tick, 15000);
			this.$watch(function () { return self.Messages.length + '|' + (self.Messages.length ? self.Messages[self.Messages.length - 1].GUID : ''); }, function () {
				self.$nextTick(tagMessages);
			});
			this.$nextTick(tagMessages);''')

css = '''
:root {
  --font: 'IBM Plex Mono', Consolas, 'Courier New', monospace;
  --font-weight: 400;
}

%(pals)s
/* ---------- Строка лога: без плашек и анимаций ---------- */
.messages {
  counter-reset: mo-line;
}

.display_message {
  counter-increment: mo-line;
}

.div_message {
  color: var(--mo-fg);
  background: var(--bg, transparent);
  border-radius: 0;
  margin-top: 0.12em;
  line-height: 1.35;
}

/* светлая палитра — без тени (иначе грязно) */
html.mo-pal-light .messages,
html.mo-pal-light .live-events,
html.mo-pal-light .mo-prompt {
  text-shadow: none !important;
}

.mo-lines .div_message::before {
  content: counter(mo-line, decimal-leading-zero);
  display: inline-block;
  min-width: 2.4ch;
  margin-right: 1ch;
  color: var(--mo-dim);
  text-align: right;
}

.username {
  font-weight: 600;
  color: var(--mo-acc) !important;
  margin-right: 1ch;
}

%(nicks)s
.timestamp {
  font-size: 1em;
  color: var(--mo-dim);
  margin-right: 1ch;
}

/* [12:34] <ник> текст */
html.mo-fmt-irc .timestamp::before { content: "["; }
html.mo-fmt-irc .timestamp::after { content: "]"; }
html.mo-fmt-irc .username::before { content: "<"; color: var(--mo-dim); font-weight: 400; }
html.mo-fmt-irc .username::after { content: ">"; color: var(--mo-dim); font-weight: 400; }

/* ник@чат:~$ текст */
html.mo-fmt-shell .timestamp { display: none; }
html.mo-fmt-shell .username::after { content: "@чат:~$"; color: var(--mo-dim); font-weight: 400; }

/* 12:34 | ник | текст */
html.mo-fmt-log .timestamp::after { content: " |"; }
html.mo-fmt-log .username::after { content: " |"; color: var(--mo-dim); font-weight: 400; }

.mo-noav .avatar {
  display: none !important;
}

.avatar img,
.service-icon img,
.badges img {
  filter: grayscale(1);
}

.text-message {
  color: var(--mo-fg) !important;
}

.text-message.reply {
  color: var(--mo-dim) !important;
}

/* Донат: инверсия строки */
.text-message.highlighted {
  color: var(--mo-bg) !important;
  background: var(--mo-sel);
  text-shadow: none;
  -webkit-box-decoration-break: clone;
  box-decoration-break: clone;
}

.text-message.highlighted::before {
  content: "$ ";
}

.text-message.deleted {
  color: var(--mo-dim) !important;
}

.message-image {
  border-radius: 0;
}

/* ---------- Live-события: *** как в IRC ---------- */
.live_event {
  color: var(--mo-acc);
  background: transparent;
  border-radius: 0;
  padding: 0.05em var(--pad, 1px);
  margin-top: 0.12em;
  line-height: 1.35;
}

.live_event::before {
  content: "*** ";
  color: var(--mo-dim);
}

/* ---------- Курсор-приглашение ---------- */
.mo-prompt {
  position: relative;
  z-index: 1;
  padding: 0.1em var(--pad, 1px) 0;
  font-family: var(--font);
  line-height: 1.35;
  color: var(--mo-dim);
  text-shadow: 1px 1px 0 #000000;
}

.mo-cur {
  display: inline-block;
  width: 0.6em;
  height: 1.1em;
  vertical-align: -0.2em;
  background: var(--mo-fg);
  animation: mo-blink 1.06s steps(1) infinite;
}

@keyframes mo-blink {
  50%% { opacity: 0; }
}

/* ---------- Окно терминала ---------- */
html.mo-window-on #widget {
  padding: 0 calc(8px + 1.2vw) calc(6px + 1.2vw);
}

.mo-window {
  inset: 1vh 1vw;
  z-index: 0;
  background: var(--mo-bg);
  opacity: 0.94;
  border: 1px solid rgba(128, 128, 128, 0.35);
  border-radius: 8px;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.45);
}

.mo-title {
  display: flex;
  align-items: center;
  gap: 0.45em;
  height: 2em;
  padding: 0 0.8em;
  font-family: var(--font);
  font-size: clamp(11px, 1.9vmin, 22px);
  color: var(--mo-dim);
  border-bottom: 1px solid rgba(128, 128, 128, 0.25);
}

.mo-title i {
  width: 0.8em;
  height: 0.8em;
  border-radius: 50%%;
  background: #FF5F57;
}

.mo-title i:nth-child(2) { background: #FEBC2E; }
.mo-title i:nth-child(3) { background: #28C840; }

.mo-title span {
  flex: 1;
  text-align: center;
  margin-right: 2.5em;
}

/* ---------- Донат: визуальный звонок ---------- */
.mo-bell {
  inset: 0;
  z-index: 60;
  background: #FFFFFF;
  mix-blend-mode: difference;
  animation: mo-bell 0.42s steps(1) forwards;
}

@keyframes mo-bell {
  0%%   { opacity: 1; }
  25%%  { opacity: 0; }
  50%%  { opacity: 1; }
  75%%, 100%% { opacity: 0; }
}

/* раскладки */
html.fx-layout-ticker .mo-prompt { display: none; }
html.fx-layout-ticker .mo-lines .div_message::before { display: none; }
''' % dict(pals=pal_css, nicks=nick_css)
make_style(d, 'Моноширинная', css)
print('Mono ok')
