import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

d = start('Corporate')
BLUE = '#2F6FEB'

DEPTS = [('Отдел продаж', '#2F6FEB'), ('Бухгалтерия', '#16A34A'), ('HR', '#DB2777'), ('ИТ-отдел', '#7C3AED'),
         ('Маркетинг', '#EA580C'), ('Юротдел', '#0F766E'), ('Логистика', '#CA8A04'), ('Совет директоров', '#111827')]
CAL = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><rect x="3" y="5" width="18" height="16" rx="2.5" fill="#FFFFFF" stroke="%s" stroke-width="1.6"/>'
       '<rect x="3" y="5" width="18" height="5" rx="2.5" fill="%s"/><rect x="3" y="8" width="18" height="2" fill="%s"/>'
       '<path d="M8 3v4M16 3v4" stroke="%s" stroke-width="1.8" stroke-linecap="round"/>'
       '<rect x="6.5" y="12.5" width="3" height="2.5" rx="0.5" fill="%s"/><rect x="10.5" y="12.5" width="3" height="2.5" rx="0.5" fill="#C7D2FE"/>'
       '<rect x="14.5" y="12.5" width="3" height="2.5" rx="0.5" fill="#C7D2FE"/><rect x="6.5" y="16.3" width="3" height="2.5" rx="0.5" fill="#C7D2FE"/></svg>') % (BLUE, BLUE, BLUE, BLUE, BLUE)
STAR = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path d="M12 2.5l2.9 6 6.6.8-4.9 4.5 1.3 6.5L12 17l-5.9 3.3 1.3-6.5L2.5 9.3l6.6-.8z" fill="#F5B301"/></svg>'

ICON = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><rect width="24" height="24" rx="5" fill="#F3F5F9"/>'
        '<rect x="3" y="4" width="18" height="16" rx="2" fill="#FFFFFF" stroke="#D5DAE3" stroke-width="0.8"/>'
        '<rect x="5.5" y="13" width="2.5" height="4.5" fill="#93B4F8"/><rect x="9.5" y="10.5" width="2.5" height="7" fill="#5B8EF2"/>'
        '<rect x="13.5" y="8.5" width="2.5" height="9" fill="%s"/>' % BLUE +
        '<path d="M5.5 9.5 L10 7.5 L13 8 L18.5 5.5" fill="none" stroke="#16A34A" stroke-width="1.2" stroke-linecap="round"/>'
        '<path d="M17 5.2 L18.7 5.4 L18.2 7" fill="none" stroke="#16A34A" stroke-width="1.2" stroke-linecap="round"/></svg>')
write(d, 'icon.svg', ICON)

make_fonts(d, [('IBM Plex Sans', 'ibm-plex-sans', [400, 600])])

make_manifest(d, 'Корпоративная', 'Corporate', {
    'Color': '#1F2937', 'ColorUserName': '#111827', 'AccentColor': BLUE, 'BackgroundColor': '#FFFFFF',
    'BackgroundOpacity': 97, 'BorderRadius': 8, 'BorderWidth': 1, 'Padding': 11, 'TextSize': 17,
    'TextShadow': 'none', 'SoundScheme': 'bubble', 'ShowEffect': 'fadeInUp', 'HideEffect': 'fadeOut',
    'AvatarShape': 'round', 'ShowTimestamps': True,
}, [
    ('Departments', toggle('Отдел у каждого зрителя (по нику)', True)),
    ('ShowKPI', toggle('График «Вовлечённость чата» (сообщений в минуту)', True)),
    ('CompanyPlate', toggle('Табличка компании', True)),
    ('CompanyName', text('Название компании', 'ООО «Стрим и партнёры»')),
    ('EmployeeOfMonth', toggle('Донат: «Сотрудник месяца»', True)),
    ('AwardTitle', text('Заголовок награды', 'Сотрудник месяца')),
], [
    ('Departments', 'A department for every viewer (by username)'),
    ('ShowKPI', '“Chat engagement” chart (messages per minute)'),
    ('CompanyPlate', 'Company plate'),
    ('CompanyName', en_text('Company name', 'Stream & Partners LLC')),
    ('EmployeeOfMonth', 'Donation: “Employee of the month”'),
    ('AwardTitle', en_text('Award title', 'Employee of the month')),
])

make_index(d, 'Корпоративная',
           '''            <div class="fx-deco co-plate" v-if="CompanyPlate" aria-hidden="true"><i></i><span>{{ CompanyName || 'ООО «Стрим и партнёры»' }}</span></div>
            <div class="fx-deco co-kpi" v-if="ShowKPI" aria-hidden="true">
                <div class="co-kpi-head"><span>Вовлечённость чата</span><b :class="KpiDelta >= 0 ? 'up' : 'down'">{{ KpiDelta >= 0 ? '+' : '−' }}{{ Math.abs(KpiDelta) }}%</b></div>
                <div class="co-bars"><i v-for="(v, i) in KpiBars" :key="i" :style="{ height: v + '%' }" :class="{ now: i === KpiBars.length - 1 }"></i></div>
                <div class="co-kpi-foot"><span>−7 мин</span><span>сейчас · {{ PerMinute[PerMinute.length - 1] }} сообщ./мин</span></div>
            </div>
''', '''            <div class="fx-deco fx-oneshot co-award" v-if="FlashOn && EmployeeOfMonth" :key="FlashKey" aria-hidden="true">
                <i class="co-star"></i>
                <small>{{ AwardTitle || 'Сотрудник месяца' }}</small>
                <b>{{ DonorName || 'Коллега' }}</b>
                <span>за вклад в развитие стрима</span>
            </div>
''')

dept_css = ''.join('.co-depts .co-d%d .username::after { content: "%s"; color: %s; background: %s; }\n'
                   '.co-depts .co-d%d .div_message { border-left-color: %s; }\n' % (i, n, c, c + '1A', i, c)
                   for i, (n, c) in enumerate(DEPTS))

make_template(d, BLUE,
    helpers='''	function tagMessages() {
		var list = document.querySelectorAll('.messages .display_message');
		for (var i = 0; i < list.length; i++) {
			var el = list[i];
			if (el.__co) continue;
			el.__co = true;
			var nameEl = el.querySelector('.username');
			el.classList.add('co-d' + (hashString(nameEl ? nameEl.textContent : '') %% 8));
		}
	}
'''.replace('%%', '%'),
    donation='''		vm.DonorName = lastDonor(vm);
		if (vm.EmployeeOfMonth !== false) flash(vm, 4000);''',
    data=''', PerMinute: [0, 0, 0, 0, 0, 0, 0, 0], DonorName: \'\'''',
    classes='''					'co-depts': this.Departments !== false,''',
    computed='''			KpiBars: function () {
				var max = Math.max.apply(null, this.PerMinute.concat([4]));
				return this.PerMinute.map(function (v) { return Math.max(4, Math.round(v / max * 100)); });
			},
			KpiDelta: function () {
				var a = this.PerMinute[this.PerMinute.length - 2], b = this.PerMinute[this.PerMinute.length - 1];
				if (!a) return b ? 100 : 0;
				return Math.round((b - a) / a * 100);
			},''',
    mounted='''			var self = this;
			this.$watch(function () {
				var m = self.Messages;
				for (var i = m.length - 1; i >= 0; i--) if (!m[i].type) return String(m[i].GUID);
				return '';
			}, function (val, old) {
				if (!val || val === old) return;
				self.$nextTick(tagMessages);
				var p = self.PerMinute.slice();
				p[p.length - 1]++;
				self.PerMinute = p;
			});
			/* каждую минуту график сдвигается */
			setInterval(function () { self.PerMinute = self.PerMinute.slice(1).concat([0]); }, 60000);
			this.$nextTick(tagMessages);''')

css = '''
:root {
  --font: 'IBM Plex Sans', 'Segoe UI', Arial, sans-serif;
  --font-weight: 400;
  --co-blue: %(blue)s;
}

/* ---------- Сообщение как в рабочем мессенджере ---------- */
.div_message {
  color: #1F2937;
  background: var(--bg, rgba(255, 255, 255, 0.97));
  border: var(--borderw, 1px) solid #E2E6EE;
  border-left: 4px solid var(--co-blue);
  box-shadow: 0 1px 2px rgba(16, 24, 40, 0.08), 0 6px 16px rgba(16, 24, 40, 0.12);
  margin-top: 9px;
  line-height: 1.4;
}

.username {
  font-weight: 600;
}

/* отдел — плашка после ника */
.co-depts .username::after {
  display: inline-block;
  margin-left: 0.45em;
  padding: 0.05em 0.5em;
  font-size: 0.68em;
  font-weight: 600;
  line-height: 1.5;
  vertical-align: 0.15em;
  border-radius: 0.4em;
}

%(depts)s
.timestamp {
  float: right;
  margin: 0.1em 0 0 0.6em;
  color: #8A94A6;
  font-size: 0.72em;
}

.avatar img {
  box-shadow: 0 0 0 1.5px #FFFFFF, 0 0 0 2.5px #D5DAE3;
}

.text-message.reply {
  color: #4B5563 !important;
  border-left: 2px solid #D5DAE3;
  padding-left: 0.4em;
}

/* Донат: «важное» — как помеченное сообщение */
.text-message.highlighted {
  color: #1F2937 !important;
  font-weight: 600;
  background: #FFF4CC;
  padding: 0.05em 0.4em;
  border-radius: 0.3em;
  box-shadow: inset 0 0 0 1px #F5D565;
  -webkit-box-decoration-break: clone;
  box-decoration-break: clone;
}

.text-message.deleted {
  color: #9CA3AF !important;
}

.message-image {
  border-radius: 6px;
  border: 1px solid #E2E6EE;
}

/* ---------- Live-события: напоминание о встрече ---------- */
.live_event {
  color: #1F2937;
  background: #FFFFFF;
  border: 1px solid #C7D2FE;
  border-left: 4px solid var(--co-blue);
  border-radius: var(--radius, 8px);
  box-shadow: 0 6px 16px rgba(16, 24, 40, 0.14);
  padding: calc(var(--pad, 11px) + 1.15em) var(--pad, 11px) var(--pad, 11px) calc(var(--pad, 11px) + 2.1em);
  margin-top: 9px;
}

.live_event::before {
  content: "";
  position: absolute;
  left: var(--pad, 11px);
  top: 50%%;
  width: 1.5em;
  height: 1.5em;
  margin-top: -0.75em;
  background: %(cal)s center / contain no-repeat;
}

.live_event::after {
  content: "Напоминание · сейчас";
  position: absolute;
  left: calc(var(--pad, 11px) + 2.1em);
  top: calc(var(--pad, 11px) - 0.1em);
  font-size: 0.68em;
  font-weight: 600;
  letter-spacing: 0.03em;
  color: var(--co-blue);
  text-transform: uppercase;
}

/* ---------- Табличка компании ---------- */
.co-plate {
  top: 2.5vh;
  left: 2.5vw;
  z-index: 0;
  display: flex;
  align-items: center;
  gap: 0.5em;
  padding: 0.4em 0.8em 0.4em 0.5em;
  font-family: var(--font);
  font-weight: 600;
  font-size: clamp(13px, 2.3vmin, 28px);
  color: #111827;
  background: rgba(255, 255, 255, 0.95);
  border-radius: 0.5em;
  box-shadow: 0 4px 14px rgba(16, 24, 40, 0.16);
}

.co-plate i {
  width: 1.5em;
  height: 1.5em;
  border-radius: 0.35em;
  background: linear-gradient(135deg, #5B8EF2, var(--co-blue));
  box-shadow: inset 0 0 0 0.3em rgba(255, 255, 255, 0.0);
  position: relative;
}

.co-plate i::after {
  content: "";
  position: absolute;
  inset: 0.38em;
  border: 0.16em solid #FFFFFF;
  border-radius: 50%%;
  border-right-color: transparent;
}

/* ---------- KPI ---------- */
.co-kpi {
  top: 2.5vh;
  right: 2.5vw;
  z-index: 0;
  width: 11em;
  padding: 0.6em 0.75em;
  font-family: var(--font);
  font-size: clamp(12px, 2.1vmin, 26px);
  color: #374151;
  background: rgba(255, 255, 255, 0.96);
  border-radius: 0.6em;
  box-shadow: 0 4px 14px rgba(16, 24, 40, 0.16);
}

.co-kpi-head {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  font-weight: 600;
  font-size: 0.85em;
}

.co-kpi-head b.up { color: #16A34A; }
.co-kpi-head b.down { color: #DC2626; }

.co-bars {
  display: flex;
  align-items: flex-end;
  gap: 0.3em;
  height: 3.4em;
  margin: 0.5em 0 0.3em;
  border-bottom: 1px solid #D5DAE3;
}

.co-bars i {
  flex: 1;
  background: #BFD3FB;
  border-radius: 0.2em 0.2em 0 0;
  transition: height 0.6s ease;
}

.co-bars i.now {
  background: var(--co-blue);
}

.co-kpi-foot {
  display: flex;
  justify-content: space-between;
  font-size: 0.62em;
  color: #8A94A6;
}

/* ---------- Донат: сотрудник месяца ---------- */
.co-award {
  top: 12vh;
  left: 50%%;
  z-index: 50;
  display: flex;
  flex-direction: column;
  align-items: center;
  min-width: 14em;
  margin-left: -7em;
  padding: 1em 1.4em 1.1em;
  font-family: var(--font);
  font-size: clamp(18px, 4.2vmin, 50px);
  color: #111827;
  text-align: center;
  background: #FFFFFF;
  border-top: 0.25em solid #F5B301;
  border-radius: 0.6em;
  box-shadow: 0 1em 3em rgba(16, 24, 40, 0.35);
  animation: co-award 4s cubic-bezier(0.2, 0.9, 0.3, 1.2) forwards;
}

.co-star {
  width: 2.2em;
  height: 2.2em;
  background: %(star)s center / contain no-repeat;
  animation: co-star 1s ease-out;
}

.co-award small {
  margin-top: 0.3em;
  font-size: 0.62em;
  font-weight: 600;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  color: #B45309;
}

.co-award b {
  font-size: 1.4em;
  font-weight: 600;
  line-height: 1.2;
}

.co-award span {
  font-size: 0.6em;
  color: #6B7280;
}

@keyframes co-award {
  0%%   { opacity: 0; transform: translateY(1.5em) scale(0.92); }
  10%%, 88%% { opacity: 1; transform: none; }
  100%% { opacity: 0; transform: translateY(-0.6em); }
}

@keyframes co-star {
  0%%   { transform: scale(0) rotate(-120deg); }
  70%%  { transform: scale(1.2) rotate(10deg); }
  100%% { transform: scale(1) rotate(0); }
}

/* раскладки */
html.fx-layout-ticker .timestamp { float: none; }
html.fx-layout-ticker .live_event { padding-top: var(--pad, 11px); }
html.fx-layout-ticker .live_event::after { display: none; }
html.fx-layout-vertical .co-kpi, html.fx-layout-vertical .co-plate { top: 8vh; }
html.fx-layout-vertical .co-kpi { width: 9em; }
''' % dict(blue=BLUE, depts=dept_css, cal=svg_uri(CAL), star=svg_uri(STAR))
make_style(d, 'Корпоративная', css)
print('Corporate ok')
