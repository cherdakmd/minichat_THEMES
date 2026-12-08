/* ============================================================
   ThemeFX v1.7 — общая библиотека эффектов тем Minichat
   Конфетти, глитч, ЗВУКОВЫЕ СХЕМЫ (WebAudio, без файлов),
   погода на фоне: снег / звёзды / метеоры / летучие мыши /
   фейерверки, авто-цвет ника по хешу имени,
   РЕЖИМЫ РАСКЛАДКИ (Layout): обычная / вертикальная (Shorts,
   TikTok) / лента в одну строку / компактная,
   ОГРАНИЧЕНИЕ FPS и ЛЁГКИЙ РЕЖИМ для слабых ПК,
   ПОДСКАЗКИ В ТИШИНЕ («чат пуст — напишите!»),
   ТИП LIVE-СОБЫТИЯ: значок и цвет (фоллов, подписка, подарок, рейд…),
   РОЛИ И ФИЛЬТРЫ ЧАТА: значки стримера / модератора / VIP / новичка,
   подсветка обращений к стримеру, скрытие !команд и ботов.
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

		e.parts = parts;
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
			active = starsOn || snowOn || batsOn || petalsOn || fireworksOn;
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
			var have = { star: 0, snow: 0, bat: 0, petal: 0 };
			for (var q = 0; q < e.parts.length; q++) {
				have[e.parts[q].kind]++;
			}
			if (have.star !== nStars || have.snow !== nSnow || have.bat !== nBats || have.petal !== nPetals) rebuildWeatherParts();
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
		vm.$watch(function () { return String(vm.StreamerNames || ''); }, function () { tagMessages(true); });
		pruneMessages();
		vm.$nextTick(function () { tagMessages(false); });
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
		LiveLabels: LIVE_LABELS,
		Layouts: LAYOUTS,
		Schemes: SCHEMES,
		_glue: fx,
	};
})();
