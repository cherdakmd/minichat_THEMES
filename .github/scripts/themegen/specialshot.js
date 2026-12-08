/* Снимок темы с особыми сообщениями: объявление, /me, новичок, смайлы, стикер, выделение Minichat.
   node specialshot.js <Тема> <out.jpg> ['{"Свойство":значение}']
   Нужен запущенный preview/serve.py (порт 8123) и окружение как у shot.js. */
var BASE = process.env.PREVIEW_BASE || 'http://127.0.0.1:8123';
function sleep(ms) { return new Promise(function (r) { setTimeout(r, ms); }); }
(async function () {
	var a = process.argv.slice(2), theme = a[0], out = a[1], props = JSON.parse(a[2] || '{}');
	var chromium = require('@sparticuz/chromium');
	var browser = await require('puppeteer-core').launch({ args: chromium.args, executablePath: await chromium.executablePath(), headless: true });
	var page = await browser.newPage();
	await page.setViewport({ width: 760, height: 700 });
	page.on('pageerror', function (e) { console.log('pageerror:', e.message); });
	await page.evaluateOnNewDocument(function () { window.__previewNoDeletion = true; });
	await page.goto(BASE + '/themes/' + theme + '/index.html', { waitUntil: 'networkidle0' });
	await sleep(1200);
	await page.evaluate(function (p) {
		window.postMessage({ cmd: 'pause', value: true }, '*');
		window.postMessage({ cmd: 'clear' }, '*');
		window.postMessage({ cmd: 'applyMany', values: Object.assign({ MaxMessages: 10, HideMessages: 0 }, p) }, '*');
	}, props);
	await sleep(500);
	await page.evaluate(function () {
		function em(c, t) {
			var s = 'data:image/svg+xml;utf8,' + encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" width="56" height="56"><rect width="56" height="56" rx="12" fill="' + c +
				'"/><text x="28" y="38" font-size="26" font-family="sans-serif" font-weight="bold" fill="#fff" text-anchor="middle">' + t + '</text></svg>');
			return '<picture><source srcset="' + s + '" /><img class="emoticon" src="' + s + '" /></picture>';
		}
		var st = 'data:image/svg+xml;utf8,' + encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" width="120" height="120"><circle cx="60" cy="60" r="56" fill="#FF8C42"/></svg>');
		var n = 0;
		function base(name, txt, meta, extra) {
			return Object.assign({ GUID: 's-' + (n++) + '-' + Date.now(), Time: new Date().toISOString(), Service: 'twitch', Avatar: { Default: '' }, badges: [], Roles: [],
				UserName: name, Color: '#4FC3F7', Reply: false, Meta: Object.assign({ Highlighted: false }, meta), isDeleted: false, Text: txt }, extra || {});
		}
		[
			base('Модератор', 'Розыгрыш в 20:00 — пишите !участвую', { Announcement: true }, { Roles: ['Moderator'], Color: '#22C55E' }),
			base('Котик', 'машет всем рукой', { Me: true }, { Color: '#FF69B4' }),
			base('Новенький', 'Привет! Я тут впервые', { FirstMessage: true }),
			base('Смайлер', ':a: :b: :c:', {}, { FormattedText: em('#8338EC', 'GG') + ' ' + em('#06D6A0', 'xD') + ' ' + em('#EF476F', '&lt;3') }),
			base('Много', 'смайлы', {}, { FormattedText: 'ахах ' + em('#FFB703', '1') + em('#FFB703', '2') + em('#FFB703', '3') + em('#FFB703', '4') + em('#FFB703', '5') }),
			base('Стикер', '', {}, { FormattedText: '<img src="' + st + '">', MessageKit: [{ Type: 'Sticker', Data: { Image: { Default: st } } }] }),
			base('Фраза', 'а где розыгрыш?', {}, { Flags: { Highlights: ['Phrase'] } }),
		].forEach(function (m) { Demo.pushMessage(m); });
	});
	await sleep(2500);
	console.log(JSON.stringify(await page.evaluate(function () {
		return [].map.call(document.querySelectorAll('.display_message'), function (e) {
			var u = e.querySelector('.username');
			return (u ? u.textContent : '?') + '[' + e.className.replace(/display_message|fx-nocard/g, '').trim() + ']';
		}).join(' ');
	})));
	await page.screenshot({ path: out, type: 'jpeg', quality: 85 });
	await browser.close();
})().catch(function (e) { console.error(e); process.exit(1); });
