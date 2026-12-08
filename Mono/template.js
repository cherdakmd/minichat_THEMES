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

	var PAL = ['mono', 'gruvbox', 'solarized', 'phosphor', 'light'];
	var FMT = ['irc', 'shell', 'log'];

	function tagMessages() {
		var list = document.querySelectorAll('.messages .display_message');
		for (var i = 0; i < list.length; i++) {
			var el = list[i];
			if (el.__mo) continue;
			el.__mo = true;
			var nameEl = el.querySelector('.username');
			el.classList.add('mo-c' + (hashString(nameEl ? nameEl.textContent : '') % 8));
		}
	}

	function onDonation(vm) {
		if (vm.VisualBell !== false) flash(vm, 420);
	}

	function onLive(vm) {
	}

	app.mixin({
		data: function () {
			return { FlashOn: false, FlashKey: 0, Now: '' };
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
					'mo-nicks': this.NickColors !== false,
					'mo-lines': this.LineNumbers === true,
					'mo-noav': this.ShowAvatars === false,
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
				style['--accent'] = this.AccentColor || '#FABD2F';
				style['--accent-weak'] = hexToRgba(this.AccentColor || '#FABD2F', 0.5);
				style['--bg'] = hexToRgba(this.BackgroundColor || '#000000', (Number(this.BackgroundOpacity) || 0) / 100);
				style['--bgc'] = style['--bg'];
				style['--avsize'] = ((Number(this.AvatarSize) || 100) / 100) + 'em';
				var shape = this.AvatarShape || 'round';
				style['--avradius'] = shape === 'round' ? '50%' : (shape === 'rounded' ? '25%' : '0%');

				return style;
			},
			PromptText: function () {
				var f = this.LineFormat;
				if (f === 'shell') return 'стример@чат:~$ ';
				if (f === 'log') return '>>> ';
				return '[' + (this.Now || '') + '] > ';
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
		},
		mounted: function () {
			/* глобальный mixin срабатывает и во вложенных компонентах (transition-group) — нужен только корень */
			if (this.$parent) return;
			vmRef = this;
			if (typeof ThemeFX !== 'undefined')
				ThemeFX.init(this);
			var self = this;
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
			this.$nextTick(tagMessages);
		},
	});
})();
