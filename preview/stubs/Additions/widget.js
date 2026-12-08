/* ============================================================
   ЗАГЛУШКА widget.js — только для локального превью тем!
   В реальном Minichat используется собственный Additions/widget.js,
   который соединяется с чатом и подставляет настоящие сообщения.
   Эта заглушка имитирует тот же контракт (Messages, GetAction,
   свойства из manifest.json и т.д.) и генерирует демо-ленту.
   ============================================================ */
(function () {
	'use strict';

	/* ---------- Состояние (контракт Minichat) ---------- */
	var state = {
		HasSettings: true,
		Messages: [],
		HideMessages: 30,
		MaxMessages: 8,
		DeleteMessageText: '[Сообщение удалено]',
		ShowEffect: 'null',
		HideEffect: 'null',
		TypeSpeed: 50,
		TextSize: 18,
		Color: '#ffffff',
		ColorUserName: '#cccccc',
		UseColorUserName: true,
		ShowServiceIcons: true,
		ShowAvatars: true,
		ShowBadges: true,
		ShowLive: true,
	};

	// Часть свойств нужна шаблонам как глобальные переменные (как в реальном widget.js)
	window.HasSettings = true;

	/* ---------- Приложение Vue ---------- */
	var vm = null; // корневой экземпляр (реактивный прокси) — все мутации только через него
	var app = (window.app = Vue.createApp({
		data: function () {
			return state;
		},
		methods: {
			NoAvatar: function (m) {
				return !m.Avatar || !m.Avatar.Default;
			},
			FormattedMessage: function (m) {
				if (m.isDeleted) return this.DeleteMessageText;
				if (m.type === 'Live') return m.EventText || m.Text || '';
				return m.FormattedText != null ? m.FormattedText : (m.Text || '');
			},
		},
		mounted: function () {
			// this — реактивный прокси корневого компонента
			Demo.attach(this);
		},
	}));

	function R() {
		return vm || state;
	}

	/* ---------- Свойства из manifest.json ---------- */
	function loadManifest() {
		return new Promise(function (resolve) {
			if (typeof fetch !== 'function') return resolve(null);
			fetch('manifest.json', { cache: 'no-store' })
				.then(function (r) { return r.ok ? r.json() : null; })
				.then(resolve)
				.catch(function () { resolve(null); });
		});
	}

	function domReady(fn) {
		if (document.readyState !== 'loading') fn();
		else document.addEventListener('DOMContentLoaded', fn);
	}

	// Важно: монтируем Vue ТОЛЬКО после применения свойств манифеста,
	// чтобы все настройки были реактивными с самого начала
	loadManifest().then(function (manifest) {
		if (manifest && manifest.Properties) {
			Object.keys(manifest.Properties).forEach(function (k) {
				var v = manifest.Properties[k];
				if (v && v.Value !== undefined) state[k] = v.Value;
			});
		}
		// настройки, пришедшие из галереи до загрузки манифеста, важнее значений по умолчанию
		Object.keys(pendingValues).forEach(function (k) { state[k] = pendingValues[k]; });
		domReady(function () {
			vm = app.mount('#widget');
		});
	});

	/* ---------- GetAction (для обёрток в template.js тем) ---------- */
	var queuedAction = { Type: 'None' };

	function GetAction() {
		var a = queuedAction;
		queuedAction = { Type: 'None' };
		return a;
	}
	window.GetAction = GetAction;

	/* ---------- Управление из галереи (postMessage) ---------- */
	var pendingValues = {};

	function applyValue(key, value) {
		if (!vm) {
			pendingValues[key] = value;
			state[key] = value;
			return;
		}
		var t = R();
		if (t.$data && !(key in t.$data))
			t.$data[key] = value;
		else
			t[key] = value;
	}

	window.addEventListener('message', function (e) {
		var d = e.data || {};
		switch (d.cmd) {
			case 'pause': Demo.paused = !!d.value; break;
			case 'rate': Demo.rate = Number(d.value) || 1; break;
			case 'clear': R().Messages.splice(0); break;
			case 'trigger': Demo.trigger(d.kind, d.liveType); break;
			case 'idle':
				if (typeof ThemeFX !== 'undefined' && ThemeFX.showIdle) ThemeFX.showIdle();
				break;
			case 'set': applyValue(d.key, d.value); break;
			case 'applyMany':
				var values = d.values || {};
				Object.keys(values).forEach(function (k) { applyValue(k, values[k]); });
				break;
			case 'sound':
				// тест звука из галереи: играем независимо от EnableSound
				if (typeof ThemeFX !== 'undefined' && ThemeFX.playSound) {
					var prev = R().EnableSound;
					R().EnableSound = true;
					ThemeFX.playSound('donation');
					setTimeout(function () { R().EnableSound = prev; }, 1500);
				}
				break;
		}
	});

	/* ---------- Демо-лента сообщений ---------- */
	function svgURI(svg) {
		return 'data:image/svg+xml;utf8,' + encodeURIComponent(svg);
	}

	var AVATAR_COLORS = ['#E63946', '#457B9D', '#2A9D8F', '#E9C46A', '#9B5DE5', '#F15BB5', '#00BBF9', '#43AA8B'];

	var USERS = [
		{ name: 'ProstoMax', color: '#7EE787' },
		{ name: 'xX_Kotik_Xx', color: '#FF69B4' },
		{ name: 'СтримовыйБот', color: '#00E5FF' },
		{ name: 'l33t_h4x0r', color: '#FFD700' },
		{ name: 'Мария', color: '#FF8C42' },
		{ name: 'Ded_INSIDE_2007', color: '#C77DFF' },
		{ name: 'NightOwl', color: '#4FC3F7' },
		{ name: 'Зритель №1', color: '#A0E548' },
	];

	var TEXTS = [
		'Привет всем! 👋',
		'Ого, какая красивая тема!',
		'Это выглядит просто огонь 🔥',
		'Погнали катку!',
		'Кто сегодня побеждает? Ставлю на Max',
		'GG WP',
		'😂😂😂',
		'Первый раз здесь, всем привет!',
		'А можно шрифт побольше?',
		'Сегодня погода супер, а вы сидите в чате 😄',
		'+1 к карме за оверлей',
		'LOL',
		'Ещё донатиков! 🪙',
		'Классика никогда не устареет',
		'Ну всё, я на вашей стороне 😎',
		'Слишком красиво, аж завидно',
		'Это же лучшая тема из всех!',
	];

	/* Кастомные смайлики: реальный Minichat отдаёт их в FormattedText как HTML
	   (<picture>/<img class="emoticon">, как у VK Видео Live / Twitch / 7TV).
	   Демо-лента показывает их, чтобы ловить темы, которые выводят HTML текстом. */
	var EMOTES = [
		{ bg: '#FFB703', face: '😹' },
		{ bg: '#8338EC', face: '🚀' },
		{ bg: '#06D6A0', face: '🐸' },
		{ bg: '#EF476F', face: '❤' },
	];

	function makeEmote(i) {
		var e = EMOTES[i % EMOTES.length];
		var src = svgURI(
			'<svg xmlns="http://www.w3.org/2000/svg" width="56" height="56">' +
			'<rect width="56" height="56" rx="12" fill="' + e.bg + '"/>' +
			'<text x="28" y="39" font-size="30" text-anchor="middle">' + e.face + '</text>' +
			'</svg>');
		return '<picture><source srcset="' + src + '" /><img class="emoticon" loading="lazy" src="' + src + '" /></picture>';
	}

	function escapeHTML(s) {
		return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
	}

	function makeEmoteText() {
		var n = 1 + Math.floor(Math.random() * 4);
		var first = Math.floor(Math.random() * EMOTES.length);
		var html = '';
		for (var i = 0; i < n; i++) html += makeEmote(first + i);
		var words = ['', 'ахах ', 'GG ', 'го '];
		return escapeHTML(words[Math.floor(Math.random() * words.length)]) + html;
	}

	// LiveType — как в API Minichat (Follow, Subscription, GiftSubscription, Raid…)
	var LIVE_EVENTS = [
		{ LiveType: 'Follow', EventText: 'NightOwl теперь отслеживает канал' },
		{ LiveType: 'Subscription', EventText: 'ProstoMax оформил(а) подписку на канал!' },
		{ LiveType: 'Subscription', EventText: 'Мария продлила подписку — 3 месяца подряд!' },
		{ LiveType: 'GiftSubscription', EventText: 'Бородач подарил(а) 5 подписок чату' },
		{ LiveType: 'Raid', EventText: 'Рейд от ZloyKot — 42 зрителя' },
		{ LiveType: 'Reward', EventText: 'Lena_Pi получила награду «Гидратация» за баллы канала' },
		{ LiveType: 'Support', EventText: 'xX_Kotik_Xx поддержал(а) канал на Boosty!' },
		{ LiveType: 'Donation', EventText: 'Аноним задонатил 300 рублей' },
		{ LiveType: 'WatchStreak', EventText: 'Пельмень смотрит стримы 10 дней подряд' },
	];

	// Роли (Roles в API Minichat) и !команды с ответами бота — для демонстрации
	// значков ролей, подсветки обращений и фильтра команд/ботов (ThemeFX v1.7)
	var ROLES = [
		{ p: 0.10, roles: ['Moderator'] },
		{ p: 0.08, roles: ['VIP'] },
		{ p: 0.03, roles: ['Owner'] },
	];
	var COMMANDS = [
		{ cmd: '!discord', reply: 'Наш Discord: discord.gg/stream — заходите!' },
		{ cmd: '!tg', reply: 'Telegram стримера: t.me/stream' },
		{ cmd: '!uptime', reply: 'Стрим идёт 2 ч 14 мин' },
		{ cmd: '!розыгрыш', reply: 'Розыгрыш в 21:00 — пишите !участвую' },
	];
	var MENTIONS = ['@стример привет! Как настроение?', 'стример, а когда следующий стрим?', '@стример спасибо за стрим!'];

	var SERVICES = ['twitch', 'twitch', 'twitch', 'youtube', 'youtube', 'vkplay', 'vkplay', 'kick', 'telegram', 'vk', 'trovo', 'rutube', 'goodgame'];
	var BADGES = ['mod', 'sub', 'vip', 'prime'];

	var guid = 0;
	function nextGUID() {
		return 'demo-' + Date.now().toString(36) + '-' + (++guid);
	}

	function makeAvatar(colorIdx) {
		var bg = AVATAR_COLORS[colorIdx % AVATAR_COLORS.length];
		var initials = USERS[colorIdx % USERS.length].name.slice(0, 2).toUpperCase();
		return svgURI(
			'<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64">' +
			'<rect width="64" height="64" rx="10" fill="' + bg + '"/>' +
			'<circle cx="32" cy="24" r="11" fill="rgba(255,255,255,.85)"/>' +
			'<path d="M12 58 c2-14 10-20 20-20 s18 6 20 20 z" fill="rgba(255,255,255,.85)"/>' +
			'</svg>');
	}

	function makeBadge(kind) {
		var map = {
			mod: { bg: '#00AD03', glyph: '⚔' },
			sub: { bg: '#9146FF', glyph: '★' },
			vip: { bg: '#E005B9', glyph: '💎' },
			prime: { bg: '#00A3E0', glyph: '👑' },
		};
		var b = map[kind] || map.sub;
		return svgURI(
			'<svg xmlns="http://www.w3.org/2000/svg" width="36" height="36">' +
			'<rect width="36" height="36" rx="8" fill="' + b.bg + '"/>' +
			'<text x="18" y="25" font-size="19" text-anchor="middle" fill="#fff">' + b.glyph + '</text>' +
			'</svg>');
	}

	var Demo = {
		paused: false,
		rate: 1,
		timer: null,
		started: false,

		attach: function (rootVm) {
			vm = rootVm;
			this.vm = rootVm; // для отладки и тестов
			this.start();
		},

		start: function () {
			if (this.started) return;
			this.started = true;
			var self = this;
			// Начальная пачка сообщений
			[0, 1, 2, 3].forEach(function (i) {
				setTimeout(function () { self.pushRandom(); }, 350 + i * 550);
			});
			this.schedule();
		},

		schedule: function () {
			var self = this;
			clearTimeout(this.timer);
			this.timer = setTimeout(function () {
				if (!self.paused) self.pushRandom();
				self.schedule();
			}, (2600 + Math.random() * 2800) / (this.rate || 1));
		},

		pushRandom: function () {
			var r = Math.random();
			if (r < 0.07) this.trigger('live');
			else if (r < 0.15) this.trigger('donation');
			else if (r < 0.21) this.trigger('command');
			else this.pushMessage(this.makeChatMessage());
			// Иногда "удаляем" случайное сообщение
			if (!window.__previewNoDeletion && Math.random() < 0.18) this.simulateDeletion(); // флаг ставит screenshots.js
		},

		makeChatMessage: function () {
			var idx = Math.floor(Math.random() * USERS.length);
			var u = USERS[idx];
			var badges = [];
			if (Math.random() < 0.45) badges.push({ Image: { Default: makeBadge(BADGES[Math.floor(Math.random() * BADGES.length)]) } });
			var msg = {
				GUID: nextGUID(),
				Time: new Date().toISOString(),
				Service: SERVICES[Math.floor(Math.random() * SERVICES.length)],
				Avatar: { Default: makeAvatar(idx) },
				badges: badges,
				UserName: u.name,
				Color: u.color,
				Roles: [],
				Reply: false,
				Meta: { Highlighted: Math.random() < 0.08, FirstMessage: Math.random() < 0.05, Me: Math.random() < 0.04 },
				isDeleted: false,
				Text: TEXTS[Math.floor(Math.random() * TEXTS.length)],
			};
			var rr = Math.random(), acc = 0;
			for (var ri = 0; ri < ROLES.length; ri++) {
				acc += ROLES[ri].p;
				if (rr < acc) { msg.Roles = ROLES[ri].roles.slice(); break; }
			}
			// «Reply» в API — сообщение обращается к владельцу канала
			if (Math.random() < 0.1) {
				msg.Reply = true;
				msg.Text = MENTIONS[Math.floor(Math.random() * MENTIONS.length)];
				delete msg.FormattedText;
			}
			if (Math.random() < 0.25) {
				msg.FormattedText = makeEmoteText();
				msg.Text = msg.FormattedText.replace(/<[^>]*>/g, '').trim() || ':emote:';
			}
			return msg;
		},

		pushMessage: function (m) {
			queuedAction = { Type: m.type === 'Live' ? 'Live' : (m.Donation ? 'Donation' : 'Message') };
			if (m.Amount != null) queuedAction.Amount = m.Amount;
			var t = R();
			t.Messages.push(m);
			// Ограничение количества
			var cap = Math.max(1, Number(t.MaxMessages) || 8);
			while (t.Messages.length > cap)
				t.Messages.shift();
			// Скрытие по таймеру
			var hide = Number(t.HideMessages) || 0;
			if (hide > 0) {
				setTimeout(function () {
					var arr = R().Messages;
					var i = arr.indexOf(m);
					if (i !== -1) arr.splice(i, 1);
				}, hide * 1000);
			}
			// Уведомляем обёртку GetAction в теме (как это делает реальный widget.js)
			try { window.GetAction(); } catch (e) {}
		},

		simulateDeletion: function () {
			var visible = R().Messages.filter(function (m) { return !m.type && !m.isDeleted; });
			if (!visible.length) return;
			var m = visible[Math.floor(Math.random() * visible.length)];
			setTimeout(function () { m.isDeleted = true; }, 1200 + Math.random() * 2500);
		},

		trigger: function (kind, liveType) {
			if (kind === 'donation') {
				var donAmt = 50 * (1 + Math.floor(Math.random() * 20));
				var idx = Math.floor(Math.random() * USERS.length);
				this.pushMessage({
					GUID: nextGUID(),
					Time: new Date().toISOString(),
					Service: SERVICES[Math.floor(Math.random() * SERVICES.length)],
					Avatar: { Default: makeAvatar(idx) },
					badges: [],
					UserName: USERS[idx].name,
					Color: USERS[idx].color,
					Reply: false,
					Meta: { Highlighted: true },
					isDeleted: false,
					Donation: true,
					Amount: donAmt,
					Text: '💰 Донат ' + donAmt + '₽ — ' + TEXTS[Math.floor(Math.random() * TEXTS.length)],
				});
			} else if (kind === 'command') {
				// зритель пишет !команду, через секунду отвечает бот
				var c = COMMANDS[Math.floor(Math.random() * COMMANDS.length)];
				var cm = this.makeChatMessage();
				cm.Text = c.cmd; cm.FormattedText = null; cm.Reply = false; cm.Meta.Highlighted = false;
				this.pushMessage(cm);
				var self2 = this;
				setTimeout(function () {
					self2.pushMessage({
						GUID: nextGUID(),
						Time: new Date().toISOString(),
						Service: 'twitch',
						Avatar: { Default: '' },
						badges: [],
						Roles: ['Moderator'],
						UserName: 'Nightbot',
						Meta: { Login: 'nightbot', Highlighted: false },
						Color: '#8E8E9A',
						Reply: false,
						isDeleted: false,
						Text: c.reply,
					});
				}, 900 / (self2.rate || 1));
			} else if (kind === 'special') {
				// особые сообщения по очереди: объявление, /me, новичок, смайлы, эмодзи
				var sm = this.makeChatMessage();
				sm.Reply = false; sm.Meta = { Highlighted: false }; delete sm.FormattedText;
				var step = (this.specialStep = ((this.specialStep || 0) + 1) % 5);
				if (step === 1) { sm.Meta.Announcement = true; sm.Roles = ['Moderator']; sm.Text = 'Розыгрыш в 20:00 — пишите !участвую'; }
				else if (step === 2) { sm.Meta.Me = true; sm.Text = 'машет всем рукой'; }
				else if (step === 3) { sm.Meta.FirstMessage = true; sm.Roles = []; sm.Text = 'Привет! Я тут впервые'; }
				else if (step === 4) { sm.FormattedText = makeEmote(0) + ' ' + makeEmote(1) + ' ' + makeEmote(2); sm.Text = ':emote: :emote: :emote:'; }
				else { sm.Text = '\uD83D\uDD25\uD83D\uDD25\uD83D\uDD25'; }
				this.pushMessage(sm);
			} else if (kind === 'live') {
				// Demo.trigger('live', 'Raid') — событие конкретного типа
				var pool = LIVE_EVENTS.filter(function (e) { return !liveType || e.LiveType === liveType; });
				var ev = pool.length ? pool[Math.floor(Math.random() * pool.length)] : { LiveType: liveType, EventText: liveType };
				this.pushMessage({
					GUID: nextGUID(),
					Time: new Date().toISOString(),
					type: 'Live',
					LiveType: ev.LiveType,
					isDeleted: false,
					EventText: ev.EventText,
					Text: '',
				});
			}
		},
	};

	// Для отладки/тестов
	window.Demo = Demo;
})();
