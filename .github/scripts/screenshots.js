#!/usr/bin/env node
/*
 * Скриншоты тем для README: docs/screens/<Тема>.jpg
 *
 * 1) запусти превью:   python3 preview/serve.py        (порт 8123)
 * 2) поставь браузер:  npm i puppeteer                 (в любой папке выше репозитория или глобально)
 * 3) сними:            node .github/scripts/screenshots.js [Тема ...]
 *
 * Без аргументов снимает все темы (корневые папки с manifest.json).
 * Переменные: PREVIEW_URL (по умолчанию http://127.0.0.1:8123), WAIT (мс на заполнение ленты).
 * Для эмодзи в системе нужен цветной шрифт эмодзи (например, Noto Color Emoji).
 */
'use strict';
var fs = require('fs');
var path = require('path');

var ROOT = path.join(__dirname, '..', '..');
var OUT = path.join(ROOT, 'docs', 'screens');
var BASE = (process.env.PREVIEW_URL || 'http://127.0.0.1:8123').replace(/\/$/, '');
var WAIT = +process.env.WAIT || 6500;

function sleep(ms) { return new Promise(function (r) { setTimeout(r, ms); }); }

async function launch() {
	try {
		return await require('puppeteer').launch({ headless: true });
	} catch (e) {
		// запасной вариант: puppeteer-core + @sparticuz/chromium
		var chromium = require('@sparticuz/chromium');
		return require('puppeteer-core').launch({ args: chromium.args, executablePath: await chromium.executablePath(), headless: true });
	}
}

function allThemes() {
	return fs.readdirSync(ROOT).filter(function (d) {
		return !d.startsWith('.') && fs.existsSync(path.join(ROOT, d, 'manifest.json'));
	}).sort();
}

(async function () {
	var themes = process.argv.slice(2);
	if (!themes.length) themes = allThemes();
	fs.mkdirSync(OUT, { recursive: true });

	var browser = await launch();
	var page = await browser.newPage();
	await page.setViewport({ width: 1010, height: 640, deviceScaleFactor: 1 });
	var errors = [];
	page.on('pageerror', function (e) { errors.push(e.message); });
	// во всех фреймах: демо-лента без «[Сообщение удалено]» — для витрины
	await page.evaluateOnNewDocument(function () { window.__previewNoDeletion = true; });

	for (var i = 0; i < themes.length; i++) {
		var t = themes[i];
		await page.goto('about:blank');
		await page.goto(BASE + '/preview/index.html#t=' + encodeURIComponent(t), { waitUntil: 'networkidle0' });
		await sleep(WAIT);
		await page.click('#donate');
		await sleep(900);
		await page.click('#live');
		await sleep(1300);
		await page.click('#pause'); // лента на паузе — глитч и конфетти утихают
		await sleep(6500);
		var stage = await page.$('.stage');
		var file = path.join(OUT, t + '.jpg');
		await stage.screenshot({ path: file, type: 'jpeg', quality: 82 });
		console.log('✓ %s  %d КБ', t, Math.round(fs.statSync(file).size / 1024));
	}
	await browser.close();
	if (errors.length) console.log('Ошибки страниц:\n' + errors.join('\n'));
})().catch(function (e) { console.error(e); process.exit(1); });
