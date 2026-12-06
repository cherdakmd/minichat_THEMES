(function () {
	var defaultGetAction = GetAction;

	GetAction = function () {
		var data = defaultGetAction.apply(this, arguments);

		if (!HasSettings)
			return;

		if (typeof ThemeFX !== 'undefined')
			ThemeFX.action(data);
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

	/* 4 оттенка экрана: [фон, светлый, тёмный, текст] */
	var PALETTES = {
		dmg: ['#9BBC0F', '#8BAC0F', '#306230', '#0F380F'],
		pocket: ['#E3DED2', '#A89F94', '#6B665F', '#24231F'],
		light: ['#00C28B', '#00A374', '#00694A', '#003B2A'],
		virtual: ['#0A0000', '#4A0000', '#B30000', '#FF2A2A'],
	};

	app.mixin({
		data: function () {
			return {};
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
					'gb-grid': this.ShowPixelGrid !== false,
					'gb-arrow': this.ShowDialogArrow !== false,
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
				style['--accent'] = this.AccentColor || '#306230';
				style['--accent-weak'] = hexToRgba(this.AccentColor || '#306230', 0.5);
				style['--bg'] = hexToRgba(this.BackgroundColor || '#000000', (Number(this.BackgroundOpacity) || 0) / 100);
				style['--bgc'] = style['--bg'];
				style['--avsize'] = ((Number(this.AvatarSize) || 100) / 100) + 'em';
				var shape = this.AvatarShape || 'square';
				style['--avradius'] = shape === 'round' ? '50%' : (shape === 'rounded' ? '25%' : '0%');
				var pv = this.PaletteVars;
				for (var key in pv)
					style[key] = pv[key];
				style['--bg'] = hexToRgba(this.PaletteColors[0], (Number(this.BackgroundOpacity) || 0) / 100);
				style['--bgc'] = style['--bg'];
				return style;
			},
			PaletteColors: function () {
				var p = PALETTES[this.Palette || 'dmg'];
				if (p)
					return p;
				/* Своя палитра: из стандартных настроек цвета */
				return [this.BackgroundColor || '#9BBC0F', this.BackgroundColor || '#8BAC0F',
					this.AccentColor || '#306230', this.Color || '#0F380F'];
			},
			PaletteVars: function () {
				var c = this.PaletteColors;
				return { '--gb0': c[0], '--gb1': c[1], '--gb2': c[2], '--gb3': c[3] };
			},
			PaletteText: function () {
				return this.Palette === 'custom' ? (this.Color || '#0F380F') : this.PaletteColors[3];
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
				return { color: this.Palette === 'custom' ? this.ColorUserName : this.PaletteColors[2] };
			},
		},
		mounted: function () {
			if (typeof ThemeFX !== 'undefined')
				ThemeFX.init(this);
		},
	});
})();
