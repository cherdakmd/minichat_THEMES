/* Мини-ZIP без сжатия (метод STORE) — для скачивания темы папкой прямо из браузера.
   MiniZip.make([{ name: 'Папка/файл.txt', data: Uint8Array }]) -> Blob (application/zip).
   Имена в UTF-8 (флаг 0x0800) — кириллица в названии папки открывается правильно. */
(function (root) {
	'use strict';

	var TABLE = (function () {
		var t = new Uint32Array(256);
		for (var n = 0; n < 256; n++) {
			var c = n;
			for (var k = 0; k < 8; k++)
				c = c & 1 ? 0xEDB88320 ^ (c >>> 1) : c >>> 1;
			t[n] = c >>> 0;
		}
		return t;
	})();

	function crc32(u8) {
		var c = 0xFFFFFFFF;
		for (var i = 0; i < u8.length; i++)
			c = TABLE[(c ^ u8[i]) & 255] ^ (c >>> 8);
		return (c ^ 0xFFFFFFFF) >>> 0;
	}

	function utf8(s) {
		return new TextEncoder().encode(s);
	}

	function make(entries, when) {
		var d = when || new Date();
		var time = (d.getHours() << 11) | (d.getMinutes() << 5) | (d.getSeconds() >> 1);
		var date = ((Math.max(1980, d.getFullYear()) - 1980) << 9) | ((d.getMonth() + 1) << 5) | d.getDate();
		var parts = [], central = [], offset = 0, csize = 0;

		entries.forEach(function (e) {
			var name = utf8(e.name);
			var data = e.data instanceof Uint8Array ? e.data : utf8(String(e.data));
			var crc = crc32(data), size = data.length;

			var h = new DataView(new ArrayBuffer(30));
			h.setUint32(0, 0x04034b50, true);
			h.setUint16(4, 20, true);
			h.setUint16(6, 0x0800, true);
			h.setUint16(8, 0, true);
			h.setUint16(10, time, true);
			h.setUint16(12, date, true);
			h.setUint32(14, crc, true);
			h.setUint32(18, size, true);
			h.setUint32(22, size, true);
			h.setUint16(26, name.length, true);
			h.setUint16(28, 0, true);
			parts.push(new Uint8Array(h.buffer), name, data);

			var c = new DataView(new ArrayBuffer(46));
			c.setUint32(0, 0x02014b50, true);
			c.setUint16(4, 20, true);
			c.setUint16(6, 20, true);
			c.setUint16(8, 0x0800, true);
			c.setUint16(10, 0, true);
			c.setUint16(12, time, true);
			c.setUint16(14, date, true);
			c.setUint32(16, crc, true);
			c.setUint32(20, size, true);
			c.setUint32(24, size, true);
			c.setUint16(28, name.length, true);
			c.setUint32(42, offset, true);
			central.push(new Uint8Array(c.buffer), name);

			offset += 30 + name.length + size;
			csize += 46 + name.length;
		});

		var end = new DataView(new ArrayBuffer(22));
		end.setUint32(0, 0x06054b50, true);
		end.setUint16(8, entries.length, true);
		end.setUint16(10, entries.length, true);
		end.setUint32(12, csize, true);
		end.setUint32(16, offset, true);
		var all = parts.concat(central, [new Uint8Array(end.buffer)]);
		return typeof Blob !== 'undefined' ? new Blob(all, { type: 'application/zip' }) : all;
	}

	root.MiniZip = { make: make, crc32: crc32 };
})(typeof window !== 'undefined' ? window : globalThis);
