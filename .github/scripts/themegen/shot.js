/* Проверочный снимок темы в превью-галерее (для разработки тем).
 * node shot.js <Тема> <out.jpg> ['{"Prop":value}'] [layout|-] [flash|idle]
 *   flash — снимок через 0.9 c после доната (видно эффект доната)
 *   idle  — нажать «Тишина» (подсказка в пустом чате)
 * Нужен запущенный preview/serve.py (PREVIEW_URL, по умолчанию http://127.0.0.1:8123).
 */
var BASE = (process.env.PREVIEW_URL || 'http://127.0.0.1:8123').replace(/\/$/, '');
function sleep(ms) { return new Promise(function (r) { setTimeout(r, ms); }); }

(async function () {
	var a = process.argv.slice(2);
	var theme = a[0], out = a[1], props = JSON.parse(a[2] || '{}'), layout = a[3] && a[3] !== '-' ? a[3] : null, mode = a[4] || '';
	var chromium = require('@sparticuz/chromium');
	var browser = await require('puppeteer-core').launch({ args: chromium.args, executablePath: await chromium.executablePath(), headless: true });
	var page = await browser.newPage();
	await page.setViewport({ width: 1010, height: 640 });
	page.on('pageerror', function (e) { console.log('pageerror:', e.message); });
	page.on('console', function (m) {
		if (m.type() !== 'error') return;
		m.args().forEach(function (h) { h.evaluate(function (e) { return (e && e.stack) || String(e); }).then(function (v) { console.log('console:', v); }).catch(function () {}); });
	});
	await page.evaluateOnNewDocument(function () { window.__previewNoDeletion = true; });
	await page.goto(BASE + '/preview/index.html#t=' + encodeURIComponent(theme), { waitUntil: 'networkidle0' });
	if (layout) {
		await page.select('#layout', layout);
		await sleep(1500);
	}
	var frame = page.frames().find(function (f) { return f.url().indexOf('/themes/' + theme + '/') >= 0; });
	if (Object.keys(props).length)
		await frame.evaluate(function (p) { window.postMessage({ cmd: 'applyMany', values: p }, '*'); }, props);
	await sleep(5500);
	if (mode === 'idle') {
		await page.click('#idle');
		await sleep(2500);
	} else {
		await page.click('#donate');
		if (mode === 'flash') {
			await sleep(900);
		} else {
			await sleep(900);
			await page.click('#live');
			await sleep(1300);
			await page.click('#pause');
			await sleep(5000);
		}
	}
	var stage = await page.$('.stage');
	await stage.screenshot({ path: out, type: 'jpeg', quality: 82 });
	await browser.close();
	console.log('ok');
})().catch(function (e) { console.error(e); process.exit(1); });
