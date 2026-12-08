(function () {
	var defaultGetAction = GetAction;
	var vmRef = null; // корневой компонент (заполняется в mounted)
	var flashTimer = null;

	GetAction = function () {
		var data = defaultGetAction.apply(this, arguments);

		if (!HasSettings)
			return;

		if (typeof ThemeFX !== 'undefined')
			ThemeFX.action(data);

		if (data && data.Type === 'Donation' && vmRef)
			onDonation(vmRef);
		if (data && data.Type === 'Live' && vmRef)
			onLive(vmRef);
	}

	/* Короткая «вспышка» темы при донате: FlashOn на FlashMs мс, FlashKey перезапускает анимацию */
	function flash(vm, ms) {
		vm.FlashKey++;
		vm.FlashOn = true;
		clearTimeout(flashTimer);
		flashTimer = setTimeout(function () { vm.FlashOn = false; }, ms || 2000);
	}

	/* Имя последнего донатера (последнее выделенное сообщение) */
	function lastDonor(vm) {
		var m = vm.Messages || [];
		for (var i = m.length - 1; i >= 0; i--) {
			if (m[i] && !m[i].type && m[i].Meta && m[i].Meta.Highlighted) return m[i].UserName || '';
		}
		return '';
	}

	function hexToRgba(hex, alpha) {
		hex = String(hex || '#000000').replace('#', '');
		if (hex.length === 3)
			hex = hex[0] + hex[0] + hex[1] + hex[1] + hex[2] + hex[2];
		var r = parseInt(hex.slice(0, 2), 16) || 0;
		var g = parseInt(hex.slice(2, 4), 16) || 0;
		var b = parseInt(hex.slice(4, 6), 16) || 0;
		return 'rgba(' + r + ', ' + g + ', ' + b + ', ' + alpha + ')';
	}

	/* Детерминированный «случайный» генератор для декораций (стабилен между перерисовками) */
	function seeded(n) {
		var x = Math.sin(n * 12.9898 + 78.233) * 43758.5453;
		return x - Math.floor(x);
	}

	/* Хеш строки (для привязки значков/цветов к нику) */
	function hashString(s) {
		s = String(s || '?');
		var h = 5381;
		for (var i = 0; i < s.length; i++)
			h = ((h << 5) + h + s.charCodeAt(i)) >>> 0;
		return h;
	}

	function clamp(v, def, min, max) {
		v = Number(v);
		if (v !== v) v = def;
		return Math.max(min, Math.min(max, v));
	}

	/* Строка для CSS content: "текст" (кавычки и обратные слэши экранированы) */
	function cssString(s) {
		return '"' + String(s == null ? '' : s).replace(/\\/g, '\\\\').replace(/"/g, '\\"').replace(/[\r\n]+/g, ' ') + '"';
	}

	var FONTS = {
		rubik: "'Rubik', sans-serif",
		jost: "'Jost', sans-serif",
		exo2: "'Exo 2', sans-serif",
		oswald: "'Oswald', sans-serif",
		russo: "'Russo One', sans-serif",
		pixel: "'Pixelify Sans', monospace",
		mono: "'JetBrains Mono', monospace",
		lora: "'Lora', serif",
		yeseva: "'Yeseva One', serif",
		caveat: "'Caveat', cursive",
		onest: "'Onest', sans-serif",
		comfortaa: "'Comfortaa', sans-serif",
		unbounded: "'Unbounded', sans-serif",
		tektur: "'Tektur', sans-serif",
		press: "'Press Start 2P', monospace",
		ruslan: "'Ruslan Display', serif",
		neucha: "'Neucha', cursive",
		marck: "'Marck Script', cursive"
	};
	var OPTS = {
		card: ['solid', 'glass', 'outline', 'bubble', 'sticker', 'line', 'none'],
		fill: ['flat', 'gradient', 'duo'],
		pat: ['none', 'dots', 'grid', 'stripes', 'waves', 'checker', 'cross', 'zigzag', 'confetti', 'ruled'],
		bd: ['none', 'shade', 'vignette', 'glow', 'solid'],
		name: ['plain', 'pill', 'underline'],
		np: ['inline', 'above'],
		don: ['glow', 'rainbow', 'gold', 'pulse', 'neon', 'plain'],
		bp: ['top', 'center', 'chat']
	};
	var DEF = { card: 'solid', fill: 'gradient', pat: 'none', bd: 'none', name: 'plain', np: 'inline', don: 'glow', bp: 'top' };

	/* Свой шрифт с ПК: только безопасные символы, запасной — выбранный из набора */
	function fontStack(own, base) {
		own = String(own || '').replace(/[^0-9A-Za-zА-Яа-яЁё _.\-]/g, '').trim().slice(0, 60);
		return own ? "'" + own + "', " + base : base;
	}

	/* Тёмный или светлый текст поверх цвета (по яркости) */
	function onColor(hex) {
		hex = String(hex || '').replace('#', '');
		if (hex.length === 3) hex = hex[0] + hex[0] + hex[1] + hex[1] + hex[2] + hex[2];
		if (!/^[0-9a-fA-F]{6}/.test(hex)) return '#FFFFFF';
		var r = parseInt(hex.slice(0, 2), 16), g = parseInt(hex.slice(2, 4), 16), b = parseInt(hex.slice(4, 6), 16);
		return (r * 0.299 + g * 0.587 + b * 0.114) > 150 ? '#14121C' : '#FFFFFF';
	}

	function onDonation(vm) {
		vm.$nextTick(function () { vm.CuDonor = lastDonor(vm); });
		if (vm.DonationBanner !== false) flash(vm, 3800);
	}

	function onLive(vm) {
	}

	app.mixin({
		data: function () {
			return { FlashOn: false, FlashKey: 0, CuDonor: '' };
		},
		computed: {
			/* Сообщения чата без служебных событий */
			ChatMessages: function () {
				return this.Messages.filter(function (m) { return !m.type; });
			},
			/* События Live (подписки и т.п.), если включен показ */
			LiveEvents: function () {
				if (!this.ShowLive) return [];
				return this.Messages.filter(function (m) { return m.type === 'Live'; });
			},
			MessagesClass: function () {
				return {
					'fx-glitch': this.GlitchDonations !== false,
				};
			},
			TextStyle: function () {
				var style = { fontSize: this.TextSize / 16 + 'em' };
				if (this.Font)
					style.fontFamily = this.Font;

				/* Тень текста (настройка TextShadow) */
				var sc = this.TextShadowColor || '#000000';
				var shadow = 'none';
				switch (this.TextShadow) {
					case 'soft':
						shadow = '0 2px 6px ' + sc;
						break;
					case 'hard':
						shadow = '2px 2px 0 ' + sc;
						break;
					case 'glow':
						shadow = '0 0 6px ' + sc + ', 0 0 14px ' + sc;
						break;
					case 'outline':
						shadow = '1px 0 0 ' + sc + ', -1px 0 0 ' + sc + ', 0 1px 0 ' + sc + ', 0 -1px 0 ' + sc +
							', 1px 1px 0 ' + sc + ', -1px -1px 0 ' + sc + ', 1px -1px 0 ' + sc + ', -1px 1px 0 ' + sc;
						break;
				}
				style.textShadow = shadow;

				/* Насыщенность шрифта и межбуквенный интервал */
				if (this.FontWeight === 'bold')
					style.fontWeight = '700';
				else if (this.FontWeight === 'normal')
					style.fontWeight = '400';
				if (Number(this.LetterSpacing))
					style.letterSpacing = (Number(this.LetterSpacing) / 16) + 'em';

				/* Длительность анимаций animate.css */
				style['--animate-duration'] = ((Number(this.AnimationSpeed) || 800) / 1000) + 's';

				/* Геометрия и цвета (см. manifest.json) */
				style['--radius'] = (Number(this.BorderRadius) || 0) + 'px';
				style['--borderw'] = (Number(this.BorderWidth) || 0) + 'px';
				style['--maxw'] = (Number(this.MaxWidth) || 100) + '%';
				style['--msgw'] = Number(this.MaxWidth) === 100 ? '100%' : 'auto';
				style['--pad'] = (Number(this.Padding) || 0) + 'px';
				style['--accent'] = this.AccentColor || '#7C5CFF';
				style['--accent-weak'] = hexToRgba(this.AccentColor || '#7C5CFF', 0.5);
				style['--bg'] = hexToRgba(this.BackgroundColor || '#000000', (Number(this.BackgroundOpacity) || 0) / 100);
				style['--bgc'] = style['--bg'];
				style['--avsize'] = ((Number(this.AvatarSize) || 100) / 100) + 'em';
				var shape = this.AvatarShape || 'round';
				style['--avradius'] = shape === 'round' ? '50%' : (shape === 'rounded' ? '25%' : '0%');

				style['--font'] = fontStack(this.CustomFont, FONTS[this.FontFace] || FONTS.rubik);
				style['--name-font'] = FONTS[this.NameFont] || null;
				style['--accent-soft'] = hexToRgba(this.AccentColor || '#7C5CFF', 0.26);
				style['--accent-line'] = hexToRgba(this.AccentColor || '#7C5CFF', 0.22);
				style['--on-accent'] = onColor(this.AccentColor || '#7C5CFF');
				style['--card-solid'] = this.BackgroundColor || '#15131F';

				return style;
			},
		},
		methods: {
			MessageTime: function (m) {
				var t = null;
				if (m.Time) {
					t = (m.Time instanceof Date) ? m.Time : new Date(m.Time);
				} else if (!m._seenAt) {
					m._seenAt = new Date();
					t = m._seenAt;
				} else {
					t = m._seenAt;
				}
				if (!t || isNaN(t.getTime()))
					return '';
				var h = t.getHours(), mm = t.getMinutes();
				return (h < 10 ? '0' : '') + h + ':' + (mm < 10 ? '0' : '') + mm;
			},
			NameStyle: function (m) {
				/* Автоцвет по хешу имени (детерминированный) */
				if (this.AutoNameColor)
					return { color: (typeof ThemeFX !== 'undefined') ? ThemeFX.HashColor(m.UserName) : this.ColorUserName };
				if (this.UseColorUserName)
					return { color: m.Color == undefined ? this.ColorUserName : m.Color };
				return { color: this.ColorUserName };
			},
			CuNameStyle: function (m) {
				var st = this.NameStyle(m);
				if (this.NameLook === 'pill') {
					var c = st.color || this.ColorUserName || '#FFFFFF';
					return { background: c, color: /^#/.test(c) ? onColor(c) : '#FFFFFF' };
				}
				return st;
			},
		},
		mounted: function () {
			/* глобальный mixin срабатывает и во вложенных компонентах (transition-group) — нужен только корень */
			if (this.$parent) return;
			vmRef = this;
			if (typeof ThemeFX !== 'undefined')
				ThemeFX.init(this);
			var self = this;
			var pick = function (kind, v) { return OPTS[kind].indexOf(v) >= 0 ? v : DEF[kind]; };
			var apply = function () {
				var cl = document.documentElement.classList;
				var cur = { card: pick('card', self.CardStyle), fill: pick('fill', self.CardFill), pat: pick('pat', self.CardPattern),
					bd: pick('bd', self.ChatBackdrop),
					name: pick('name', self.NameLook), np: pick('np', self.NamePosition), don: pick('don', self.DonationStyle),
					bp: pick('bp', self.DonationBannerPosition) };
				Object.keys(OPTS).forEach(function (kind) {
					OPTS[kind].forEach(function (v) { cl.toggle('cu-' + kind + '-' + v, cur[kind] === v); });
				});
				// фон за чатом рисуется на body — ему нужны цвета темы
				var rs = document.documentElement.style;
				rs.setProperty('--cu-bd', self.BackgroundColor || '#15131F');
				rs.setProperty('--cu-bd-accent', hexToRgba(self.AccentColor || '#7C5CFF', 0.45));
			};
			apply();
			this.$watch(function () {
				return [self.CardStyle, self.CardFill, self.CardPattern, self.NameLook, self.NamePosition,
					self.DonationStyle, self.DonationBannerPosition, self.ChatBackdrop, self.BackgroundColor, self.AccentColor].join('|');
			}, apply);
		},
	});
})();
