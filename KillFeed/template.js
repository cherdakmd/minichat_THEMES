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

	var STREAK = ['ДОНАТ!', 'ДВОЙНОЙ ДОНАТ!', 'ТРОЙНОЙ ДОНАТ!', 'МЕГА-ДОНАТ!', 'УЛЬТРА-ДОНАТ!', 'НЕУДЕРЖИМ!'];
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

	function onDonation(vm) {
		vm.Streak = Math.min(STREAK.length - 1, vm.Streak + 1);
		clearTimeout(streakTimer);
		streakTimer = setTimeout(function () { vm.Streak = -1; }, 30000);
		vm.DonorName = lastDonor(vm);
		/* донат — полный магазин */
		vm.Ammo = vm.MagCap;
		vm.Reloading = false;
		if (vm.StreakBanner !== false) flash(vm, 2400);
	}

	function onLive(vm) {
	}

	app.mixin({
		data: function () {
			return { FlashOn: false, FlashKey: 0, Streak: -1, DonorName: '', Ammo: 30, Reloading: false, Dots: [] };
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
					'kf-teams': this.TeamColors !== false,
					'kf-weapons': this.WeaponIcons !== false,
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
				style['--accent'] = this.AccentColor || '#FF3B3B';
				style['--accent-weak'] = hexToRgba(this.AccentColor || '#FF3B3B', 0.5);
				style['--bg'] = hexToRgba(this.BackgroundColor || '#000000', (Number(this.BackgroundOpacity) || 0) / 100);
				style['--bgc'] = style['--bg'];
				style['--avsize'] = ((Number(this.AvatarSize) || 100) / 100) + 'em';
				var shape = this.AvatarShape || 'round';
				style['--avradius'] = shape === 'round' ? '50%' : (shape === 'rounded' ? '25%' : '0%');

				return style;
			},
			MagCap: function () {
				return clamp(this.MagSize, 30, 5, 100);
			},
			StreakText: function () {
				return STREAK[Math.max(0, this.Streak)];
			},
			RadarDots: function () {
				return this.Dots;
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
				dots.push({ n: name, k: val, x: 12 + (h % 76), y: 12 + ((h >> 7) % 76), team: h % 2 ? 'b' : 'o' });
				self.Dots = dots.slice(-8);
			});
			this.$nextTick(function () { tagMessages(self); });
		},
	});
})();
