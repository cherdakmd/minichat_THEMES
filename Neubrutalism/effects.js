/* ============================================================
   ThemeFX v1.11 — общая библиотека эффектов тем Minichat
   Конфетти, глитч, ЗВУКОВЫЕ СХЕМЫ (WebAudio, без файлов),
   погода на фоне: снег / звёзды / метеоры / летучие мыши /
   фейерверки, авто-цвет ника по хешу имени,
   РЕЖИМЫ РАСКЛАДКИ (Layout): обычная / вертикальная (Shorts,
   TikTok) / лента в одну строку / компактная,
   ОГРАНИЧЕНИЕ FPS и ЛЁГКИЙ РЕЖИМ для слабых ПК,
   ПОДСКАЗКИ В ТИШИНЕ («чат пуст — напишите!»),
   ТИП LIVE-СОБЫТИЯ: значок и цвет (фоллов, подписка, подарок, рейд…),
   РОЛИ И ФИЛЬТРЫ ЧАТА: значки стримера / модератора / VIP / новичка,
   подсветка обращений к стримеру, скрытие !команд и ботов,
   ЗНАЧКИ ПЛОЩАДОК: единые логотипы Twitch / YouTube / VK / Kick…,
   ЕДИНЫЕ НАСТРОЙКИ: декор темы вкл/выкл, порог эффектов доната,
   выравнивание, направление и масштаб чата; листья и дождь в декоре.
   ОСОБЫЕ СООБЩЕНИЯ И СМАЙЛЫ: объявления, /me, первое сообщение, выделения
   Minichat; крупные смайлы, лимит смайлов, скрытие стикеров.
   ПАЛИТРЫ: готовые цветовые схемы темы одной настройкой (ColorScheme).
   Подключается в index.html перед template.js:
     <link href="effects.css" rel="stylesheet">
     <script src="effects.js"></script>
   Инициализация в template.js:  ThemeFX.init(this)  (в mounted)
   Реакция на события чата:      ThemeFX.action(data)
   Все настройки читаются из свойств манифеста темы (реактивно).
   ============================================================ */
(function () {
	'use strict';

	var fx = {
		vm: null,          // реактивный прокси корневого компонента темы
		weather: null,     // движок погоды { canvas, ctx, parts, meteors, rockets, sparks }
		confetti: null,    // движок конфетти { canvas, ctx, parts, raf }
		audioCtx: null,
	};

	/* ---------- Вспомогательные ---------- */

	function makeCanvas(className, zIndex) {
		try {
			var c = document.createElement('canvas');
			c.className = className;
			c.style.zIndex = String(zIndex);
			(document.body || document.documentElement).appendChild(c);
			return c;
		} catch (e) {
			return null;
		}
	}

	function fitCanvas(c) {
		if (!c) return;
		c.width = window.innerWidth || 800;
		c.height = window.innerHeight || 600;
	}

	function rand(a, b) {
		return a + Math.random() * (b - a);
	}

	/* ---------- Авто-цвет ника (детерминированный по имени) ---------- */

	function hashColor(name) {
		var s = String(name || '?');
		var hash = 5381;
		for (var i = 0; i < s.length; i++) {
			hash = ((hash << 5) + hash + s.charCodeAt(i)) >>> 0;
		}
		// избегаем "грязных" оттенков: пропускаем зону коричневых (20..50)
		var hue = hash % 360;
		if (hue > 15 && hue < 55)
			hue = (hue + 60) % 360;
		var light = 52 + (hash % 14);
		return 'hsl(' + hue + ', 72%, ' + light + '%)';
	}

	/* ---------- Звук (WebAudio, синтез без файлов) ---------- */

	function ensureAudio() {
		if (fx.audioCtx) return fx.audioCtx;
		var AC = window.AudioContext || window.webkitAudioContext;
		if (!AC) return null;
		try {
			fx.audioCtx = new AC();
		} catch (e) {
			fx.audioCtx = null;
		}
		return fx.audioCtx;
	}

	function tone(ctx, freq, start, dur, volume, type, freqEnd) {
		var osc = ctx.createOscillator();
		var gain = ctx.createGain();
		osc.type = type || 'triangle';
		osc.frequency.setValueAtTime(freq, ctx.currentTime + start);
		if (freqEnd)
			osc.frequency.exponentialRampToValueAtTime(Math.max(30, freqEnd), ctx.currentTime + start + dur);
		gain.gain.setValueAtTime(0, ctx.currentTime + start);
		gain.gain.linearRampToValueAtTime(volume, ctx.currentTime + start + 0.012);
		gain.gain.exponentialRampToValueAtTime(0.0001, ctx.currentTime + start + dur);
		osc.connect(gain);
		gain.connect(ctx.destination);
		osc.start(ctx.currentTime + start);
		osc.stop(ctx.currentTime + start + dur + 0.05);
	}

	/* Звуковые схемы: набор мелодий для донатов и Live-событий */
	var SCHEMES = {
		classic: {
			donation: function (ctx, v) {
				// "монетка": восходящее арпеджио + блик
				tone(ctx, 880, 0, 0.14, v);
				tone(ctx, 1108, 0.08, 0.16, v);
				tone(ctx, 1318, 0.16, 0.22, v);
				tone(ctx, 1760, 0.26, 0.3, v * 0.8, 'sine');
			},
			live: function (ctx, v) {
				// фанфара события
				tone(ctx, 523, 0, 0.16, v);
				tone(ctx, 659, 0.12, 0.16, v);
				tone(ctx, 784, 0.24, 0.24, v);
				tone(ctx, 1046, 0.36, 0.34, v * 0.9);
			},
		},
		retro: {
			donation: function (ctx, v) {
				// 8-bit "extra life"
				tone(ctx, 523, 0, 0.09, v, 'square');
				tone(ctx, 523, 0.1, 0.09, v, 'square');
				tone(ctx, 784, 0.2, 0.09, v, 'square');
				tone(ctx, 1046, 0.3, 0.18, v, 'square');
				tone(ctx, 784, 0.42, 0.09, v * 0.8, 'square');
				tone(ctx, 1046, 0.5, 0.3, v, 'square');
			},
			live: function (ctx, v) {
				// level-up
				tone(ctx, 392, 0, 0.08, v, 'square');
				tone(ctx, 523, 0.09, 0.08, v, 'square');
				tone(ctx, 659, 0.18, 0.08, v, 'square');
				tone(ctx, 784, 0.27, 0.26, v, 'square');
				tone(ctx, 1046, 0.38, 0.34, v * 0.9, 'square');
			},
		},
		bubble: {
			donation: function (ctx, v) {
				// мягкие "бульки" со скольжением вниз
				tone(ctx, 620, 0, 0.16, v, 'sine', 240);
				tone(ctx, 780, 0.1, 0.16, v * 0.9, 'sine', 300);
				tone(ctx, 940, 0.2, 0.22, v * 0.8, 'sine', 360);
			},
			live: function (ctx, v) {
				tone(ctx, 520, 0, 0.2, v, 'sine', 780);
				tone(ctx, 660, 0.14, 0.2, v * 0.9, 'sine', 990);
				tone(ctx, 880, 0.28, 0.3, v * 0.8, 'sine', 1320);
			},
		},
		spooky: {
			donation: function (ctx, v) {
				// низкий зловещий свип + колокол
				tone(ctx, 220, 0, 0.5, v * 0.9, 'sawtooth', 60);
				tone(ctx, 233, 0.05, 0.5, v * 0.6, 'sawtooth', 63);
				tone(ctx, 392, 0.32, 0.9, v * 0.8, 'sine');
				tone(ctx, 196, 0.32, 0.9, v * 0.5, 'sine');
			},
			live: function (ctx, v) {
				// колокольный перезвон
				tone(ctx, 523, 0, 0.7, v * 0.7, 'sine');
				tone(ctx, 415, 0.24, 0.7, v * 0.65, 'sine');
				tone(ctx, 311, 0.48, 0.9, v * 0.6, 'sine');
			},
		},
		crystal: {
			donation: function (ctx, v) {
				// хрустальные колокольчики
				tone(ctx, 1568, 0, 0.4, v * 0.7, 'sine');
				tone(ctx, 2093, 0.1, 0.45, v * 0.55, 'sine');
				tone(ctx, 2637, 0.22, 0.5, v * 0.4, 'sine');
				tone(ctx, 3136, 0.34, 0.55, v * 0.3, 'sine');
			},
			live: function (ctx, v) {
				tone(ctx, 1046, 0, 0.35, v * 0.7, 'sine');
				tone(ctx, 1318, 0.12, 0.35, v * 0.6, 'sine');
				tone(ctx, 1568, 0.24, 0.5, v * 0.55, 'sine');
				tone(ctx, 2093, 0.38, 0.6, v * 0.45, 'sine');
			},
		},
	};

	function playSound(kind) {
		if (!fx.vm) return;
		var enabled = fx.vm.EnableSound;
		if (enabled === false || enabled === undefined || enabled === null) return;
		var ctx = ensureAudio();
		if (!ctx) return;
		if (ctx.state === 'suspended') {
			try { ctx.resume(); } catch (e) { return; }
		}
		var volume = (Number(fx.vm.SoundVolume) || 70) / 100 * 0.35;
		var scheme = SCHEMES[fx.vm.SoundScheme] || SCHEMES.classic;
		var fn = scheme[kind];
		if (fn) fn(ctx, volume);
	}

	/* ---------- Частота кадров и лёгкий режим ----------
	   MaxFPS — потолок кадров для canvas-эффектов (погода, конфетти).
	   Физика считается от реального времени (k = сколько «кадров по 60 fps»
	   прошло), поэтому при 30 или 15 fps частицы летят с той же скоростью.
	   LightMode — бесконечные CSS-анимации темы на паузе, тяжёлые фильтры
	   и размытие выключены, погода не чаще 20 fps и вдвое реже, конфетти
	   меньше, без тряски экрана. */

	function clampNum(v, def, min, max) {
		v = Number(v);
		if (v !== v) v = def;
		return Math.max(min, Math.min(max, v));
	}

	function liteOn() {
		return !!(fx.vm && fx.vm.LightMode === true);
	}

	function targetFps() {
		var v = fx.vm ? Number(fx.vm.MaxFPS) : NaN;
		if (v !== v) v = 30;            // старый манифест без настройки
		if (v <= 0) v = 0;              // 0 — без ограничения
		if (liteOn()) v = v ? Math.min(v, 20) : 20;
		return v;
	}

	function now() {
		return (window.performance && performance.now) ? performance.now() : Date.now();
	}

	/* Возвращает 0, если кадр надо пропустить, иначе k — прошедшее время
	   в «кадрах по 60 fps» (1 при 60 fps, 2 при 30 fps и т.д.) */
	function gateFrame(g, t) {
		if (typeof t !== 'number') t = now();
		if (!g.last) {
			g.last = g.then = t;
			return 1;
		}
		var fps = targetFps();
		var interval = fps > 0 ? 1000 / fps : 0;
		var elapsed = t - g.then;
		if (interval && elapsed < interval - 1) return 0;
		g.then = interval ? t - (Math.max(0, elapsed - interval) % interval) : t;
		var dt = t - g.last;
		g.last = t;
		return Math.min(Math.max(dt, 1), 100) / (1000 / 60);
	}

	/* В лёгком режиме частиц вдвое меньше */
	function amount(n) {
		return liteOn() ? Math.round(n * 0.5) : n;
	}

	/* ---------- Конфетти (canvas-частицы) ---------- */

	var CONFETTI_COLORS = ['#FF3EF0', '#00F0FF', '#FFD700', '#7CFF4F', '#FF6B35', '#B967FF', '#FFFFFF'];

	function ensureConfetti() {
		if (fx.confetti) return fx.confetti;
		var c = makeCanvas('fx-canvas fx-confetti', 9999);
		if (!c) return null;
		var ctx = null;
		try { ctx = c.getContext && c.getContext('2d'); } catch (e) { ctx = null; }
		if (!ctx) return null;
		fx.confetti = { canvas: c, ctx: ctx, parts: [], raf: 0, running: false, gate: {} };
		fitCanvas(c);
		return fx.confetti;
	}

	function confettiLoop(t) {
		var e = fx.confetti;
		if (!e) return;
		var k = gateFrame(e.gate, t);
		if (!k) {
			e.raf = requestAnimationFrame(confettiLoop);
			return;
		}
		var ctx = e.ctx;
		ctx.clearRect(0, 0, e.canvas.width, e.canvas.height);
		var alive = false;
		var drag = Math.pow(0.995, k);
		for (var i = 0; i < e.parts.length; i++) {
			var p = e.parts[i];
			if (p.life <= 0) continue;
			alive = true;
			p.life -= k;
			p.vy += 0.18 * k;      // гравитация
			p.vx *= drag;
			p.x += p.vx * k;
			p.y += p.vy * k;
			p.rot += p.vr * k;
			ctx.save();
			ctx.globalAlpha = Math.max(0, Math.min(1, p.life / 30));
			ctx.translate(p.x, p.y);
			ctx.rotate(p.rot);
			ctx.fillStyle = p.color;
			if (p.shape === 'circle') {
				ctx.beginPath();
				ctx.arc(0, 0, p.size / 2, 0, Math.PI * 2);
				ctx.fill();
			} else {
				ctx.fillRect(-p.size / 2, -p.size / 2, p.size, p.size * 0.62);
			}
			ctx.restore();
		}
		if (alive) {
			e.raf = requestAnimationFrame(confettiLoop);
		} else {
			e.parts = [];
			e.running = false;
			ctx.clearRect(0, 0, e.canvas.width, e.canvas.height);
		}
	}

	function burst(count, originX, originY) {
		var e = ensureConfetti();
		if (!e) return;
		if (!e.running) {
			e.running = true;
			e.gate = {};
			confettiLoop();
		}
		count = liteOn() ? Math.round(count * 0.4) : count;
		var w = e.canvas.width;
		var colors = CONFETTI_COLORS.slice();
		if (fx.vm && fx.vm.AccentColor)
			colors.unshift(fx.vm.AccentColor);
		for (var i = 0; i < count; i++) {
			var angle = rand(-Math.PI * 0.9, -Math.PI * 0.1); // веером вверх
			var speed = rand(4, 13);
			e.parts.push({
				x: originX != null ? originX : w / 2,
				y: originY != null ? originY : e.canvas.height * 0.28,
				vx: Math.cos(angle) * speed + rand(-2, 2),
				vy: Math.sin(angle) * speed,
				vr: rand(-0.25, 0.25),
				rot: rand(0, Math.PI),
				size: rand(6, 13),
				life: rand(45, 90),
				color: colors[Math.floor(Math.random() * colors.length)],
				shape: Math.random() < 0.3 ? 'circle' : 'rect',
			});
		}
	}

	function shakeScreen() {
		if (!fx.vm || fx.vm.ShakeOnDonation !== true || liteOn()) return;
		var target = document.body || document.documentElement;
		target.classList.remove('fx-shaking');
		void target.offsetWidth; // перезапуск анимации
		target.classList.add('fx-shaking');
		clearTimeout(fx._shakeTimer);
		fx._shakeTimer = setTimeout(function () {
			target.classList.remove('fx-shaking');
		}, 700);
	}

	function onDonation() {
		if (fx.vm && fx.vm.ShowConfetti === false) return;
		burst(90);
		// второй залп для сочности
		setTimeout(function () { burst(50); }, 180);
		shakeScreen();
	}

	/* ---------- Погода: снег / звёзды / метеоры / мыши / фейерверки ---------- */

	function ensureWeather() {
		if (fx.weather) return fx.weather;
		var c = makeCanvas('fx-canvas fx-weather', 0);
		if (!c) return null;
		var ctx = null;
		try { ctx = c.getContext && c.getContext('2d'); } catch (e) { ctx = null; }
		if (!ctx) return null;
		fx.weather = { canvas: c, ctx: ctx, parts: [], meteors: [], rockets: [], sparks: [], frame: 0, gate: {}, syncAt: 0, dirty: false };
		fitCanvas(c);
		window.addEventListener('resize', function () { fitCanvas(c); });
		return fx.weather;
	}

	function rebuildWeatherParts() {
		var e = fx.weather;
		if (!e || !fx.vm) return;
		var vm = fx.vm;
		var parts = [];
		var w = e.canvas.width, h = e.canvas.height;

		// Звёзды
		var wantStars = vm.EnableStars !== false && vm.EnableStars !== undefined;
		if (wantStars) {
			var nStars = amount(Math.round((Number(vm.StarAmount) || 5) * 24));
			for (var i = 0; i < nStars; i++) {
				parts.push({
					kind: 'star',
					x: rand(0, w), y: rand(0, h),
					r: rand(0.5, 1.8),
					phase: rand(0, Math.PI * 2),
					twinkle: rand(0.01, 0.05),
					base: rand(0.25, 0.85),
				});
			}
		}

		// Снег
		var wantSnow = vm.EnableSnow === true;
		if (wantSnow) {
			var nSnow = amount(Math.round((Number(vm.SnowAmount) || 5) * 12));
			for (var j = 0; j < nSnow; j++) {
				parts.push({
					kind: 'snow',
					x: rand(0, w), y: rand(0, h),
					r: rand(1.2, 3.4),
					speed: rand(0.5, 1.8),
					drift: rand(-0.6, 0.6),
					phase: rand(0, Math.PI * 2),
					opacity: rand(0.35, 0.9),
				});
			}
		}

		// Лепестки сакуры
		var wantPetals = vm.EnablePetals === true;
		if (wantPetals) {
			var nPetals = amount(Math.round((Number(vm.PetalAmount) || 6) * 7));
			var petalColors = ['#FFC4D6', '#FFB7C5', '#FFD3E0', '#F9A8C2'];
			for (var pp = 0; pp < nPetals; pp++) {
				parts.push({
					kind: 'petal',
					x: rand(0, w), y: rand(0, h),
					size: rand(4, 9),
					speed: rand(0.7, 1.7),
					drift: rand(-0.8, 0.8),
					phase: rand(0, Math.PI * 2),
					rot: rand(0, Math.PI * 2),
					vr: rand(-0.045, 0.045),
					color: petalColors[Math.floor(Math.random() * petalColors.length)],
					opacity: rand(0.5, 0.9),
				});
			}
		}

		// Летучие мыши
		var wantBats = vm.EnableBats === true;
		if (wantBats) {
			var nBats = amount(Math.round((Number(vm.BatAmount) || 4) * 2));
			for (var b = 0; b < nBats; b++) {
				parts.push({
					kind: 'bat',
					x: rand(0, w),
					y: rand(0, h * 0.55),
					size: rand(7, 15),
					vx: rand(0.8, 2.4) * (Math.random() < 0.5 ? -1 : 1),
					phase: rand(0, Math.PI * 2),
					flap: rand(0.22, 0.42),
					alpha: rand(0.45, 0.9),
					bob: rand(8, 26),
				});
			}
		}

		// Осенние листья
		if (vm.EnableLeaves === true) {
			var nLeaves = amount(Math.round((Number(vm.LeavesAmount) || 5) * 5));
			var leafColors = ['#E8743B', '#D9480F', '#F2A541', '#C0392B', '#E9B44C', '#A0522D'];
			for (var lf = 0; lf < nLeaves; lf++) {
				parts.push({
					kind: 'leaf',
					x: rand(0, w), y: rand(0, h),
					size: rand(6, 12),
					speed: rand(0.6, 1.5),
					drift: rand(-0.9, 0.9),
					phase: rand(0, Math.PI * 2),
					rot: rand(0, Math.PI * 2),
					vr: rand(-0.05, 0.05),
					color: leafColors[Math.floor(Math.random() * leafColors.length)],
					opacity: rand(0.6, 0.95),
				});
			}
		}

		// Дождь
		if (vm.EnableRainfall === true) {
			var nRain = amount(Math.round((Number(vm.RainfallAmount) || 5) * 22));
			for (var rn = 0; rn < nRain; rn++) {
				parts.push({
					kind: 'rain',
					x: rand(0, w), y: rand(0, h),
					len: rand(10, 22),
					speed: rand(9, 15),
					opacity: rand(0.18, 0.45),
				});
			}
		}

		e.parts = parts;
	}

	function drawLeaf(ctx, p) {
		var s = p.size;
		ctx.save();
		ctx.globalAlpha = p.opacity;
		ctx.translate(p.x, p.y);
		ctx.rotate(p.rot);
		ctx.scale(1, 0.75 + 0.25 * Math.sin(p.phase * 2)); // «переворачивается» в полёте
		ctx.fillStyle = p.color;
		ctx.beginPath();
		ctx.moveTo(0, -s);
		ctx.quadraticCurveTo(s * 0.9, -s * 0.4, s * 0.55, s * 0.35);
		ctx.quadraticCurveTo(s * 0.25, s * 0.7, 0, s);
		ctx.quadraticCurveTo(-s * 0.25, s * 0.7, -s * 0.55, s * 0.35);
		ctx.quadraticCurveTo(-s * 0.9, -s * 0.4, 0, -s);
		ctx.fill();
		ctx.globalAlpha = p.opacity * 0.55;
		ctx.strokeStyle = 'rgba(90, 40, 10, 0.9)';
		ctx.lineWidth = 0.8;
		ctx.beginPath();
		ctx.moveTo(0, -s * 0.8);
		ctx.lineTo(0, s * 1.25);
		ctx.stroke();
		ctx.restore();
	}

	function drawBat(ctx, p) {
		var flap = Math.sin(p.phase) * 0.9;
		ctx.save();
		ctx.translate(p.x, p.y + Math.sin(p.phase * 0.35) * (p.bob || 12));
		ctx.scale(p.vx < 0 ? -1 : 1, 1);
		ctx.fillStyle = 'rgba(12, 7, 22, ' + p.alpha + ')';
		ctx.beginPath();
		ctx.moveTo(0, 0);
		ctx.quadraticCurveTo(-p.size * 0.6, -p.size * (0.5 + flap * 0.4), -p.size * 1.3, -p.size * (0.2 + flap * 0.5));
		ctx.quadraticCurveTo(-p.size * 0.7, p.size * 0.15, 0, p.size * 0.18);
		ctx.quadraticCurveTo(p.size * 0.7, p.size * 0.15, p.size * 1.3, -p.size * (0.2 + flap * 0.5));
		ctx.quadraticCurveTo(p.size * 0.6, -p.size * (0.5 + flap * 0.4), 0, 0);
		ctx.fill();
		// уши
		ctx.beginPath();
		ctx.moveTo(-p.size * 0.12, -p.size * 0.14);
		ctx.lineTo(-p.size * 0.05, -p.size * 0.34);
		ctx.lineTo(0, -p.size * 0.12);
		ctx.lineTo(p.size * 0.05, -p.size * 0.34);
		ctx.lineTo(p.size * 0.12, -p.size * 0.14);
		ctx.fill();
		ctx.restore();
	}

	/* Погода выключена — проверяем настройки пару раз в секунду, без rAF */
	function weatherIdle() {
		var e = fx.weather;
		if (e) e.gate = {};
		setTimeout(function () { requestAnimationFrame(weatherLoop); }, 400);
	}

	function weatherLoop(tNow) {
		var e = fx.weather;
		if (!e) return;
		var ctx = e.ctx;
		var vm = fx.vm;
		if (typeof tNow !== 'number') tNow = now();

		var active = false;
		if (vm) {
			var starsOn = vm.EnableStars !== false && vm.EnableStars !== undefined;
			var snowOn = vm.EnableSnow === true;
			var batsOn = vm.EnableBats === true;
			var petalsOn = vm.EnablePetals === true;
			var fireworksOn = vm.EnableFireworks === true;
			active = starsOn || snowOn || batsOn || petalsOn || fireworksOn || vm.EnableMeteors === true ||
				vm.EnableLeaves === true || vm.EnableRainfall === true;
			if (vm.ThemeDecor === false) active = false; // «Декор темы» выключен
		}

		if (!active) {
			if (e.dirty) {
				ctx.clearRect(0, 0, e.canvas.width, e.canvas.height);
				e.dirty = false;
			}
			weatherIdle();
			return;
		}

		var isLite = liteOn();
		var k = gateFrame(e.gate, tNow);
		if (!k) {
			requestAnimationFrame(weatherLoop);
			return;
		}
		e.frame += k;
		e.dirty = true;
		ctx.clearRect(0, 0, e.canvas.width, e.canvas.height);

		// Синхронизация количества при смене настроек (раз в полсекунды)
		if (typeof tNow !== 'number') tNow = now();
		if (tNow - e.syncAt > 500) {
			e.syncAt = tNow;
			var wantStars = vm.EnableStars !== false && vm.EnableStars !== undefined;
			var wantSnow = vm.EnableSnow === true;
			var wantBats = vm.EnableBats === true;
			var wantPetals = vm.EnablePetals === true;
			var nStars = wantStars ? amount(Math.round((Number(vm.StarAmount) || 5) * 24)) : 0;
			var nSnow = wantSnow ? amount(Math.round((Number(vm.SnowAmount) || 5) * 12)) : 0;
			var nBats = wantBats ? amount(Math.round((Number(vm.BatAmount) || 4) * 2)) : 0;
			var nPetals = wantPetals ? amount(Math.round((Number(vm.PetalAmount) || 6) * 7)) : 0;
			var nLeaves = vm.EnableLeaves === true ? amount(Math.round((Number(vm.LeavesAmount) || 5) * 5)) : 0;
			var nRain = vm.EnableRainfall === true ? amount(Math.round((Number(vm.RainfallAmount) || 5) * 22)) : 0;
			var have = { star: 0, snow: 0, bat: 0, petal: 0, leaf: 0, rain: 0 };
			for (var q = 0; q < e.parts.length; q++) {
				have[e.parts[q].kind]++;
			}
			if (have.star !== nStars || have.snow !== nSnow || have.bat !== nBats || have.petal !== nPetals ||
				have.leaf !== nLeaves || have.rain !== nRain) rebuildWeatherParts();
		}

		var t = e.frame;
		for (var i = 0; i < e.parts.length; i++) {
			var p = e.parts[i];
			if (p.kind === 'star') {
				p.phase += p.twinkle * k;
				var a = p.base * (0.55 + 0.45 * Math.sin(p.phase));
				ctx.globalAlpha = a;
				ctx.fillStyle = '#FFFFFF';
				ctx.beginPath();
				ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
				ctx.fill();
			} else if (p.kind === 'snow') {
				p.y += p.speed * k;
				p.x += (p.drift + Math.sin((t + p.phase * 60) / 40) * 0.4) * k;
				if (p.y > e.canvas.height + 5) {
					p.y = -5;
					p.x = rand(0, e.canvas.width);
				}
				if (p.x > e.canvas.width + 5) p.x = -5;
				if (p.x < -5) p.x = e.canvas.width + 5;
				ctx.globalAlpha = p.opacity;
				ctx.fillStyle = '#FFFFFF';
				ctx.beginPath();
				ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
				ctx.fill();
			} else if (p.kind === 'petal') {
				p.y += p.speed * k;
				p.x += (p.drift + Math.sin((t + p.phase * 50) / 36) * 0.55) * k;
				p.rot += p.vr * k;
				if (p.y > e.canvas.height + 12) {
					p.y = -12;
					p.x = rand(0, e.canvas.width);
				}
				if (p.x > e.canvas.width + 12) p.x = -12;
				if (p.x < -12) p.x = e.canvas.width + 12;
				ctx.save();
				ctx.globalAlpha = p.opacity;
				ctx.translate(p.x, p.y);
				ctx.rotate(p.rot);
				ctx.fillStyle = p.color;
				ctx.beginPath();
				ctx.ellipse(0, 0, p.size, p.size * 0.55, 0, 0, Math.PI * 2);
				ctx.fill();
				ctx.globalAlpha = p.opacity * 0.5;
				ctx.fillStyle = '#FFF0F5';
				ctx.beginPath();
				ctx.ellipse(0, -p.size * 0.18, p.size * 0.4, p.size * 0.18, 0, 0, Math.PI * 2);
				ctx.fill();
				ctx.restore();
			} else if (p.kind === 'bat') {
				p.phase += p.flap * k;
				p.x += p.vx * k;
				if (p.x < -p.size * 2.2) {
					p.x = e.canvas.width + p.size * 2;
					p.y = rand(0, e.canvas.height * 0.55);
				}
				if (p.x > e.canvas.width + p.size * 2.2) {
					p.x = -p.size * 2;
					p.y = rand(0, e.canvas.height * 0.55);
				}
				drawBat(ctx, p);
			} else if (p.kind === 'leaf') {
				p.y += p.speed * k;
				p.x += (p.drift + Math.sin((t + p.phase * 50) / 30) * 0.9) * k;
				p.rot += p.vr * k;
				p.phase += 0.02 * k;
				if (p.y > e.canvas.height + 14) {
					p.y = -14;
					p.x = rand(0, e.canvas.width);
				}
				if (p.x > e.canvas.width + 14) p.x = -14;
				if (p.x < -14) p.x = e.canvas.width + 14;
				drawLeaf(ctx, p);
			} else if (p.kind === 'rain') {
				p.y += p.speed * k;
				p.x -= p.speed * 0.18 * k;
				if (p.y > e.canvas.height + p.len) {
					p.y = -p.len;
					p.x = rand(0, e.canvas.width * 1.2);
				}
				ctx.globalAlpha = p.opacity;
				ctx.strokeStyle = '#CFE6FF';
				ctx.lineWidth = 1.1;
				ctx.beginPath();
				ctx.moveTo(p.x, p.y);
				ctx.lineTo(p.x + p.len * 0.18, p.y - p.len);
				ctx.stroke();
			}
		}

		// Метеоры
		var meteorsOn = vm.EnableMeteors === true;
		if (meteorsOn && Math.random() < (isLite ? 0.003 : 0.006) * k) {
			e.meteors.push({
				x: rand(e.canvas.width * 0.2, e.canvas.width),
				y: rand(-20, e.canvas.height * 0.3),
				vx: rand(-9, -5),
				vy: rand(3, 5.5),
				life: rand(40, 70),
			});
		}
		for (var m = e.meteors.length - 1; m >= 0; m--) {
			var mt = e.meteors[m];
			mt.x += mt.vx * k;
			mt.y += mt.vy * k;
			mt.life -= k;
			if (mt.life <= 0 || mt.x < -80 || mt.y > e.canvas.height + 80) {
				e.meteors.splice(m, 1);
				continue;
			}
			var grad = ctx.createLinearGradient(mt.x, mt.y, mt.x - mt.vx * 9, mt.y - mt.vy * 9);
			grad.addColorStop(0, 'rgba(255,255,255,0.9)');
			grad.addColorStop(1, 'rgba(255,255,255,0)');
			ctx.globalAlpha = Math.min(1, mt.life / 30);
			ctx.strokeStyle = grad;
			ctx.lineWidth = 1.6;
			ctx.beginPath();
			ctx.moveTo(mt.x, mt.y);
			ctx.lineTo(mt.x - mt.vx * 9, mt.y - mt.vy * 9);
			ctx.stroke();
		}

		// Фейерверки: ракеты + разрывы
		var fireworksOn = vm.EnableFireworks === true;
		if (fireworksOn && Math.random() < (0.004 + (Number(vm.FireworkRate) || 3) * 0.0022) * (isLite ? 0.5 : 1) * k) {
			e.rockets.push({
				x: rand(e.canvas.width * 0.12, e.canvas.width * 0.88),
				y: e.canvas.height,
				vx: rand(-0.7, 0.7),
				vy: rand(-8.5, -6),
				targetY: rand(e.canvas.height * 0.12, e.canvas.height * 0.45),
				hue: rand(0, 360),
				exploded: false,
			});
		}
		for (var r = e.rockets.length - 1; r >= 0; r--) {
			var rk = e.rockets[r];
			rk.x += rk.vx * k;
			rk.y += rk.vy * k;
			rk.vy += 0.06 * k;
			var done = rk.y <= rk.targetY;
			// след ракеты
			ctx.globalAlpha = 0.85;
			ctx.fillStyle = 'hsl(' + rk.hue + ', 90%, 75%)';
			ctx.beginPath();
			ctx.arc(rk.x, rk.y, 2.1, 0, Math.PI * 2);
			ctx.fill();
			if (done) {
				var n = isLite ? 16 + Math.floor(rand(0, 8)) : 26 + Math.floor(rand(0, 18));
				for (var s = 0; s < n; s++) {
					var ang = (Math.PI * 2 * s) / n + rand(-0.08, 0.08);
					var spd = rand(1.6, 4.6);
					e.sparks.push({
						x: rk.x, y: rk.y,
						vx: Math.cos(ang) * spd,
						vy: Math.sin(ang) * spd,
						life: rand(46, 84),
						hue: rk.hue + rand(-24, 24),
						r: rand(1.4, 2.6),
					});
				}
				e.rockets.splice(r, 1);
			}
		}
		for (var sp = e.sparks.length - 1; sp >= 0; sp--) {
			var sk = e.sparks[sp];
			sk.x += sk.vx * k;
			sk.y += sk.vy * k;
			sk.vy += 0.055 * k;
			sk.vx *= Math.pow(0.985, k);
			sk.life -= k;
			if (sk.life <= 0) {
				e.sparks.splice(sp, 1);
				continue;
			}
			ctx.globalAlpha = Math.max(0, Math.min(1, sk.life / 46));
			ctx.fillStyle = 'hsl(' + sk.hue + ', 92%, 64%)';
			ctx.beginPath();
			ctx.arc(sk.x, sk.y, sk.r, 0, Math.PI * 2);
			ctx.fill();
		}

		ctx.globalAlpha = 1;
		requestAnimationFrame(weatherLoop);
	}

	/* ---------- Реакция на события чата ---------- */

	function action(data) {
		if (!data || !fx.vm) return;
		switch (data.Type) {
			case 'Donation':
				if (donationMuted(data)) break; // запасной путь, если GetAction не удалось обернуть
				onDonation();
				playSound('donation');
				break;
			case 'Live':
				playSound('live');
				break;
		}
	}

	/* ---------- Режимы раскладки (настройка Layout) ----------
	   Вешает на <html> класс fx-layout-<режим>, сами правила — в effects.css.
	   standard  — обычный столбик снизу (как раньше);
	   vertical  — для вертикальных трансляций: чат поднят над интерфейсом
	               площадки, справа отступ под кнопки, высота ограничена;
	   ticker    — лента внизу: сообщения в одну строку, новые справа;
	   compact   — плотнее: меньше отступы и шрифт. */

	var LAYOUTS = ['standard', 'vertical', 'ticker', 'compact'];

	function applyLayout() {
		var vm = fx.vm;
		if (!vm) return;
		var mode = LAYOUTS.indexOf(vm.Layout) >= 0 ? vm.Layout : 'standard';
		var root = document.documentElement;
		for (var i = 0; i < LAYOUTS.length; i++)
			root.classList.toggle('fx-layout-' + LAYOUTS[i], LAYOUTS[i] === mode);
		var off = vm.VerticalOffset === undefined ? 20 : vm.VerticalOffset;
		root.style.setProperty('--fx-v-bottom', clampNum(off, 20, 0, 60) + 'vh');
		root.style.setProperty('--fx-v-height', clampNum(vm.VerticalHeight, 45, 15, 90) + 'vh');
	}

	function watchLayout(vm) {
		applyLayout();
		if (vm && typeof vm.$watch === 'function') {
			vm.$watch(function () {
				return [vm.Layout, vm.VerticalOffset, vm.VerticalHeight].join('|');
			}, applyLayout);
		}
	}

	/* ---------- Лёгкий режим: пауза бесконечных CSS-анимаций ----------
	   Падающие листья/снег, вращения, мерцания и т.п. замирают в начальном
	   кадре (с отрицательной задержкой — «рассыпанными»), короткие анимации
	   появления сообщений остаются. */

	var lite = { on: false, paused: [], obs: null, timer: 0, queued: false };

	function scanInfinite() {
		lite.queued = false;
		if (!lite.on || !document.getAnimations) return;
		var list = document.getAnimations();
		for (var i = 0; i < list.length; i++) {
			var a = list[i];
			if (a.__fxLite || a.playState === 'paused') continue;
			var eff = a.effect;
			var timing = eff && eff.getTiming ? eff.getTiming() : null;
			if (!timing || timing.iterations !== Infinity) continue;
			try {
				a.pause();
				a.currentTime = 0;
			} catch (e) {}
			a.__fxLite = true;
			lite.paused.push(a);
		}
	}

	function queueScan() {
		if (lite.queued) return;
		lite.queued = true;
		setTimeout(scanInfinite, 60);
	}

	function applyLite() {
		var on = liteOn();
		document.documentElement.classList.toggle('fx-lite', on);
		if (on === lite.on) return;
		lite.on = on;
		if (on) {
			scanInfinite();
			if (window.MutationObserver && document.body) {
				lite.obs = new MutationObserver(queueScan);
				lite.obs.observe(document.body, { childList: true, subtree: true, attributes: true, attributeFilter: ['class'] });
			}
			lite.timer = setInterval(scanInfinite, 2000);
		} else {
			if (lite.obs) lite.obs.disconnect();
			lite.obs = null;
			clearInterval(lite.timer);
			for (var i = 0; i < lite.paused.length; i++) {
				var a = lite.paused[i];
				a.__fxLite = false;
				try { a.play(); } catch (e) {}
			}
			lite.paused = [];
		}
	}

	/* ---------- Подсказки в тишине ----------
	   Если в чате N минут нет новых сообщений, ThemeFX показывает плашку
	   в стиле Live-события темы: «Чат пуст — напишите сообщение!» и т.п.
	   Плашка живёт IdleSeconds секунд (0 — пока кто-нибудь не напишет)
	   и сразу исчезает при новом сообщении. Фразы — IdleTexts через «|». */

	var IDLE_DEFAULT = [
		'💬 Чат пуст — напишите сообщение!',
		'👋 Поздоровайтесь со стримером!',
		'🤖 Вас приветствует чат-система стримера. Пишите — всё появится здесь!',
		'❓ Есть вопрос? Задайте его в чате!',
		'🔥 Как вам стрим? Расскажите в чате!',
	];

	var idle = { last: Date.now(), box: null, idx: 0, hideTimer: 0, timer: 0, forced: false };

	function idleTexts() {
		var raw = String((fx.vm && fx.vm.IdleTexts) || '').split('|');
		var out = [];
		for (var i = 0; i < raw.length; i++) {
			var s = raw[i].replace(/^\s+|\s+$/g, '');
			if (s) out.push(s);
		}
		return out.length ? out : IDLE_DEFAULT;
	}

	function removeIdleNow() {
		clearTimeout(idle.hideTimer);
		if (idle.box && idle.box.parentNode) idle.box.parentNode.removeChild(idle.box);
		idle.box = null;
	}

	function hideIdle() {
		clearTimeout(idle.hideTimer);
		var box = idle.box;
		if (!box) return;
		idle.box = null;
		var item = box.firstChild;
		var eff = fx.vm && fx.vm.HideEffect;
		if (!item || !eff || eff === 'null' || liteOn()) {
			if (box.parentNode) box.parentNode.removeChild(box);
			return;
		}
		item.className = 'live_event fx-idle animate__animated animate__' + eff;
		var done = function () { if (box.parentNode) box.parentNode.removeChild(box); };
		item.addEventListener('animationend', done);
		setTimeout(done, 2500);
	}

	function showIdle(force) {
		var vm = fx.vm;
		if (!vm) return false;
		var anchor = document.querySelector('#widget .messages');
		if (!anchor || !anchor.parentNode) return false;
		removeIdleNow();
		var texts = idleTexts();
		var text = texts[idle.idx % texts.length];
		idle.idx++;
		var box = document.createElement('div');
		box.className = 'live-events fx-idle-box';
		// темы с палитрой в CSS-переменных (Game Boy) вешают её на .live-events
		var pv = vm.PaletteVars;
		if (pv && typeof pv === 'object') {
			for (var key in pv) {
				if (Object.prototype.hasOwnProperty.call(pv, key)) box.style.setProperty(key, pv[key]);
			}
		}
		var item = document.createElement('div');
		item.className = 'live_event fx-idle';
		var eff = vm.ShowEffect;
		if (eff && eff !== 'null' && !liteOn())
			item.className += ' animate__animated animate__' + eff;
		item.textContent = text;
		box.appendChild(item);
		// как настоящие Live-события — прямо перед списком сообщений
		anchor.parentNode.insertBefore(box, anchor);
		idle.box = box;
		idle.forced = !!force;
		var secs = clampNum(vm.IdleSeconds, 30, 0, 3600);
		if (secs > 0) {
			idle.hideTimer = setTimeout(function () {
				hideIdle();
				idle.last = Date.now(); // следующая подсказка — снова через N минут
			}, secs * 1000);
		}
		return true;
	}

	function idleTick() {
		var vm = fx.vm;
		if (!vm) return;
		if (vm.IdlePrompt !== true) {
			if (idle.box && !idle.forced) hideIdle();
			idle.last = Date.now();
			return;
		}
		if (idle.box) return;
		var mins = clampNum(vm.IdleMinutes, 5, 0.25, 240);
		if (Date.now() - idle.last >= mins * 60000) {
			if (!showIdle()) idle.last = Date.now();
		}
	}

	function onChatActivity() {
		idle.last = Date.now();
		if (idle.box) hideIdle();
	}

	function watchIdle(vm) {
		if (vm && typeof vm.$watch === 'function') {
			vm.$watch(function () {
				// последнее настоящее сообщение (Live-события лежат там же с type)
				var m = vm.Messages;
				if (!m) return '';
				for (var i = m.length - 1; i >= 0; i--) {
					if (m[i] && !m[i].type) return String(m[i].GUID || i);
				}
				return '';
			}, function (val, old) {
				if (val && val !== old) onChatActivity();
			});
		}
		idle.last = Date.now();
		clearInterval(idle.timer);
		idle.timer = setInterval(idleTick, 5000);
	}

	function watchPerf(vm) {
		applyLite();
		if (vm && typeof vm.$watch === 'function')
			vm.$watch(function () { return vm.LightMode; }, applyLite);
	}

	/* ---------- Live-события: тип, значок и цвет ----------
	   Тип берётся из поля события (LiveType API Minichat: Follow, Subscription,
	   GiftSubscription, Donation, Reward, Support, Host, Raid, Winner, Custom,
	   WatchStreak, UnFollow), а если его нет — угадывается по тексту.
	   Шаблон темы рисует значок так:
	     <div class="live_event" :class="LiveClass(event)">
	       <span class="fx-live-tag"><i></i><b>{{ LiveTag(event) }}</b></span>{{ FormattedMessage(event) }}
	     </div>
	   Вид — настройки LiveTypeStyle (icon / badge / off) и LiveTypeColors
	   (types — свой цвет у каждого типа, theme — в цвет текста темы). */

	var LIVE_LABELS = {
		follow: 'Фоллов', unfollow: 'Отписка', sub: 'Подписка', gift: 'Подарок', donation: 'Донат',
		reward: 'Награда', support: 'Поддержка', raid: 'Рейд', host: 'Хост', winner: 'Победа',
		streak: 'Серия', custom: 'Событие'
	};
	var LIVE_TYPES = {
		follow: 'follow', unfollow: 'unfollow', subscription: 'sub', giftsubscription: 'gift', donation: 'donation',
		reward: 'reward', support: 'support', host: 'host', raid: 'raid', winner: 'winner', custom: 'custom',
		watchstreak: 'streak'
	};
	// порядок важен: «отписка» раньше «подписки», «подарок» раньше «подписки»
	var LIVE_WORDS = [
		[/подар|gift/i, 'gift'],
		[/рейд|raid/i, 'raid'],
		[/(^|[^а-яё])хост|\bhost/i, 'host'],
		[/отпис|unfollow/i, 'unfollow'],
		[/подпис|\bsub/i, 'sub'],
		[/отслежива|фоллов|фолов|follow/i, 'follow'],
		[/донат|donat/i, 'donation'],
		[/boosty|бусти|поддерж|support|\bbits|битс/i, 'support'],
		[/наград|балл|reward|points/i, 'reward'],
		[/побед|выиграл|winner/i, 'winner'],
		[/streak|серия просмотров/i, 'streak']
	];

	function liveKind(ev) {
		if (!ev) return 'custom';
		var t = ev.LiveType || ev.liveType || ev.EventType || ev.eventType || (ev.Data && typeof ev.Data === 'object' && (ev.Data.LiveType || ev.Data.Type)) || '';
		if (!t && ev.Type && ev.Type !== 'Live' && ev.Type !== 'Message') t = ev.Type;
		t = String(t).toLowerCase().replace(/[^a-z]/g, '');
		if (LIVE_TYPES[t]) return LIVE_TYPES[t];
		var text = [ev.EventText, ev.Title, ev.Message, ev.Text].filter(function (x) { return typeof x === 'string'; }).join(' ');
		for (var i = 0; i < LIVE_WORDS.length; i++)
			if (LIVE_WORDS[i][0].test(text)) return LIVE_WORDS[i][1];
		return 'custom';
	}

	var LIVE_STYLES = ['icon', 'badge', 'off'];

	function applyLiveTypes() {
		var vm = fx.vm;
		if (!vm) return;
		var root = document.documentElement;
		var st = LIVE_STYLES.indexOf(vm.LiveTypeStyle) >= 0 ? vm.LiveTypeStyle : 'icon';
		for (var i = 0; i < LIVE_STYLES.length; i++)
			root.classList.toggle('fx-lt-' + LIVE_STYLES[i], LIVE_STYLES[i] === st);
		root.classList.toggle('fx-lt-mono', vm.LiveTypeColors === 'theme');
		root.style.setProperty('--fx-radius', (Number(vm.BorderRadius) || 0) + 'px');
	}

	function watchLiveTypes(vm) {
		applyLiveTypes();
		if (vm && typeof vm.$watch === 'function') {
			vm.$watch(function () {
				return [vm.LiveTypeStyle, vm.LiveTypeColors, vm.BorderRadius].join('|');
			}, applyLiveTypes);
		}
	}

	// методы для шаблонов тем — во всех компонентах (до монтирования приложения)
	try {
		var vueApp = (typeof app !== 'undefined') ? app : window.app;
		if (vueApp && typeof vueApp.mixin === 'function') {
			vueApp.mixin({
				methods: {
					LiveClass: function (ev) { return 'fx-lk fx-lk-' + liveKind(ev); },
					LiveTag: function (ev) { return LIVE_LABELS[liveKind(ev)]; }
				}
			});
		}
	} catch (e) {}

	/* ---------- Чат: роли, обращения к стримеру, фильтр !команд и ботов ----------
	   Настройки: RoleBadges (icon / label / off), HighlightMentions + MentionColor,
	   StreamerNames (ники стримера через запятую), HideCommands, HideBots + BotNames.
	   Отфильтрованные сообщения удаляются из Messages до отрисовки, поэтому не
	   занимают места в ленте. Роли и подсветка — классы на .display_message
	   (у него id = GUID сообщения) и значок <span class="fx-role"> перед ником. */

	var ROLE_LABELS = { owner: 'Стример', mod: 'Модер', vip: 'VIP', first: 'Новичок' };
	var ROLE_ORDER = ['owner', 'mod', 'vip', 'first'];
	var ROLE_MAP = {
		owner: 'owner', broadcaster: 'owner', streamer: 'owner', channelowner: 'owner',
		moderator: 'mod', mod: 'mod', globalmoderator: 'mod', admin: 'mod', staff: 'mod',
		vip: 'vip'
	};
	var ROLE_WORDS = [[/broadcaster|стример|владел/i, 'owner'], [/moderator|модер/i, 'mod'], [/\bvip\b/i, 'vip']];

	function listOf(v) {
		return String(v || '').split(/[,;\n]+/).map(function (x) { return x.trim().replace(/^@/, '').toLowerCase(); })
			.filter(function (x) { return x; });
	}

	function plainText(m) {
		if (!m) return '';
		if (typeof m.Text === 'string' && m.Text) return m.Text;
		var kit = m.MessageKit || m.messageKit;
		if (kit && kit.length) {
			return kit.map(function (k) { return (k && k.Data && (k.Data.Text || '')) || ''; }).join('');
		}
		if (typeof m.FormattedText === 'string') return m.FormattedText.replace(/<[^>]*>/g, ' ');
		return '';
	}

	function messageRoles(m) {
		var out = {};
		var roles = m.Roles || m.roles || [];
		if (typeof roles === 'string') roles = roles.split(/[,\s]+/);
		for (var i = 0; i < roles.length; i++) {
			var r = ROLE_MAP[String(roles[i] || '').toLowerCase().replace(/[^a-z]/g, '')];
			if (r) out[r] = true;
		}
		var badges = m.Badges || m.badges || [];
		for (var j = 0; j < badges.length; j++) {
			var t = badges[j] && (badges[j].Text || badges[j].Title || badges[j].Name);
			if (!t) continue;
			for (var k = 0; k < ROLE_WORDS.length; k++)
				if (ROLE_WORDS[k][0].test(t)) out[ROLE_WORDS[k][1]] = true;
		}
		if (m.Meta && m.Meta.FirstMessage) out.first = true;
		return ROLE_ORDER.filter(function (r) { return out[r]; });
	}

	function escRe(s) {
		return s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
	}

	function isMention(vm, m) {
		if (m.Reply === true) return true;
		var names = listOf(vm.StreamerNames);
		if (!names.length) return false;
		var kit = m.MessageKit || m.messageKit || [];
		for (var i = 0; i < kit.length; i++) {
			if (kit[i] && kit[i].Type === 'Mention' && kit[i].Data &&
				names.indexOf(String(kit[i].Data.Text || '').replace(/^@/, '').toLowerCase()) >= 0) return true;
		}
		var text = plainText(m);
		for (var j = 0; j < names.length; j++) {
			var re = new RegExp('(^|[^0-9A-Za-zА-Яа-яЁё_])@?' + escRe(names[j]) + '($|[^0-9A-Za-zА-Яа-яЁё_])', 'i');
			if (re.test(text)) return true;
		}
		return false;
	}

	function isCommand(m) {
		var f = m.Flags && m.Flags.Filters;
		if (f && f.indexOf && f.indexOf('Command') >= 0) return true;
		return /^\s*!\S/.test(plainText(m));
	}

	function isBot(vm, m) {
		var bots = listOf(vm.BotNames);
		if (!bots.length) return false;
		var name = String(m.UserName || '').toLowerCase();
		var login = String((m.Meta && m.Meta.Login) || '').toLowerCase();
		return bots.indexOf(name) >= 0 || (login && bots.indexOf(login) >= 0);
	}

	function filtered(vm, m) {
		if (!m || m.type) return false; // Live-события не трогаем
		if (vm.HideCommands === true && isCommand(m)) return true;
		if (vm.HideBots === true && isBot(vm, m)) return true;
		return false;
	}

	function pruneMessages() {
		var vm = fx.vm;
		if (!vm || !vm.Messages || (vm.HideCommands !== true && vm.HideBots !== true)) return;
		var list = vm.Messages;
		for (var i = list.length - 1; i >= 0; i--)
			if (filtered(vm, list[i])) list.splice(i, 1);
	}

	var ROLE_STYLES = ['icon', 'label', 'off'];

	function applyChatClasses() {
		var vm = fx.vm;
		if (!vm) return;
		var root = document.documentElement;
		var st = ROLE_STYLES.indexOf(vm.RoleBadges) >= 0 ? vm.RoleBadges : 'icon';
		for (var i = 0; i < ROLE_STYLES.length; i++)
			root.classList.toggle('fx-rb-' + ROLE_STYLES[i], ROLE_STYLES[i] === st);
		root.classList.toggle('fx-mentions', vm.HighlightMentions !== false);
		if (/^#[0-9A-Fa-f]{3,8}$/.test(String(vm.MentionColor || '')))
			root.style.setProperty('--fx-mention', vm.MentionColor);
		else
			root.style.removeProperty('--fx-mention');
	}

	/* ---------- Особые сообщения и смайлы (ThemeFX v1.10) ----------
	   Особые: объявления Twitch (Meta.Announcement) — значок и рамка цвета
	   AnnouncementColor; /me (Meta.Me) — курсив цветом ника; первое сообщение
	   зрителя (Meta.FirstMessage) — пунктирная рамка; выделения из настроек
	   Minichat (Flags.Highlights) — рамка цвета подсветки обращений.
	   Смайлы: сообщение только из смайлов (или эмодзи) — крупно; лимит
	   смайлов в сообщении; скрыть стикеры (MessageKit Type: Sticker). */

	var ANN_LABEL = 'Объявление';
	var EMOJI_ONLY_RE = null;
	try {
		EMOJI_ONLY_RE = new RegExp('^(?:\\p{Extended_Pictographic}|\\p{Emoji_Modifier}|\\p{Regional_Indicator}|\\u200D|\\uFE0F|\\u20E3|\\s)+$', 'u');
	} catch (e) {}

	function stickerUrls(m) {
		var out = [];
		var kit = (m && m.MessageKit) || [];
		for (var i = 0; i < kit.length; i++) {
			var p = kit[i];
			if (!p || String(p.Type).toLowerCase() !== 'sticker' || !p.Data) continue;
			if (p.Data.URL) out.push(String(p.Data.URL));
			if (p.Data.Image) {
				if (p.Data.Image.Default) out.push(String(p.Data.Image.Default));
				if (p.Data.Image.Large) out.push(String(p.Data.Image.Large));
			}
		}
		return out;
	}

	function tagEmotes(el, msg, vm) {
		var box = el.querySelector('.text-message');
		el.classList.remove('fx-emote-only', 'fx-emoji-only', 'fx-sticker-only');
		if (!box) return;
		var imgs = [].filter.call(box.querySelectorAll('img'), function (im) {
			return !im.classList.contains('message-image') && !(im.closest && im.closest('.message-image'));
		});
		var stick = stickerUrls(msg);
		var nStick = 0, nEmote = 0;
		var limit = Math.max(0, Number(vm.MaxEmotes) || 0);
		for (var i = 0; i < imgs.length; i++) {
			var im = imgs[i];
			var src = im.getAttribute('src') || '';
			var isSt = /sticker/i.test(im.className) || (stick.length && stick.indexOf(src) >= 0);
			im.classList.toggle('fx-sticker', !!isSt);
			if (isSt) { nStick++; im.classList.remove('fx-emote-over'); continue; }
			nEmote++;
			im.classList.toggle('fx-emote-over', limit > 0 && nEmote > limit);
		}
		// текст без картинок
		var clone = box.cloneNode(true);
		var junk = clone.querySelectorAll('img, picture, svg, source, .fx-ann-tag, .typed-cursor, .cursor, [aria-hidden="true"]');
		for (var j = 0; j < junk.length; j++) if (junk[j].parentNode) junk[j].parentNode.removeChild(junk[j]);
		var rest = (clone.textContent || '').replace(/[\s\u00A0\u200B]+/g, '');
		if (imgs.length && !rest) {
			if (nEmote) el.classList.add('fx-emote-only');
			else el.classList.add('fx-sticker-only');
		} else if (!imgs.length && rest && rest.length <= 24 && EMOJI_ONLY_RE && EMOJI_ONLY_RE.test(rest) && /[^\u200D\uFE0F\s]/.test(rest)) {
			el.classList.add('fx-emoji-only');
		}
	}

	var ANN_ICON = '<i></i>';

	function tagSpecial(el, msg, vm) {
		var meta = msg.Meta || {};
		var hl = msg.Flags && msg.Flags.Highlights;
		el.classList.toggle('fx-announce', !!meta.Announcement);
		el.classList.toggle('fx-me', !!meta.Me);
		el.classList.toggle('fx-first-msg', !!meta.FirstMessage);
		el.classList.toggle('fx-flagged', !!(hl && hl.length));
		if (meta.Me && /^#[0-9A-Fa-f]{3,8}$/.test(String(msg.Color || '')))
			el.style.setProperty('--fx-me-color', msg.Color);
		if (meta.Announcement && !el.__fxAnn) {
			el.__fxAnn = true;
			var card = el.querySelector('.div_message, .bubble') || el;
			var tag = document.createElement('span');
			tag.className = 'fx-ann-tag';
			tag.setAttribute('aria-hidden', 'true');
			tag.innerHTML = ANN_ICON + '<b>' + ANN_LABEL + '</b>';
			card.insertBefore(tag, card.firstChild);
		}
		tagEmotes(el, msg, vm);
	}

	function applySpecialClasses() {
		var vm = fx.vm;
		if (!vm) return;
		var root = document.documentElement;
		root.classList.toggle('fx-sp-ann', vm.SpecialAnnouncements !== false);
		var me = vm.SpecialMe === 'off' || vm.SpecialMe === false ? 'off' : (vm.SpecialMe === 'italic' ? 'italic' : 'name');
		root.classList.toggle('fx-sp-me', me !== 'off');
		root.classList.toggle('fx-sp-me-name', me === 'name');
		root.classList.toggle('fx-sp-first', vm.SpecialFirst === true);
		root.classList.toggle('fx-sp-flag', vm.SpecialHighlights !== false);
		root.classList.toggle('fx-big-emotes', vm.BigEmotes !== false);
		root.classList.toggle('fx-hide-stickers', vm.HideStickers === true);
		if (/^#[0-9A-Fa-f]{3,8}$/.test(String(vm.AnnouncementColor || '')))
			root.style.setProperty('--fx-ann', vm.AnnouncementColor);
		else
			root.style.removeProperty('--fx-ann');
		var size = Math.max(100, Math.min(800, Number(vm.BigEmoteSize) || 300));
		root.style.setProperty('--fx-emote-h', (size / 100) + 'em');
	}

	function tagMessages(force) {
		var vm = fx.vm;
		if (!vm || !vm.Messages) return;
		var byId = {};
		for (var i = 0; i < vm.Messages.length; i++) {
			var m = vm.Messages[i];
			if (m && m.GUID != null) byId[m.GUID] = m;
		}
		var els = document.querySelectorAll('.display_message[id]');
		for (var j = 0; j < els.length; j++) {
			var el = els[j], msg = byId[el.id];
			if (!msg || (el.__fxTag === msg && !force)) continue;
			el.__fxTag = msg;
			el.classList.toggle('fx-mention', isMention(vm, msg));
			el.classList.toggle('fx-don-quiet', quietDonation(vm, msg));
			try { tagSpecial(el, msg, vm); } catch (e) {}
			if (!el.querySelector('.div_message, .bubble')) el.classList.add('fx-nocard');
			if (!el.__fxRoles) {
				el.__fxRoles = true;
				var roles = messageRoles(msg);
				if (roles.length) {
					var name = el.querySelector('.username');
					var host = name ? name.parentNode : (el.querySelector('.div_message') || el);
					for (var k = 0; k < roles.length; k++) {
						var tag = document.createElement('span');
						tag.className = 'fx-role fx-role-' + roles[k];
						tag.setAttribute('aria-hidden', 'true');
						tag.innerHTML = '<i></i><b>' + ROLE_LABELS[roles[k]] + '</b>';
						host.insertBefore(tag, name || host.firstChild);
					}
					el.classList.add('fx-has-role');
					el.classList.add('fx-is-' + roles[0]);
				}
			}
		}
	}

	function watchChat(vm) {
		applyChatClasses();
		applySpecialClasses();
		if (!vm || typeof vm.$watch !== 'function') return;
		var key = function () {
			var l = vm.Messages || [];
			return l.length + '|' + (l.length ? l[l.length - 1].GUID : '');
		};
		// до отрисовки: убрать !команды и ботов
		vm.$watch(key, function () { pruneMessages(); vm.$nextTick(function () { tagMessages(false); }); });
		vm.$watch(function () {
			return [vm.HideCommands, vm.HideBots, vm.BotNames].join('|');
		}, pruneMessages);
		vm.$watch(function () {
			return [vm.RoleBadges, vm.HighlightMentions, vm.MentionColor].join('|');
		}, applyChatClasses);
		vm.$watch(function () {
			return [vm.StreamerNames || '', vm.DonationEffects, vm.DonationMinAmount, vm.MaxEmotes].join('|');
		}, function () { tagMessages(true); });
		vm.$watch(function () {
			return [vm.SpecialAnnouncements, vm.SpecialMe, vm.SpecialFirst, vm.SpecialHighlights, vm.AnnouncementColor,
				vm.BigEmotes, vm.BigEmoteSize, vm.HideStickers].join('|');
		}, applySpecialClasses);
		pruneMessages();
		vm.$nextTick(function () { tagMessages(false); });
		watchEmoteDom();
	}

	/* Темы с печатающимся текстом (Матрица, DOS, Аркада) и поздняя
	   подгрузка смайлов: пересчитать смайлы, когда меняется текст сообщения */
	var emoteDom = { obs: null, timer: 0 };

	function retagEmotes() {
		emoteDom.timer = 0;
		var vm = fx.vm;
		if (!vm || !vm.Messages) return;
		var byId = {};
		for (var i = 0; i < vm.Messages.length; i++) {
			var m = vm.Messages[i];
			if (m && m.GUID != null) byId[m.GUID] = m;
		}
		var els = document.querySelectorAll('.display_message[id]');
		for (var j = 0; j < els.length; j++) {
			var msg = byId[els[j].id];
			if (msg) try { tagEmotes(els[j], msg, vm); } catch (e) {}
		}
	}

	function watchEmoteDom() {
		if (emoteDom.obs || !window.MutationObserver) return;
		var root = document.getElementById('widget') || document.body;
		if (!root) return;
		emoteDom.obs = new MutationObserver(function (list) {
			for (var i = 0; i < list.length; i++) {
				var t = list[i].target;
				var el = t.nodeType === 1 ? t : t.parentNode;
				if (el && el.closest && el.closest('.text-message')) {
					if (!emoteDom.timer) emoteDom.timer = setTimeout(retagEmotes, 150);
					return;
				}
			}
		});
		emoteDom.obs.observe(root, { childList: true, subtree: true, characterData: true });
	}

	/* ---------- Единые настройки всех тем (ThemeFX v1.9) ----------
	   ThemeDecor        — выкл.: прячет украшения темы (всё в #widget, кроме
	                       сообщений, Live-событий и разовых эффектов доната);
	   DonationEffects   — выкл.: донат не запускает эффекты (конфетти, тряска,
	                       глитч, звук, фирменные эффекты темы);
	   DonationMinAmount — эффекты только от этой суммы (0 — всегда);
	   ChatAlign         — theme / left / center / right;
	   NewestOnTop       — новые сообщения сверху, лента растёт вниз;
	   ChatScale         — масштаб чата, %. */

	var KEEP_SEL = '.messages, .live-events, .fx-oneshot, .fx-canvas, .fx-keep';
	var decor = { obs: null, timer: 0 };

	function markDecor() {
		decor.timer = 0;
		var root = document.getElementById('widget') || document.querySelector('.widget');
		if (!root) return;
		var walk = function (el, depth) {
			for (var c = el.firstElementChild; c; c = c.nextElementSibling) {
				var keep = c.matches && c.matches(KEEP_SEL);
				var holds = !keep && c.querySelector && c.querySelector(KEEP_SEL.replace(', .fx-canvas', ''));
				if (keep) { c.removeAttribute('data-fxd'); continue; }
				if (holds) {
					c.removeAttribute('data-fxd');
					if (depth < 4) walk(c, depth + 1);
					continue;
				}
				if (!c.hasAttribute('data-fxd')) c.setAttribute('data-fxd', '');
			}
		};
		walk(root, 0);
	}

	function queueDecor() {
		if (!decor.timer) decor.timer = setTimeout(markDecor, 120);
	}

	function applyDecor() {
		var vm = fx.vm;
		var off = !!vm && vm.ThemeDecor === false;
		document.documentElement.classList.toggle('fx-nodeco', off);
		if (off) {
			markDecor();
			var root = document.getElementById('widget') || document.querySelector('.widget');
			if (!decor.obs && root && window.MutationObserver) {
				decor.obs = new MutationObserver(queueDecor);
				decor.obs.observe(root, { childList: true, subtree: true });
			}
		} else if (decor.obs) {
			decor.obs.disconnect();
			decor.obs = null;
		}
	}

	/* Сумма доната: поле Amount (API Minichat) или число из текста */
	var CURRENCY_RE = /(\d[\d\s\u00A0]*(?:[.,]\d+)?)\s*(?:₽|руб|р\.|rub|\$|usd|€|eur|грн|₴|₸|тг|uah|kzt|byn)/i;

	function parseAmount(text) {
		text = String(text || '');
		var m = CURRENCY_RE.exec(text) || /(\d[\d\s\u00A0]*(?:[.,]\d+)?)/.exec(text);
		if (!m) return null;
		var n = parseFloat(m[1].replace(/[\s\u00A0]/g, '').replace(',', '.'));
		return isNaN(n) ? null : n;
	}

	function pickAmount(o) {
		if (!o) return null;
		var a = o.Amount != null ? o.Amount : (o.Data && o.Data.Amount != null ? o.Data.Amount : null);
		return a != null && !isNaN(parseFloat(a)) ? parseFloat(a) : null;
	}

	/* Сообщение-донат «тихое»: эффекты выключены или сумма ниже порога */
	function quietDonation(vm, m) {
		if (!vm || !m || m.type || !(m.Donation || (m.Meta && m.Meta.Highlighted))) return false;
		if (vm.DonationEffects === false) return true;
		var min = Number(vm.DonationMinAmount) || 0;
		if (min <= 0) return false;
		var a = pickAmount(m);
		if (a == null) a = parseAmount(plainText(m));
		return a != null && a < min;
	}

	function donationAmount(d) {
		var pick = pickAmount;
		var a = pick(d);
		if (a != null) return a;
		var list = (fx.vm && fx.vm.Messages) || [];
		for (var i = list.length - 1; i >= 0 && i >= list.length - 6; i--) {
			var m = list[i];
			if (!m) continue;
			var isDon = m.Donation || (m.Meta && m.Meta.Highlighted) ||
				(m.type === 'Live' && /donat/i.test(String(m.LiveType || (m.Data && m.Data.LiveType) || '')));
			if (isDon) {
				a = pick(m);
				return a != null ? a : parseAmount(m.type === 'Live' ? (m.EventText || m.Text) : plainText(m));
			}
		}
		return null;
	}

	function donationMuted(d) {
		var vm = fx.vm;
		if (!vm || !d || d.Type !== 'Donation') return false;
		if (vm.DonationEffects === false) return true;
		var min = Number(vm.DonationMinAmount) || 0;
		if (min <= 0) return false;
		var amt = donationAmount(d);
		return amt != null && amt < min;
	}

	/* Обёртка GetAction: заглушённый донат темы видят как обычное сообщение.
	   effects.js подключается после widget.js и до template.js, поэтому
	   обёртки тем (defaultGetAction = GetAction) получают уже наш вариант. */
	(function wrapGetAction() {
		if (typeof window.GetAction !== 'function' || window.GetAction.__fxWrapped) return;
		var orig = window.GetAction;
		var wrapped = function () {
			var d = orig.apply(this, arguments);
			if (!donationMuted(d)) return d;
			var c = {};
			for (var k in d) if (Object.prototype.hasOwnProperty.call(d, k)) c[k] = d[k];
			c.Type = 'Message';
			c.FxMutedDonation = true;
			return c;
		};
		wrapped.__fxWrapped = true;
		window.GetAction = wrapped;
	})();

	var ALIGNS = ['left', 'center', 'right'];

	function applyPlacement() {
		var vm = fx.vm;
		if (!vm) return;
		var root = document.documentElement;
		var al = ALIGNS.indexOf(vm.ChatAlign) >= 0 ? vm.ChatAlign : '';
		for (var i = 0; i < ALIGNS.length; i++)
			root.classList.toggle('fx-align-' + ALIGNS[i], ALIGNS[i] === al);
		root.classList.toggle('fx-newtop', vm.NewestOnTop === true);
		var sc = Number(vm.ChatScale) || 100;
		sc = Math.max(30, Math.min(300, sc));
		root.classList.toggle('fx-scaled', sc !== 100);
		root.style.setProperty('--fx-scale', String(sc / 100));
	}

	function watchUnified(vm) {
		applyDecor();
		applyPlacement();
		if (!vm || typeof vm.$watch !== 'function') return;
		vm.$watch(function () { return vm.ThemeDecor; }, function () { vm.$nextTick(applyDecor); });
		vm.$watch(function () {
			return [vm.ChatAlign, vm.NewestOnTop, vm.ChatScale].join('|');
		}, applyPlacement);
	}

	/* ---------- Готовые палитры (ThemeFX v1.11) ----------
	   ColorScheme: 'theme' — свои цвета из настроек, иначе 'id|Свойство=значение;…'.
	   Пока выбрана палитра, её значения главнее настроек; при возврате на
	   «Свои цвета» прежние значения восстанавливаются. */
	var palette = { orig: {}, applied: {}, keys: [] };

	function parseScheme(v) {
		if (typeof v !== 'string' || v.indexOf('|') < 0) return null;
		var out = {}, n = 0;
		var pairs = v.slice(v.indexOf('|') + 1).split(';');
		for (var i = 0; i < pairs.length; i++) {
			var at = pairs[i].indexOf('=');
			if (at <= 0) continue;
			var val = pairs[i].slice(at + 1);
			out[pairs[i].slice(0, at)] = /^-?\d+(\.\d+)?$/.test(val) ? Number(val) : val;
			n++;
		}
		return n ? out : null;
	}

	function applyPalette() {
		var vm = fx.vm;
		if (!vm) return;
		var map = parseScheme(vm.ColorScheme);
		var k, i;
		// вернуть свойства, которых нет в новой палитре
		for (i = 0; i < palette.keys.length; i++) {
			k = palette.keys[i];
			// значение поменяли снаружи (пользователь в настройках) — это новые «свои цвета»
			if (k in palette.orig && vm[k] !== palette.applied[k]) palette.orig[k] = vm[k];
			if (!map || !(k in map)) {
				if (k in palette.orig) vm[k] = palette.orig[k];
				delete palette.orig[k];
				delete palette.applied[k];
			}
		}
		palette.keys = [];
		var root = document.documentElement;
		root.classList.toggle('fx-pal', !!map);
		// палитра меняет цвет текста — обращения к стримеру красим акцентом, а не цветом темы
		root.classList.toggle('fx-pal-text', !!(map && ('Color' in map || 'BackgroundColor' in map)));
		if (!map) return;
		for (k in map) {
			if (!Object.prototype.hasOwnProperty.call(map, k) || vm[k] === undefined) continue;
			if (!(k in palette.orig)) palette.orig[k] = vm[k];
			if (vm[k] !== map[k]) vm[k] = map[k];
			palette.applied[k] = map[k];
			palette.keys.push(k);
		}
	}

	function watchPalette(vm) {
		applyPalette();
		if (!vm || typeof vm.$watch !== 'function') return;
		vm.$watch(function () {
			var map = parseScheme(vm.ColorScheme), sig = String(vm.ColorScheme);
			// если настройки пришли заново (Minichat обновил свойства) — палитра снова главнее
			if (map) for (var k in map) sig += '|' + vm[k];
			return sig;
		}, applyPalette);
	}

	/* ---------- Значки площадок (ThemeFX v1.8) ----------
	   ServiceIconStyle: badge — белый логотип на плашке цвета площадки,
	   color — логотип цветом площадки, theme — логотип цветом текста темы,
	   original — картинки самого Minichat (Images/<Service>.png).
	   Подменяется только src у <img> внутри .service-icon, поэтому размеры,
	   отступы и фильтры темы (пиксели, ч/б) продолжают работать. */

	var SVC_ICONS = {
		twitch: ['#9146FF', 0, 'M11.571 4.714h1.715v5.143H11.57zm4.715 0H18v5.143h-1.714zM6 0L1.714 4.286v15.428h5.143V24l4.286-4.286h3.428L22.286 12V0zm14.571 11.143l-3.428 3.428h-3.429l-3 3v-3H6.857V1.714h13.714Z'],
		youtube: ['#FF0000', 0, 'M23.498 6.186a3.016 3.016 0 0 0-2.122-2.136C19.505 3.545 12 3.545 12 3.545s-7.505 0-9.377.505A3.017 3.017 0 0 0 .502 6.186C0 8.07 0 12 0 12s0 3.93.502 5.814a3.016 3.016 0 0 0 2.122 2.136c1.871.505 9.376.505 9.376.505s7.505 0 9.377-.505a3.015 3.015 0 0 0 2.122-2.136C24 15.93 24 12 24 12s0-3.93-.502-5.814zM9.545 15.568V8.432L15.818 12l-6.273 3.568z'],
		youtubeshorts: ['#FF0000', 0, 'm18.931 9.99-1.441-.601 1.717-.913a4.48 4.48 0 0 0 1.874-6.078 4.506 4.506 0 0 0-6.09-1.874L4.792 5.929a4.504 4.504 0 0 0-2.402 4.193 4.521 4.521 0 0 0 2.666 3.904c.036.012 1.442.6 1.442.6l-1.706.901a4.51 4.51 0 0 0-2.369 3.967A4.528 4.528 0 0 0 6.93 24c.725 0 1.437-.174 2.08-.508l10.21-5.406a4.494 4.494 0 0 0 2.39-4.192 4.525 4.525 0 0 0-2.678-3.904ZM9.597 15.19V8.824l6.007 3.184z'],
		vk: ['#0077FF', 0, 'm9.489.004.729-.003h3.564l.73.003.914.01.433.007.418.011.403.014.388.016.374.021.36.025.345.03.333.033c1.74.196 2.933.616 3.833 1.516.9.9 1.32 2.092 1.516 3.833l.034.333.029.346.025.36.02.373.025.588.012.41.013.644.009.915.004.98-.001 3.313-.003.73-.01.914-.007.433-.011.418-.014.403-.016.388-.021.374-.025.36-.03.345-.033.333c-.196 1.74-.616 2.933-1.516 3.833-.9.9-2.092 1.32-3.833 1.516l-.333.034-.346.029-.36.025-.373.02-.588.025-.41.012-.644.013-.915.009-.98.004-3.313-.001-.73-.003-.914-.01-.433-.007-.418-.011-.403-.014-.388-.016-.374-.021-.36-.025-.345-.03-.333-.033c-1.74-.196-2.933-.616-3.833-1.516-.9-.9-1.32-2.092-1.516-3.833l-.034-.333-.029-.346-.025-.36-.02-.373-.025-.588-.012-.41-.013-.644-.009-.915-.004-.98.001-3.313.003-.73.01-.914.007-.433.011-.418.014-.403.016-.388.021-.374.025-.36.03-.345.033-.333c.196-1.74.616-2.933 1.516-3.833.9-.9 2.092-1.32 3.833-1.516l.333-.034.346-.029.36-.025.373-.02.588-.025.41-.012.644-.013.915-.009ZM6.79 7.3H4.05c.13 6.24 3.25 9.99 8.72 9.99h.31v-3.57c2.01.2 3.53 1.67 4.14 3.57h2.84c-.78-2.84-2.83-4.41-4.11-5.01 1.28-.74 3.08-2.54 3.51-4.98h-2.58c-.56 1.98-2.22 3.78-3.8 3.95V7.3H10.5v6.92c-1.6-.4-3.62-2.34-3.71-6.92Z'],
		vkplay: ['#0077FF', 0, 'm9.489.004.729-.003h3.564l.73.003.914.01.433.007.418.011.403.014.388.016.374.021.36.025.345.03.333.033c1.74.196 2.933.616 3.833 1.516.9.9 1.32 2.092 1.516 3.833l.034.333.029.346.025.36.02.373.025.588.012.41.013.644.009.915.004.98-.001 3.313-.003.73-.01.914-.007.433-.011.418-.014.403-.016.388-.021.374-.025.36-.03.345-.033.333c-.196 1.74-.616 2.933-1.516 3.833-.9.9-2.092 1.32-3.833 1.516l-.333.034-.346.029-.36.025-.373.02-.588.025-.41.012-.644.013-.915.009-.98.004-3.313-.001-.73-.003-.914-.01-.433-.007-.418-.011-.403-.014-.388-.016-.374-.021-.36-.025-.345-.03-.333-.033c-1.74-.196-2.933-.616-3.833-1.516-.9-.9-1.32-2.092-1.516-3.833l-.034-.333-.029-.346-.025-.36-.02-.373-.025-.588-.012-.41-.013-.644-.009-.915-.004-.98.001-3.313.003-.73.01-.914.007-.433.011-.418.014-.403.016-.388.021-.374.025-.36.03-.345.033-.333c.196-1.74.616-2.933 1.516-3.833.9-.9 2.092-1.32 3.833-1.516l.333-.034.346-.029.36-.025.373-.02.588-.025.41-.012.644-.013.915-.009ZM6.79 7.3H4.05c.13 6.24 3.25 9.99 8.72 9.99h.31v-3.57c2.01.2 3.53 1.67 4.14 3.57h2.84c-.78-2.84-2.83-4.41-4.11-5.01 1.28-.74 3.08-2.54 3.51-4.98h-2.58c-.56 1.98-2.22 3.78-3.8 3.95V7.3H10.5v6.92c-1.6-.4-3.62-2.34-3.71-6.92Z'],
		kick: ['#53FC19', '#000000', 'M1.333 0h8v5.333H12V2.667h2.667V0h8v8H20v2.667h-2.667v2.666H20V16h2.667v8h-8v-2.667H12v-2.666H9.333V24h-8Z'],
		telegram: ['#26A5E4', 0, 'M11.944 0A12 12 0 0 0 0 12a12 12 0 0 0 12 12 12 12 0 0 0 12-12A12 12 0 0 0 12 0a12 12 0 0 0-.056 0zm4.962 7.224c.1-.002.321.023.465.14a.506.506 0 0 1 .171.325c.016.093.036.306.02.472-.18 1.898-.962 6.502-1.36 8.627-.168.9-.499 1.201-.82 1.23-.696.065-1.225-.46-1.9-.902-1.056-.693-1.653-1.124-2.678-1.8-1.185-.78-.417-1.21.258-1.91.177-.184 3.247-2.977 3.307-3.23.007-.032.014-.15-.056-.212s-.174-.041-.249-.024c-.106.024-1.793 1.14-5.061 3.345-.48.33-.913.49-1.302.48-.428-.008-1.252-.241-1.865-.44-.752-.245-1.349-.374-1.297-.789.027-.216.325-.437.893-.663 3.498-1.524 5.83-2.529 6.998-3.014 3.332-1.386 4.025-1.627 4.476-1.635z'],
		discord: ['#5865F2', 0, 'M20.317 4.3698a19.7913 19.7913 0 00-4.8851-1.5152.0741.0741 0 00-.0785.0371c-.211.3753-.4447.8648-.6083 1.2495-1.8447-.2762-3.68-.2762-5.4868 0-.1636-.3933-.4058-.8742-.6177-1.2495a.077.077 0 00-.0785-.037 19.7363 19.7363 0 00-4.8852 1.515.0699.0699 0 00-.0321.0277C.5334 9.0458-.319 13.5799.0992 18.0578a.0824.0824 0 00.0312.0561c2.0528 1.5076 4.0413 2.4228 5.9929 3.0294a.0777.0777 0 00.0842-.0276c.4616-.6304.8731-1.2952 1.226-1.9942a.076.076 0 00-.0416-.1057c-.6528-.2476-1.2743-.5495-1.8722-.8923a.077.077 0 01-.0076-.1277c.1258-.0943.2517-.1923.3718-.2914a.0743.0743 0 01.0776-.0105c3.9278 1.7933 8.18 1.7933 12.0614 0a.0739.0739 0 01.0785.0095c.1202.099.246.1981.3728.2924a.077.077 0 01-.0066.1276 12.2986 12.2986 0 01-1.873.8914.0766.0766 0 00-.0407.1067c.3604.698.7719 1.3628 1.225 1.9932a.076.076 0 00.0842.0286c1.961-.6067 3.9495-1.5219 6.0023-3.0294a.077.077 0 00.0313-.0552c.5004-5.177-.8382-9.6739-3.5485-13.6604a.061.061 0 00-.0312-.0286zM8.02 15.3312c-1.1825 0-2.1569-1.0857-2.1569-2.419 0-1.3332.9555-2.4189 2.157-2.4189 1.2108 0 2.1757 1.0952 2.1568 2.419 0 1.3332-.9555 2.4189-2.1569 2.4189zm7.9748 0c-1.1825 0-2.1569-1.0857-2.1569-2.419 0-1.3332.9554-2.4189 2.1569-2.4189 1.2108 0 2.1757 1.0952 2.1568 2.419 0 1.3332-.946 2.4189-2.1568 2.4189Z'],
		steam: ['#1B2838', 0, 'M11.979 0C5.678 0 .511 4.86.022 11.037l6.432 2.658c.545-.371 1.203-.59 1.912-.59.063 0 .125.004.188.006l2.861-4.142V8.91c0-2.495 2.028-4.524 4.524-4.524 2.494 0 4.524 2.031 4.524 4.527s-2.03 4.525-4.524 4.525h-.105l-4.076 2.911c0 .052.004.105.004.159 0 1.875-1.515 3.396-3.39 3.396-1.635 0-3.016-1.173-3.331-2.727L.436 15.27C1.862 20.307 6.486 24 11.979 24c6.627 0 11.999-5.373 11.999-12S18.605 0 11.979 0zM7.54 18.21l-1.473-.61c.262.543.714.999 1.314 1.25 1.297.539 2.793-.076 3.332-1.375.263-.63.264-1.319.005-1.949s-.75-1.121-1.377-1.383c-.624-.26-1.29-.249-1.878-.03l1.523.63c.956.4 1.409 1.5 1.009 2.455-.397.957-1.497 1.41-2.454 1.012H7.54zm11.415-9.303c0-1.662-1.353-3.015-3.015-3.015-1.665 0-3.015 1.353-3.015 3.015 0 1.665 1.35 3.015 3.015 3.015 1.663 0 3.015-1.35 3.015-3.015zm-5.273-.005c0-1.252 1.013-2.266 2.265-2.266 1.249 0 2.266 1.014 2.266 2.266 0 1.251-1.017 2.265-2.266 2.265-1.253 0-2.265-1.014-2.265-2.265z', '#66C0F4'],
		facebook: ['#0866FF', 0, 'M9.101 23.691v-7.98H6.627v-3.667h2.474v-1.58c0-4.085 1.848-5.978 5.858-5.978.401 0 .955.042 1.468.103a8.68 8.68 0 0 1 1.141.195v3.325a8.623 8.623 0 0 0-.653-.036 26.805 26.805 0 0 0-.733-.009c-.707 0-1.259.096-1.675.309a1.686 1.686 0 0 0-.679.622c-.258.42-.374.995-.374 1.752v1.297h3.919l-.386 2.103-.287 1.564h-3.246v8.245C19.396 23.238 24 18.179 24 12.044c0-6.627-5.373-12-12-12s-12 5.373-12 12c0 5.628 3.874 10.35 9.101 11.647Z'],
		ok: ['#EE8208', 0, 'M12 0a6.2 6.2 0 0 0-6.194 6.195 6.2 6.2 0 0 0 6.195 6.192 6.2 6.2 0 0 0 6.193-6.192A6.2 6.2 0 0 0 12.001 0zm0 3.63a2.567 2.567 0 0 1 2.565 2.565 2.568 2.568 0 0 1-2.564 2.564 2.568 2.568 0 0 1-2.565-2.564 2.567 2.567 0 0 1 2.565-2.564zM6.807 12.6a1.814 1.814 0 0 0-.91 3.35 11.611 11.611 0 0 0 3.597 1.49l-3.462 3.463a1.815 1.815 0 0 0 2.567 2.566L12 20.066l3.405 3.403a1.813 1.813 0 0 0 2.564 0c.71-.709.71-1.858 0-2.566l-3.462-3.462a11.593 11.593 0 0 0 3.596-1.49 1.814 1.814 0 1 0-1.932-3.073 7.867 7.867 0 0 1-8.34 0c-.318-.2-.674-.29-1.024-.278z'],
		boosty: ['#F15F2C', 0, 'M2.661 14.337 6.801 0h6.362L11.88 4.444l-.038.077-3.378 11.733h3.15c-1.321 3.289-2.35 5.867-3.086 7.733-5.816-.063-7.442-4.228-6.02-9.155M8.554 24l7.67-11.035h-3.25l2.83-7.073c4.852.508 7.137 4.33 5.791 8.952C20.16 19.81 14.344 24 8.68 24h-.127z'],
		qiwidonate: ['#FF8C00', 0, 'M11.064 0C5.17 0 .391 4.778.391 10.673c0 5.895 4.779 10.673 10.674 10.673 1.567 0 3.118-.293 5.398-.31 2.033 0 4.267.714 6.718 2.886.248.217.574-.062.357-.326-2.405-3.056-4.64-3.63-6.873-4.126-2.73-.606-4.126-2.126-5.104-3.817-.186-.341-.28-.279-.295.156-.018.639.03 1.278.14 1.908h-.326a7.066 7.066 0 01-7.06-7.06A7.065 7.065 0 0111.08 3.6a7.064 7.064 0 017.013 7.88c-.528-.093-1.537-.108-2.25-.046-.264.031-.233.155-.031.187 2.327.434 3.925 1.877 4.297 4.499.015.062.093.077.124.03a10.739 10.739 0 001.505-5.476C21.738 4.778 16.96 0 11.064 0zm7.644 15.077a.312.312 0 00-.306.157c-.124.218-.03.636.202 1.009.232.372.45.558.606.558.155 0 .294-.186.232-.667-.03-.264-.186-.868-.59-1.024-.047-.021-.101-.023-.144-.033zm-2.214 1.787c-.217 0-.388.076-.497.216-.279.341-.155.962.28 1.335.186.17.466.263.73.263a.816.816 0 00.635-.278c.249-.342.11-.808-.372-1.211-.248-.217-.527-.325-.776-.325Z'],
	};
	// площадки без логотипа в наборе — аккуратная монограмма
	var SVC_MONO = {
		goodgame: ['#3D7BF0', 'GG'], trovo: ['#19D66B', 'T'], rutube: ['#ED143B', 'R'],
		nuum: ['#7B5CFF', 'N'], peka2: ['#F5A623', 'P'], dlive: ['#FFD300', 'D', '#000000'],
		younow: ['#00C9A7', 'Y'], tango: ['#FF2D55', 'T'], bigo: ['#13C2E8', 'B'],
		donationalerts: ['#F57D07', 'DA'], donatepay: ['#2FA84F', 'DP'], donatty: ['#6C47FF', 'D'],
		donatestream: ['#FF5E5E', 'DS'], streamengine: ['#4B7BEC', 'SE'], oda: ['#8E44AD', 'ODA'],
		minichat: ['#7C5CFF', 'M']
	};
	var SVC_STYLES = ['badge', 'color', 'theme', 'original'];
	var svcCache = {};

	function svcKey(src) {
		var m = /([^\/\\]+)\.png(?:[?#].*)?$/i.exec(String(src || ''));
		if (!m) return '';
		var k = decodeURIComponent(m[1]).toLowerCase().replace(/[^a-z0-9]/g, '');
		return (SVC_ICONS[k] || SVC_MONO[k]) ? k : '';
	}

	function svcGlyph(k, fill, big) {
		var ic = SVC_ICONS[k];
		if (ic) return '<path fill="' + fill + '" d="' + ic[2] + '"/>';
		var t = SVC_MONO[k][1], fs = (t.length > 2 ? 9 : t.length > 1 ? 12.5 : 17) * (big ? 1.3 : 1);
		return '<text x="12" y="12.2" fill="' + fill + '" font-family="Arial Black,Arial,Helvetica,sans-serif" font-weight="900" font-size="' +
			fs + '" text-anchor="middle" dominant-baseline="central" letter-spacing="-.4">' + t + '</text>';
	}

	function svcUri(k, style) {
		var id = k + '|' + style;
		if (svcCache[id]) return svcCache[id];
		var ic = SVC_ICONS[k], mo = SVC_MONO[k];
		var brand = ic ? ic[0] : mo[0], fg = (ic ? ic[1] : mo[2]) || '#FFFFFF';
		var body;
		if (style === 'badge') {
			body = '<rect width="24" height="24" rx="5.5" fill="' + brand + '"/>' +
				(ic ? '<g transform="translate(4.6 4.6) scale(.617)">' + svcGlyph(k, fg) + '</g>' : svcGlyph(k, fg));
		} else if (style === 'color') {
			body = svcGlyph(k, (ic && ic[3]) || brand, true);
		} else {
			body = svcGlyph(k, '#000000', true); // маска для режима theme
		}
		var svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24">' + body + '</svg>';
		return (svcCache[id] = 'data:image/svg+xml,' + encodeURIComponent(svg));
	}

	var SVC_BLANK = 'data:image/svg+xml,' + encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24"/>');

	function svcStyle() {
		var vm = fx.vm, s = vm && vm.ServiceIconStyle;
		return SVC_STYLES.indexOf(s) >= 0 ? s : 'original';
	}

	function tagServiceIcons(force) {
		var style = svcStyle();
		var imgs = document.querySelectorAll('.service-icon img');
		for (var i = 0; i < imgs.length; i++) {
			var img = imgs[i];
			if (img.__fxSvc === style && !force) continue;
			if (img.__fxSrc == null) img.__fxSrc = img.getAttribute('src') || '';
			img.__fxSvc = style;
			var k = svcKey(img.__fxSrc);
			if (!k || style === 'original') {
				img.classList.remove('fx-svc', 'fx-svc-theme');
				img.style.removeProperty('background-color');
				img.style.removeProperty('-webkit-mask-image');
				img.style.removeProperty('mask-image');
				if (img.getAttribute('src') !== img.__fxSrc) img.setAttribute('src', img.__fxSrc);
				continue;
			}
			img.classList.add('fx-svc');
			img.classList.toggle('fx-svc-theme', style === 'theme');
			if (style === 'theme') {
				var mask = 'url("' + svcUri(k, 'theme') + '")';
				img.style.setProperty('-webkit-mask-image', mask);
				img.style.setProperty('mask-image', mask);
				img.setAttribute('src', SVC_BLANK);
				// цвет — как у текста сообщения (если тема не задала --fx-si-color)
				var card = img.closest ? img.closest('.display_message') : null;
				var txt = card && card.querySelector('.text-message');
				var own = window.getComputedStyle(img).getPropertyValue('--fx-si-color').trim();
				if (txt && !own) img.style.backgroundColor = window.getComputedStyle(txt).color;
				else img.style.removeProperty('background-color');
			} else {
				img.style.removeProperty('background-color');
				img.style.removeProperty('-webkit-mask-image');
				img.style.removeProperty('mask-image');
				img.setAttribute('src', svcUri(k, style));
			}
			img.style.opacity = '';
			img.style.display = '';
		}
		document.documentElement.classList.toggle('fx-si-unified', style !== 'original');
	}

	function watchServiceIcons(vm) {
		if (!vm || typeof vm.$watch !== 'function') return;
		var later = function (force) { vm.$nextTick(function () { tagServiceIcons(force); }); };
		vm.$watch(function () {
			var l = vm.Messages || [];
			return l.length + '|' + (l.length ? l[l.length - 1].GUID : '') + '|' + vm.ShowServiceIcons + '|' + vm.Layout;
		}, function () { later(false); });
		vm.$watch(function () { return vm.ServiceIconStyle; }, function () { later(true); });
		later(false);
	}

	/* ---------- Инициализация ---------- */

	function init(vm) {
		// app.mixin вызывает mounted у КАЖДОГО компонента (например, typed-js
		// в Аркаде, DOS и Матрице) — привязываемся только к корневому,
		// иначе настройки читались бы из дочернего компонента, где их нет
		if (vm && vm.$root && vm.$root !== vm) return;
		if (fx.vm && fx.vm === vm) return;
		fx.vm = vm;
		try { watchLayout(vm); } catch (e) {}
		try { watchPerf(vm); } catch (e) {}
		try { watchIdle(vm); } catch (e) {}
		try { watchLiveTypes(vm); } catch (e) {}
		try { watchChat(vm); } catch (e) {}
		try { watchServiceIcons(vm); } catch (e) {}
		try { watchUnified(vm); } catch (e) {}
		try { watchPalette(vm); } catch (e) {}
		var w = ensureWeather();
		if (w) {
			fitCanvas(w.canvas);
			rebuildWeatherParts();
			requestAnimationFrame(weatherLoop);
		}
	}

	window.ThemeFX = {
		init: init,
		action: action,
		burst: burst,
		playSound: playSound,
		HashColor: hashColor,
		applyLayout: applyLayout,
		showIdle: function () { return showIdle(true); },
		hideIdle: hideIdle,
		liveKind: liveKind,
		messageRoles: messageRoles,
		isCommand: isCommand,
		tagMessages: tagMessages,
		tagServiceIcons: tagServiceIcons,
		parseAmount: parseAmount,
		donationMuted: donationMuted,
		markDecor: markDecor,
		applyPalette: applyPalette,
		parseScheme: parseScheme,
		serviceIcon: svcUri,
		LiveLabels: LIVE_LABELS,
		Layouts: LAYOUTS,
		Schemes: SCHEMES,
		_glue: fx,
	};
})();
