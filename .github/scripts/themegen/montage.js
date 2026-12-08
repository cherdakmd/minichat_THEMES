/* Склейка снимков в сетку (для проверки и картинок в docs/).
 * node montage.js <out.jpg> <колонок> <файлы…>   (ширина ячейки — env CELL, по умолчанию 480) */
var fs = require('fs');
function sleep(ms) { return new Promise(function (r) { setTimeout(r, ms); }); }
(async function () {
	var a = process.argv.slice(2), out = a[0], cols = +a[1], files = a.slice(2), w = +(process.env.CELL || 480);
	var chromium = require('@sparticuz/chromium');
	var b = await require('puppeteer-core').launch({ args: chromium.args, executablePath: await chromium.executablePath(), headless: true });
	var p = await b.newPage();
	await p.setViewport({ width: cols * (w + 4), height: 100 });
	await p.setContent('<body style="margin:0;background:#111"><div id="g" style="display:inline-grid;grid-template-columns:repeat(' + cols + ',' + w + 'px);gap:4px">' +
		files.map(function (f) { return '<img style="width:' + w + 'px;display:block" src="data:image/jpeg;base64,' + fs.readFileSync(f).toString('base64') + '">'; }).join('') + '</div></body>');
	await sleep(300);
	await (await p.$('#g')).screenshot({ path: out, type: 'jpeg', quality: 85 });
	await b.close();
	console.log('ok');
})().catch(function (e) { console.error(e); process.exit(1); });
