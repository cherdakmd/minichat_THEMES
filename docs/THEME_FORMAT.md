# Формат темы Minichat

Документ описывает устройство тем-оверлеев в этом репозитории. Эталон — тема `Dos/`.

## Файловая структура

```
ИмяТемы/
├── manifest.json        # обязательный: имя, иконка, свойства (настройки в UI)
├── Localization/
│   └── en.lng           # локализация подписей свойств
├── index.html           # шаблон оверлея (Vue 3 + animate.css)
├── style.css            # стили темы
├── icon.svg             # иконка в списке тем (viewBox ~24×24)
├── template.js          # логика темы: mixin с computed/methods, обёртки GetAction
├── fonts/
│   ├── fonts.css        # @font-face
│   └── *.woff2 / *.ttf  # файлы шрифтов
└── (опционально) typed.umd.js, components.js, vue-typed-js.css
                         # инфраструктура эффекта набора текста — копируется из Dos/
```

Подключаемые внешние скрипты/стили (из `index.html`):

```html
<link href="../../Additions/animate.css" rel="stylesheet">   <!-- animate.css 4.x -->
<link rel="stylesheet" href="../../Additions/base-style.css"> <!-- базовые сбросы Minichat -->
<script src="../../Additions/vue.global.js"></script>         <!-- Vue 3 -->
<script src="../../Additions/widget.js"></script>             <!-- контракт чата -->
```

`../../` — это каталог программы Minichat. Пути рассчитаны на установку темы в `Themes/ИмяТемы/`.

## manifest.json

```json
{
  "Icon": "icon.svg",
  "Language": { "Culture": "ru-RU" },
  "Name": "Неон",
  "Properties": {
    "Glow": {
      "Type": "Slider",
      "Label": "Интенсивность свечения",
      "Value": 7,
      "Min": 0,
      "Max": 10
    }
  }
}
```

- `Name` — отображаемое название темы;
- `Icon` — имя файла иконки в папке темы;
- `Language.Culture` — язык подписей по умолчанию (в репозитории `ru-RU`);
- `Properties` — настройки, которые Minichat покажет в UI и подставит в шаблон
  как переменные с теми же именами (`Glow`, `TextSize`, `ShowAvatars`, ...).

### Типы свойств

| Тип | Поля | Пример |
|---|---|---|
| `Slider` | `Value`, `Min`, `Max`, `Step` | размер текста, скорость |
| `Text` | `Value` | текст удалённого сообщения |
| `Toggle` | `Value: true/false` | показывать аватары |
| `Color` | `Value: "#RRGGBB" или #RRGGBBAA` | цвет текста |
| `Font` | — (выбор шрифта в UI) | «Шрифт» |
| `Select` | `Value`, `Enumerate: [{Value, Label}]` | эффект появления (animate.css) |

Файл пишется в UTF-8, отступ — 2 пробела, переводы строк — CRLF, без завершающего переноса.

### Общие свойства, используемые в темах репозитория

- `HideMessages` — скрывать сообщения через N секунд;
- `MaxMessages` — максимум сообщений в оверлее;
- `DeleteMessageText` — текст удалённого сообщения;
- `ShowEffect` / `HideEffect` — классы animate.css для `<transition-group>`;
- `TextSize`, `Font`, `Color` — оформление текста;
- `ShowServiceIcons`, `ShowAvatars`, `ShowBadges` — иконки/аватары/значки;
- `ColorUserName`, `UseColorUserName` — цвет имени и режим «оригинальный цвет»;
- `ShowLive` — показывать Live-события (подписки и т.п.);
- `DisplayConsoleCursor` — консольный курсор (темы «в терминале»).

### Пакет настроек v1.1 (есть во всех темах репозитория)

| Свойство | Тип | Что делает |
|---|---|---|
| `BorderRadius` | Slider 0–30 | скругление краёв карточек/пузырей/строк |
| `BorderWidth` | Slider 0–8 | толщина рамки карточек |
| `BackgroundColor` + `BackgroundOpacity` | Color + Slider | цвет и плотность подложки сообщений (rgba считается в `template.js`) |
| `AccentColor` | Color | акцент: курсор, рамки подсветки, Live-события, время |
| `TextShadow` | Select | тень текста: нет / мягкая / жёсткая (пиксель) / свечение / обводка |
| `TextShadowColor` | Color | цвет тени |
| `ShowTimestamps` | Toggle | показывать время сообщения (`MessageTime(message)`) |
| `Padding` | Slider 0–24 | внутренние отступы сообщений |
| `FontWeight` | Select | обычный / жирный шрифт |
| `LetterSpacing` | Slider 0–6 | межбуквенный интервал (em от базового кегля) |
| `AnimationSpeed` | Slider 100–3000 мс | длительность animate.css-анимаций (через `--animate-duration`) |
| `AvatarSize` | Slider 50–200% | размер аватара |
| `AvatarShape` | Select | круглая / скруглённая / квадратная |
| `MaxWidth` | Slider 40–100% | максимальная ширина блока сообщений |

Механика: `TextStyle` в `template.js` собирает инлайн-стили и CSS-переменные
(`--radius`, `--bg`, `--accent`, `--accent-weak`, `--avsize`, `--avradius`,
`--msgw`, `--maxw`, `--pad`, `--animate-duration`), а `style.css` использует их
с фолбэками, равными внешнему виду темы по умолчанию. Поэтому дефолтные
значения манифеста всегда воспроизводят «родной» вид темы.

Время сообщения: `MessageTime(message)` берёт `message.Time` (Date или ISO-строка),
если поле пришло из чата; иначе фиксирует время первого появления сообщения в оверлее.

## Эффекты v1.2 (ThemeFX)

В каждой теме лежат общие файлы `effects.js` + `effects.css` — библиотека **ThemeFX**:

| Свойство | По умолчанию | Что делает |
|---|---|---|
| `GlitchDonations` | вкл | RGB-split глитч на строках донатов (класс `.fx-glitch` на контейнере) |
| `ShowConfetti` | вкл | залп конфетти с canvas-частиц при донате |
| `EnableSound` | выкл | звук донатов/событий (WebAudio-синтез, без файлов) |
| `SoundVolume` | 70 | громкость |
| `AutoNameColor` | выкл | детерминированный цвет ника по хешу имени — `ThemeFX.HashColor(userName)` |
| `EnableSnow` + `SnowAmount` | выкл / 5 | снегопад на фоне (canvas) |

Темы могут добавлять свои эффекты поверх: Space — звёзды/метеоры/туманность/HUD-таймер
(`EnableStars`, `StarAmount`, `EnableMeteors`, `EnableNebula`, `ShowHud`),
CRT — развёртка/мерцание/выпуклость/OSD/помехи (`ShowScanlines`, `ScreenFlicker`,
`ScreenCurve`, `ShowOsd`, `NoiseOnDonation`), Cyberpunk — глитч-заголовок,
сканлайн-полоса и наклон карточек (`ShowGlitchTitle`, `HeaderText`, `ScanlineSweep`, `SkewRows`).

Подключение в теме:

```html
<link href="effects.css" rel="stylesheet">
<script src="effects.js"></script>
```

```js
// template.js: инициализация + реакция на события чата
mounted: function () {
	if (typeof ThemeFX !== 'undefined')
		ThemeFX.init(this);   // погода на фоне, привязка vm
},
// и в обёртке GetAction:
if (typeof ThemeFX !== 'undefined')
	ThemeFX.action(data);     // конфетти + звук на донатах/событиях
```

Свойство `message.Time`, если чат его передаёт, используется для времени сообщения.

## Режимы раскладки (ThemeFX v1.4)

Общие для всех тем свойства (стоят в манифесте перед `TextSize`):

| Свойство | По умолчанию | Что делает |
|---|---|---|
| `Layout` | `standard` | `standard` — столбик снизу; `vertical` — для Shorts / TikTok / Reels; `ticker` — лента внизу в одну строку; `compact` — плотнее и мельче |
| `VerticalOffset` | 20 | вертикальная раскладка: отступ чата от низа, % высоты (над интерфейсом площадки) |
| `VerticalHeight` | 45 | вертикальная раскладка: максимальная высота чата, % высоты (старые сообщения тают сверху) |

`ThemeFX.init(vm)` следит за этими свойствами и вешает на `<html>` класс
`fx-layout-<режим>` + переменные `--fx-v-bottom` / `--fx-v-height`. Сами правила —
в конце `effects.css`, тема ничего делать не обязана. Они рассчитаны на стандартную
разметку: `#widget` → `.messages` → `.display_message` → карточка (`.div_message`
или `.bubble`) → `.text-message`. Если у темы особая вёрстка, она может уточнить
вид в своём `style.css`, например:

```css
html.fx-layout-ticker .my-card { border-radius: 0; }
html.fx-layout-vertical .my-header { display: none; }
```

Для вертикальной раскладки источник «Браузер» в OBS делают вертикальным, например 1080×1920.

## Производительность и подсказка в тишине (ThemeFX v1.5)

Свойства стоят в манифесте сразу после `VerticalHeight`:

| Свойство | Тип | По умолчанию | Что делает |
|---|---|---|---|
| `MaxFPS` | Select | `"30"` | потолок кадров canvas-эффектов (погода, конфетти, фейерверки): `60`, `30`, `20`, `15`, `0` — без ограничения. Физика считается от реального времени, поэтому скорость частиц одинакова при любом FPS и любой частоте монитора |
| `LightMode` | Toggle | `false` | лёгкий режим: на `<html>` класс `fx-lite`, все бесконечные CSS-анимации ставятся на паузу (через `document.getAnimations()`), `backdrop-filter` выключен, погода — вдвое меньше частиц и не чаще 20 fps, конфетти — 40 %, без тряски экрана |
| `IdlePrompt` | Toggle | `false` | показывать подсказку, если в чате тихо |
| `IdleMinutes` | Slider 1–60 | 5 | через сколько минут без сообщений показать подсказку (Live-события не считаются) |
| `IdleSeconds` | Slider 0–120 | 20 | сколько секунд держать подсказку; `0` — до первого сообщения |
| `IdleTexts` | Text | 5 фраз | фразы через `\|`, показываются по очереди |

Подсказка — это `<div class="live-events fx-idle-box"><div class="live_event fx-idle">…</div></div>`
прямо перед `.messages`, т.е. она выглядит как Live-событие темы и анимируется её `ShowEffect` / `HideEffect`.
Если у темы особый вид для подсказки, его можно задать в `style.css`:

```css
.live_event.fx-idle { opacity: 0.85; }
html.fx-lite .my-heavy-layer { display: none; }   /* что ещё убрать в лёгком режиме */
```

Для отладки: `ThemeFX.showIdle()` / `ThemeFX.hideIdle()`; в онлайн-превью — кнопка «💤 Тишина».

**Разовые эффекты доната.** В лёгком режиме все анимации внутри `.fx-deco` встают на паузу. Если декорация
появляется на время доната (`v-if="FlashOn"`), добавьте ей класс `fx-oneshot` — она проиграется и в лёгком режиме:

```html
<div class="fx-deco fx-oneshot my-stamp" v-if="FlashOn" :key="FlashKey" aria-hidden="true">УРА!</div>
```

## Значки Live-событий (ThemeFX v1.6)

Свойства стоят в манифесте сразу после `ShowLive` (свойства самой темы — за ними):

| Свойство | Тип | По умолчанию | Что делает |
|---|---|---|---|
| `LiveTypeStyle` | Select | `icon` | `icon` — цветной значок типа; `badge` — значок с подписью («Рейд», «Подписка»…); `off` — без значка |
| `LiveTypeColors` | Select | `types` | `types` — свой цвет у каждого типа; `theme` — значок в цвет текста события (так по умолчанию у монохромных тем) |

Разметка Live-события в `index.html`:

```html
<div class="live_event" v-for="event in LiveEvents" v-bind:key="event.GUID" :class="LiveClass(event)"><span class="fx-live-tag"><i></i><b>{{ LiveTag(event) }}</b></span>{{ FormattedMessage(event) }}</div>
```

`LiveClass` / `LiveTag` — глобальные методы, их добавляет `effects.js`. Тип берётся из `LiveType`
события (типы API Minichat: `Follow`, `UnFollow`, `Subscription`, `GiftSubscription`, `Donation`, `Reward`,
`Support`, `Host`, `Raid`, `Winner`, `Custom`, `WatchStreak`), а если поля нет — угадывается по тексту
(«подписк…», «подарил…», «рейд…»). Элемент получает класс `fx-lk-<тип>`: `follow`, `unfollow`, `sub`,
`gift`, `donation`, `reward`, `support`, `raid`, `host`, `winner`, `streak`, `custom`. Цвет и значок —
CSS-переменные `--fx-lc` и `--fx-li` (SVG-маска), их можно переопределить в `style.css` темы:

```css
.fx-lk-raid { --fx-lc: #B22222; }                 /* свой цвет рейда */
.my-theme .fx-live-tag { border-radius: 0; }      /* квадратные плашки */
```

Для отладки: `ThemeFX.liveKind(event)`; в превью — `Demo.trigger('live', 'Raid')` в консоли кадра темы.

## Роли и фильтры чата (ThemeFX v1.7)

Свойства стоят сразу после `LiveTypeColors`:

| Свойство | Тип | По умолчанию | Что делает |
|---|---|---|---|
| `RoleBadges` | Select | `icon` | значки ролей перед ником: `icon` / `label` (с подписью) / `off` |
| `HighlightMentions` | Toggle | `true` | рамка вокруг обращений к стримеру |
| `MentionColor` | Color | акцент темы | цвет рамки |
| `StreamerNames` | Text | пусто | ники стримера через запятую — подсвечиваются и сообщения, где они упомянуты |
| `HideCommands` | Toggle | `false` | убирать сообщения, начинающиеся с `!` (или с флагом `Command` от Minichat) |
| `HideBots` | Toggle | `false` | убирать сообщения ботов |
| `BotNames` | Text | Nightbot, Moobot… | ники ботов через запятую (сверяются с `UserName` и `Meta.Login`) |

Разметку темы менять не нужно — ThemeFX работает со стандартной: `.display_message` с `:id="message.GUID"`,
внутри `.username`. Что он делает:

- отфильтрованные сообщения удаляет из `Messages` до отрисовки;
- перед `.username` вставляет `<span class="fx-role fx-role-owner|mod|vip|first"><i></i><b>Модер</b></span>`
  (цвет и значок — переменные `--fx-rc` и `--fx-ri`), а на `.display_message` ставит `fx-has-role` и `fx-is-<роль>`;
- обращению ставит класс `fx-mention` (рамка — `outline` у `.div_message` / `.bubble`, у тем без карточки —
  у самой строки, класс `fx-nocard`).

Роли — из `Roles` сообщения (`Owner`/`Broadcaster` → стример, `Moderator` → модер, `VIP`), новичок — `Meta.FirstMessage`.
Обращение — `Reply: true` (Minichat так отмечает сообщения владельцу канала) или ник из `StreamerNames` в тексте / `MessageKit` типа `Mention`.

Свой вид в `style.css` темы, например:

```css
.fx-role-mod { --fx-rc: #2E7D32; }
html.fx-mentions .fx-mention .div_message { outline-style: dashed; }
```

## Значки площадок (ThemeFX v1.8)

Свойство `ServiceIconStyle` (Select, сразу после `BotNames`): `badge` — белый логотип на плашке цвета площадки,
`color` — логотип цветом площадки, `theme` — логотип цветом текста сообщения, `original` — картинки Minichat.

ThemeFX находит `<img>` внутри `.service-icon` (стандартная разметка: `<img :src="'../../Images/' + message.Service + '.png'">`),
по имени файла определяет площадку и подменяет `src` на встроенный SVG. Размер, отступы и фильтры темы
(`image-rendering: pixelated`, `grayscale`) продолжают работать — пишите их для `.service-icon img`, как раньше.
Неизвестные площадки остаются с картинкой Minichat. Классы: `img.fx-svc`, в режиме `theme` ещё `fx-svc-theme`
(логотип — маска, цвет — `background-color`; свой цвет можно задать переменной `--fx-si-color`).

```css
.service-icon img.fx-svc { height: 1.2em; }
html .service-icon img.fx-svc-theme { --fx-si-color: var(--accent); }
```

Новое общее свойство во все темы добавляет `python3 .github/scripts/add_shared_prop.py` (см. описание в файле).

## Единые настройки (ThemeFX v1.9)

Во всех темах один набор общих свойств и один порядок групп:
**Чат → Текст и цвета → Карточки → Донаты и события → Роли и фильтры → Особые сообщения → Смайлы → Декор → Звук → Производительность → Настройки темы**
(свои свойства темы — в конце). Порядок, подписи и значения по умолчанию задаёт `.github/scripts/themegen/unify.py`:
`python3 .github/scripts/themegen/unify.py` приводит все темы (свои значения тем не трогает), `--check` — проверка для CI.
Генераторы тем (`common.make_manifest`) вызывают его сами. Префиксы подписей: «Тишина:», «Донат:», «Декор:».

| Свойство | Тип | Что делает |
|---|---|---|
| `ChatAlign` | Select `theme` / `left` / `center` / `right` | выравнивание чата; карточки сжимаются по тексту (`html.fx-align-*`) |
| `NewestOnTop` | Toggle | новые сообщения сверху: `#widget` прижат к верху, `.messages` — `column-reverse` (`html.fx-newtop`) |
| `ChatScale` | Slider 50–200, шаг 5 | масштаб `#widget` через `zoom` (`html.fx-scaled`, `--fx-scale`) |
| `DonationEffects` | Toggle | выкл. — донат приходит обычным сообщением: без конфетти, тряски, глитча, звука и эффектов темы |
| `DonationMinAmount` | Slider 0–5000, шаг 10 | эффекты только от этой суммы (0 — всегда) |
| `ThemeDecor` | Toggle | выкл. — прячет всё в `#widget`, кроме чата (`html.fx-nodeco`) и фоновый слой ThemeFX |
| `EnableSnow`/`SnowAmount`, `EnableStars`/`StarAmount`, `EnableMeteors`, `EnablePetals`/`PetalAmount`, `EnableLeaves`/`LeavesAmount`, `EnableRainfall`/`RainfallAmount`, `EnableBats`/`BatAmount`, `EnableFireworks`/`FireworkRate` | Toggle / Slider 1–10 | фоновый декор ThemeFX (canvas) |

**Как работает порог доната.** `effects.js` подключается после `widget.js` и до `template.js`, поэтому оборачивает `GetAction`
раньше темы: если донат «заглушён», обёртки тем получают `Type: 'Message'` и фирменные эффекты (`FlashOn` и т. п.) не срабатывают.
Сумма — из поля `Amount` (или `Data.Amount`) действия либо последнего доната в `Messages`, иначе — число из текста
(«500 ₽», «1 000 руб», «$5»). Если сумму узнать нельзя, эффекты остаются. Глитч на таких сообщениях снимает класс
`.fx-don-quiet` (ThemeFX ставит его на `.display_message`). Свой обработчик доната в теме ничего дополнительно проверять не должен.

**Особые сообщения и смайлы (ThemeFX v1.10).** Группы «Особые сообщения» (`SpecialAnnouncements`, `AnnouncementColor`,
`SpecialMe` — Select `name` / `italic` / `off`, `SpecialFirst`, `SpecialHighlights`) и «Смайлы» (`BigEmotes`,
`BigEmoteSize` 150–500 %, `MaxEmotes` 0–30, `HideStickers`). ThemeFX ставит на `.display_message` классы по данным
сообщения: `fx-announce` (и вставляет `.fx-ann-tag` первым элементом карточки), `fx-me` (+ переменная `--fx-me-color`),
`fx-first-msg`, `fx-flagged`, `fx-emote-only`, `fx-emoji-only`, `fx-sticker-only`; картинкам в `.text-message` —
`fx-sticker` и `fx-emote-over`. Включённость — классы на `<html>`: `fx-sp-ann`, `fx-sp-me`, `fx-sp-me-name`, `fx-sp-first`,
`fx-sp-flag`, `fx-big-emotes`, `fx-hide-stickers`; высота крупных смайлов — `--fx-emote-h`. Смайлом считается любой `<img>`
в `.text-message`, кроме `.message-image`; служебные элементы печатающихся тем (`.typed-cursor`, `.cursor`, `[aria-hidden]`)
текстом не считаются. Своё оформление пишите под эти классы.

**Палитры темы (ThemeFX v1.11).** Select `ColorScheme` («Палитра темы») — первый в группе «Текст и цвета». Пункт `theme` —
«Свои цвета»; значение остальных пунктов несёт саму палитру: `id|Свойство=значение;Свойство=значение` (например,
`acid|ColorUserName=#B6FF00;AccentColor=#B6FF00;MentionColor=#B6FF00`). ThemeFX присваивает эти значения свойствам vm,
поэтому всё, что тема уже читает из `Color`, `AccentColor`, `BackgroundColor` и т. п., перекрашивается само; прежние значения
запоминаются и возвращаются при выборе «Свои цвета» (если свойство поменяли в настройках, пока палитра включена, — вернётся новое).
В палитре можно задать любое свойство темы, не только цвета (`BackgroundOpacity`, `Tone` у Минимализма). На `<html>` — классы
`fx-pal` (выбрана палитра) и `fx-pal-text` (палитра меняет текст или фон; обращения к стримеру тогда красятся `--accent`,
а не жёстким цветом темы). Палитры описаны в `.github/scripts/themegen/palettes.py`, `unify.py` собирает из них Select;
у тем со своей настройкой `Palette` (Game Boy, Моно, Хохлома) `ColorScheme` нет. Жёсткие цвета в style.css, которые должны
следовать палитре, пишите через `var(--accent, …)`.

**Декор темы.** ThemeFX обходит `#widget` и помечает `data-fxd` каждый элемент, внутри которого нет `.messages` и `.live-events`;
в `html.fx-nodeco` они скрыты вместе с `.fx-deco` (кроме разовых `.fx-oneshot`). Если элемент без чата нужно оставить, дайте ему класс `fx-keep`.
Украшения внутри карточек (шапки снега, сосульки, орнаменты) считаются оформлением сообщений и остаются.

Общие файлы ThemeFX во всех темах одинаковые. Правят их в `Autumn/`, а затем копируют во все темы командой
`python3 .github/scripts/sync_effects.py` (CI проверяет это через `--check`).

## Localization/en.lng

Те же ключи, что и в `Properties`, но со строками-переводами. Поля `Value` не
переводятся, кроме `DeleteMessageText` (объект с `Label` и `Value`). Для
`Select` — объект с `Label` и переведённым `Enumerate`:

```json
{
  "Language": { "Code": "en" },
  "Name": "Neon",
  "Properties": {
    "Glow": "Glow intensity",
    "CardStyle": {
      "Label": "Card style",
      "Enumerate": [{ "Value": "glass", "Label": "Glass" }]
    }
  }
}
```

## Контракт шаблона (widget.js)

Тема — одностраничный Vue 3 шаблон, который Minichat монтирует в `#widget`.
Глобально доступны:

- `Messages` — массив сообщений, поля:
  - `GUID` — уникальный ключ (`v-bind:key`);
  - `Service` — имя сервиса (иконка `../../Images/{Service}.png`);
  - `Avatar.Default` — URL аватара;
  - `badges` — массив значков (`badge.Image.Default`);
  - `UserName`, `Color` — имя и «оригинальный» цвет автора;
  - `Reply` — ответ на сообщение; `Meta.Highlighted` — выделенное (донат и т.п.);
  - `isDeleted` — сообщение удалено (показывать `DeleteMessageText`);
  - `type: "Live"` — служебное событие (показывать при `ShowLive`);
  - текст — через `FormattedMessage(message)`. Это **HTML** (кастомные смайлики
    приходят как `<picture>`/`<img class="emoticon">`), поэтому выводить его нужно
    через `v-html="FormattedMessage(message)"` (или typed.js с `contentType: 'html'`),
    а не через `{{ … }}` — иначе вместо смайликов на оверлее будет сырой HTML-код.
- `NoAvatar(message)` — true, если аватара нет (скрыть элемент `.avatar`);
- `HasSettings` — подключены ли свойства темы;
- значения всех свойств из `manifest.json`.

Анимации появления/исчезновения:

```html
<transition-group
  :enter-active-class="'animate__animated animate__' + ShowEffect"
  :leave-active-class="'animate__animated animate__' + HideEffect">
  <div class="display_message" v-for="m in Messages" v-bind:key="m.GUID">...</div>
</transition-group>
```

### Собственная логика — template.js

Дополнительные вычисляемые поля и методы добавляются через `app.mixin`:

```js
(function () {
	app.mixin({
		computed: {
			ChatMessages: function () {
				return this.Messages.filter(function (m) { return !m.type; });
			},
		},
		methods: { /* ... */ },
	});
})();
```

Можно перехватывать события чата через обёртку `GetAction` (как в Dos/Matrix/Arcade):

```js
var defaultGetAction = GetAction;
GetAction = function () {
	var data = defaultGetAction.apply(this, arguments);
	if (!HasSettings) return;
	switch (data.Type) {
		case "Message": /* ... */ break;
	}
};
```

## Шрифты

Подключаются из `fonts/fonts.css` с `unicode-range` (latin / cyrillic), чтобы
браузер брал нужный сабсет. Семейство задаётся в `:root { --font: ... }` и
переопределяется, если пользователь выбрал шрифт в настройках:

```js
TextStyle: function () {
	var style = { fontSize: this.TextSize / 16 + 'em' };
	if (this.Font) style.fontFamily = this.Font;
	return style;
}
```

## Чек-лист новой темы

1. Скопируй ближайшую по духу тему и переименуй папку.
2. Обнови `Name`, `Icon`, свойства и локализацию (не забудь `en.lng`).
3. Нарисуй `icon.svg` в стиле остальных (24×24, скругление 5).
4. Проверь: сообщения, удалённые сообщения, донаты (`Meta.Highlighted`),
   Live-события (`ShowLive`), отсутствие аватара, кириллица и латиница.
5. `python3 preview/serve.py` — прогони тему в галерее на всех фонах.
6. Формат файлов: UTF-8, JSON — CRLF без завершающего переноса.
7. Добавь тему в список `THEMES` в `preview/index.html` и в `.github/scripts/build_cover.py`,
   затем пересобери баннер: `python3 .github/scripts/build_cover.py`.
8. `python3 .github/scripts/themegen/unify.py` — общие настройки и порядок групп, как во всех темах.
9. `python3 .github/scripts/validate_themes.py` — та же проверка, что в CI.
