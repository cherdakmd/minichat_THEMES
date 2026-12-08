/* Снимок темы с заданной лентой: роли, обращения, команды, площадки.
   node chatshot.js <Тема> <out.jpg> ['{"Свойство":значение}']
   Нужен запущенный preview/serve.py (порт 8123) и окружение как у shot.js. */
var BASE = process.env.PREVIEW_BASE || 'http://127.0.0.1:8123';
function sleep(ms) { return new Promise(function (r) { setTimeout(r, ms); }); }
(async function () {
	var a = process.argv.slice(2), theme = a[0], out = a[1], props = JSON.parse(a[2] || '{}');
	var chromium = require('@sparticuz/chromium');
	var browser = await require('puppeteer-core').launch({ args: chromium.args, executablePath: await chromium.executablePath(), headless: true });
	var page = await browser.newPage();
	await page.setViewport({ width: 760, height: 640 });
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
	var msgs = [
		['Ded_Workshop', ['Owner'], {}, 'Всем привет, начинаем стрим!', '#FF6B6B', 'twitch'],
		['Мария', ['Moderator'], {}, 'Не спамим, пожалуйста', '#FF8C42', 'youtube'],
		['ProstoMax', ['VIP'], {}, 'Го катку!', '#7EE787', 'vkplay'],
		['Новенький', [], { FirstMessage: true }, 'Всем привет, я тут впервые', '#A0E548', 'kick'],
		['NightOwl', [], {}, '@стример как настроение?', '#4FC3F7', 'telegram', true],
		['l33t_h4x0r', [], {}, 'dedworkshop, ты лучший', '#FFD700', 'rutube'],
		['xX_Kotik_Xx', [], {}, '!discord', '#FF69B4', 'trovo'],
		['Nightbot', ['Moderator'], { Login: 'nightbot' }, 'Наш Discord: discord.gg/stream', '#8E8E9A', 'goodgame'],
	];
	for (var i = 0; i < msgs.length; i++) {
		await page.evaluate(function (m, i) {
			Demo.pushMessage({ GUID: 'chk-' + i + '-' + Date.now(), Time: new Date().toISOString(), Service: m[5],
				Avatar: { Default: '' }, badges: [], Roles: m[1], UserName: m[0], Color: m[4], Reply: !!m[6],
				Meta: Object.assign({ Highlighted: false }, m[2]), isDeleted: false, Text: m[3] });
		}, msgs[i], i);
		await sleep(250);
	}
	await sleep(2200);
	console.log(await page.evaluate(function () {
		return [].map.call(document.querySelectorAll('.display_message'), function (e) {
			var n = e.querySelector('.username'), s = e.querySelector('.service-icon img');
			return (n ? n.textContent : '?') + '[' + e.className.replace('display_message', '').trim() + (s ? ' svc:' + s.className : '') + ']';
		}).join(' | ');
	}));
	await page.screenshot({ path: out, type: 'jpeg', quality: 85 });
	await browser.close();
})().catch(function (e) { console.error(e); process.exit(1); });
