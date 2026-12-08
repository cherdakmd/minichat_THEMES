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

	var audioCtx = null;

	/* «Бип» печати: короткий квадратный тон через WebAudio */
	function blip(vm) {
		if (vm.TypeSound !== true || vm.EnableSound !== true) return;
		try {
			var AC = window.AudioContext || window.webkitAudioContext;
			if (!AC) return;
			audioCtx = audioCtx || new AC();
			var t = audioCtx.currentTime;
			var osc = audioCtx.createOscillator();
			var gain = audioCtx.createGain();
			osc.type = 'square';
			osc.frequency.value = 520 + Math.random() * 60;
			gain.gain.setValueAtTime(clamp(vm.SoundVolume, 50, 0, 100) / 100 * 0.06, t);
			gain.gain.exponentialRampToValueAtTime(0.0001, t + 0.045);
			osc.connect(gain);
			gain.connect(audioCtx.destination);
			osc.start(t);
			osc.stop(t + 0.05);
		} catch (e) {}
	}

	/* Печатная машинка: каждая буква — <span>, видимость включается по таймеру.
	   Место под текст занято сразу (visibility: hidden), окно не «прыгает». */
	function typewrite(vm, el) {
		if (el.__rpDone) return;
		el.__rpDone = true;
		var shake = vm.ShakeDonations !== false && el.classList.contains('highlighted');
		if (vm.Typewriter === false && !shake) return;
		var units = [];
		var walk = function (node) {
			var kids = Array.prototype.slice.call(node.childNodes);
			for (var i = 0; i < kids.length; i++) {
				var k = kids[i];
				if (k.nodeType === 3) {
					var txt = k.nodeValue;
					if (!txt) continue;
					var frag = document.createDocumentFragment();
					// слова — в неразрывных обёртках, чтобы перенос был только между словами
					var parts = txt.split(/(\s+)/);
					for (var w = 0; w < parts.length; w++) {
						var part = parts[w];
						if (!part) continue;
						var space = /^\s+$/.test(part);
						var box = frag;
						if (!space) {
							box = document.createElement('span');
							box.className = 'rp-w';
							frag.appendChild(box);
						}
						for (var j = 0; j < part.length; j++) {
							var ch = part.charAt(j);
							// суррогатные пары (эмодзи) — одной буквой
							if (/[\uD800-\uDBFF]/.test(ch) && j + 1 < part.length) ch += part.charAt(++j);
							var s = document.createElement('span');
							s.className = 'rp-c';
							s.textContent = ch;
							if (shake && !space) {
								s.className += ' rp-shake';
								s.style.animationDelay = (-Math.random()).toFixed(2) + 's';
							}
							box.appendChild(s);
							units.push(s);
						}
					}
					node.replaceChild(frag, k);
				} else if (k.nodeType === 1) {
					if (k.tagName === 'IMG' || k.tagName === 'PICTURE' || k.tagName === 'SVG') units.push(k);
					else walk(k);
				}
			}
		};
		walk(el);
		if (vm.Typewriter === false || !units.length) return;
		for (var i = 0; i < units.length; i++) units[i].classList.add('rp-hid');
		var idx = 0;
		var step = 1000 / clamp(vm.TypeSpeed, 30, 5, 120);
		var timer = setInterval(function () {
			if (!el.isConnected || idx >= units.length) {
				clearInterval(timer);
				return;
			}
			var u = units[idx++];
			u.classList.remove('rp-hid');
			if (idx % 2 === 1 && u.textContent && u.textContent.trim()) blip(vm);
		}, step);
	}

	function onDonation(vm) {
		if (vm.EncounterFlash !== false) flash(vm, 1300);
		vm.Hp = vm.HpMax;
		vm.HealKey++;
	}

	function onLive(vm) {

	}

	app.mixin({
		data: function () {
			return { FlashOn: false, FlashKey: 0, Hp: 20, HpMax: 20, HealKey: 0, ChatCount: 0 };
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
					'rp-star': this.Asterisk !== false,
					'rp-portrait': this.BigPortrait !== false,
					'rp-soul': this.ShowSoul !== false,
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
				style['--accent'] = this.AccentColor || '#FFE14D';
				style['--accent-weak'] = hexToRgba(this.AccentColor || '#FFE14D', 0.5);
				style['--bg'] = hexToRgba(this.BackgroundColor || '#000000', (Number(this.BackgroundOpacity) || 0) / 100);
				style['--bgc'] = style['--bg'];
				style['--avsize'] = ((Number(this.AvatarSize) || 100) / 100) + 'em';
				var shape = this.AvatarShape || 'round';
				style['--avradius'] = shape === 'round' ? '50%' : (shape === 'rounded' ? '25%' : '0%');

				return style;
			},
			/* LV растёт каждые 10 сообщений чата (до 20, как в классике) */
			Level: function () {
				return Math.min(20, 1 + Math.floor(this.ChatCount / 10));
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
			/* уже показанные при загрузке сообщения не печатаем заново */
			Array.prototype.forEach.call(document.querySelectorAll('.text-message'), function (el) { el.__rpDone = true; });
			this.$watch(function () {
				var m = self.Messages;
				for (var i = m.length - 1; i >= 0; i--) if (!m[i].type) return String(m[i].GUID);
				return '';
			}, function (val, old) {
				if (!val || val === old) return;
				self.ChatCount++;
				self.$nextTick(function () {
					var list = document.querySelectorAll('.messages .text-message');
					for (var i = 0; i < list.length; i++) typewrite(self, list[i]);
				});
			});
			/* без донатов HP понемногу тает: −1 в минуту, донат лечит до полного */
			setInterval(function () { if (self.Hp > 1) self.Hp--; }, 60000);
		},
	});
})();
