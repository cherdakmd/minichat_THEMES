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

		/* Морозная вспышка по углам экрана при донате */
		if (data && data.Type === 'Donation' && vmRef && vmRef.FrostFlash !== false) {
			vmRef.FlashKey++;
			vmRef.FlashOn = true;
			clearTimeout(flashTimer);
			flashTimer = setTimeout(function () { vmRef.FlashOn = false; }, 2000);
		}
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

	app.mixin({
		data: function () {
			return { FlashOn: false, FlashKey: 0 };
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
					'wi-caps': this.SnowCaps !== false,
					'wi-icicles': this.Icicles !== false,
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
				style['--accent'] = this.AccentColor || '#8FD3FF';
				style['--accent-weak'] = hexToRgba(this.AccentColor || '#8FD3FF', 0.5);
				style['--bg'] = hexToRgba(this.BackgroundColor || '#000000', (Number(this.BackgroundOpacity) || 0) / 100);
				style['--bgc'] = style['--bg'];
				style['--avsize'] = ((Number(this.AvatarSize) || 100) / 100) + 'em';
				var shape = this.AvatarShape || 'round';
				style['--avradius'] = shape === 'round' ? '50%' : (shape === 'rounded' ? '25%' : '0%');
				return style;
			},
			/* Снежинок: 1..10 → 9..90 */
			FlakeCount: function () {
				return Math.max(1, Math.min(10, Number(this.SnowfallAmount) || 5)) * 9;
			},
			/* Ветер: общий снос снежинок за время падения (в vw) */
			SnowStyle: function () {
				var power = Math.max(0, Math.min(10, Number(this.WindStrength) || 0));
				var dir = this.WindDirection === 'left' ? -1 : 1;
				return { '--wind': (dir * power * 4.5) + 'vw' };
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
			/* Три слоя глубины: дальний (мелкий, размытый), средний и ближний (кристаллы) */
			FlakeClass: function (n) {
				var r = seeded(n * 2.3);
				return r < 0.45 ? 'far' : (r < 0.85 ? 'mid' : 'near');
			},
			FlakeStyle: function (n) {
				var layer = this.FlakeClass(n);
				var size, dur;
				if (layer === 'far') { size = 2 + seeded(n * 1.7) * 3; dur = 15 + seeded(n * 5.3) * 8; }
				else if (layer === 'mid') { size = 4 + seeded(n * 1.7) * 4; dur = 10 + seeded(n * 5.3) * 5; }
				else { size = 12 + seeded(n * 1.7) * 10; dur = 8 + seeded(n * 5.3) * 4; }
				/* при ветре снежинки стартуют и с наветренной стороны */
				var power = Math.max(0, Math.min(10, Number(this.WindStrength) || 0));
				var spread = power * 4.5;
				var from = this.WindDirection === 'left' ? 0 : -spread;
				return {
					left: (from + seeded(n * 3.7) * (100 + spread)).toFixed(2) + '%',
					width: size.toFixed(1) + 'px',
					height: size.toFixed(1) + 'px',
					'--sway': (8 + seeded(n * 9.1) * 26).toFixed(0) + 'px',
					animationDuration: dur.toFixed(2) + 's',
					animationDelay: (-seeded(n * 7.9) * dur).toFixed(2) + 's',
				};
			},
		},
		mounted: function () {
			vmRef = this;
			if (typeof ThemeFX !== 'undefined')
				ThemeFX.init(this);
		},
	});
})();
