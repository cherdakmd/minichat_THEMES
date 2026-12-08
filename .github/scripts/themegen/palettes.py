"""Готовые палитры тем (v1.15): настройка «Палитра темы» (ColorScheme).

Каждая палитра — набор значений свойств темы. Значение пункта Select хранит
сами цвета: 'id|Color=#…;AccentColor=#…', поэтому effects.js применяет палитру
без отдельного файла в теме. Первый пункт — «Свои цвета» (value 'theme').

Короткие ключи: C — Color, N — ColorUserName, B — BackgroundColor, A — AccentColor
(и MentionColor), S — TextShadowColor; остальные — полные имена свойств.
У GameBoy, Khokhloma и Mono есть своя настройка Palette — им ColorScheme не нужен,
Custom (конструктор) настраивается целиком.
"""

KEYS = {'C': 'Color', 'N': 'ColorUserName', 'B': 'BackgroundColor', 'A': 'AccentColor', 'S': 'TextShadowColor'}
OWN = ('theme', 'Свои цвета (настройки ниже)', 'Own colours (settings below)')


def P(pid, ru, en, **kv):
    return (pid, ru, en, kv)


PALETTES = {
    'Abyss': [
        P('ember', 'Тлеющие угли', 'Embers', C='#F2E6DF', N='#FFD2B8', B='#1A0D0B', A='#FF8A5B'),
        P('void', 'Фиолетовая пустота', 'Violet void', C='#ECE8F6', N='#E3D4FF', B='#120B1F', A='#B69CFF'),
        P('moss', 'Мох', 'Moss', C='#E6F0E6', N='#D8FFD8', B='#0B140F', A='#9FE3A6'),
    ],
    'Agitprop': [
        P('blue', 'Синий плакат', 'Blue poster', C='#10141C', N='#F2F4FF', B='#E6E4D8', A='#1F4FB4'),
        P('green', 'Зелёный плакат', 'Green poster', C='#141A12', N='#F4FFE8', B='#E8E6CF', A='#2E7D32'),
        P('black', 'Чёрно-красный', 'Black & red', C='#F2E8D8', N='#FFF4DC', B='#1A1614', A='#D7261E', S='#000000'),
    ],
    'Arcade': [
        P('cyan', 'Неоновый циан', 'Neon cyan', C='#FFFFFF', N='#3DF5FF', B='#04121A', A='#3DF5FF'),
        P('pink', 'Розовый автомат', 'Pink cabinet', C='#FFFFFF', N='#FF5FD2', B='#16041A', A='#FF5FD2'),
        P('lime', 'Лайм', 'Lime', C='#FFFFFF', N='#A8FF3E', B='#0B1404', A='#A8FF3E'),
    ],
    'Aurora': [
        P('violet', 'Фиолетовое сияние', 'Violet aurora', C='#F2EAFF', N='#D29BFF', B='#140B2E', A='#C77DFF'),
        P('pink', 'Розовый рассвет', 'Pink dawn', C='#FFEAF4', N='#FF9BCB', B='#2A0B22', A='#FF7AB8'),
        P('ice', 'Ледяное', 'Icy', C='#EAF8FF', N='#9FE8FF', B='#071A26', A='#6FD6FF'),
        P('light', 'Светлая', 'Light', C='#1E1B3A', N='#6D28D9', B='#F4F1FF', A='#8B5CF6', S='#FFFFFF'),
    ],
    'Autumn': [
        P('red', 'Багряная', 'Crimson', C='#FFECE6', N='#FF7B6B', B='#3A1214', A='#E8453C'),
        P('gold', 'Золотая', 'Golden', C='#FFF6DE', N='#FFD86B', B='#33280F', A='#F2B731'),
        P('light', 'Светлая', 'Light', C='#3B2414', N='#B5531A', B='#FFF3E0', A='#E07A1F', S='#FFFFFF'),
    ],
    'Blueprint': [
        P('night', 'Ночная синька', 'Night blueprint', C='#EAF4FF', N='#7FD3FF', B='#0A1F44', A='#7FD3FF'),
        P('sepia', 'Сепия', 'Sepia', C='#FFF4E6', N='#FFD9A0', B='#5A3A1A', A='#FFD9A0'),
        P('teal', 'Бирюзовая калька', 'Teal print', C='#EFFFFC', N='#FFE08A', B='#0E5A57', A='#FFE08A'),
        P('paper', 'Белая калька (светлая)', 'White tracing paper (light)', C='#0A1F44', N='#1D4ED8', B='#F4F8FF', A='#1D4ED8', S='#FFFFFF'),
    ],
    'CRT': [
        P('green', 'Зелёный люминофор', 'Green phosphor', C='#B8FFC8', N='#39FF6E', B='#020A04', A='#39FF6E', S='#39FF6E'),
        P('amber', 'Янтарный', 'Amber', C='#FFD9A0', N='#FFB000', B='#0A0602', A='#FFB000', S='#FF9900'),
        P('blue', 'Синий кинескоп', 'Blue tube', C='#DCE8FF', N='#8FB8FF', B='#020614', A='#6FA0FF', S='#3A7BFF'),
    ],
    'Casino': [
        P('red', 'Красное сукно', 'Red felt', B='#5A0F14'),
        P('blue', 'Синее сукно', 'Blue felt', B='#0F2A5A'),
        P('black', 'Чёрный VIP-зал', 'Black VIP room', N='#E9C46A', B='#111111', A='#C9A227'),
    ],
    'Comic': [
        P('blue', 'Синий', 'Blue', N='#1D4ED8', A='#1D4ED8'),
        P('yellow', 'Жёлтые пузыри', 'Yellow bubbles', N='#D62828', A='#D62828', BubbleColor='#FFE45C'),
        P('night', 'Ночной выпуск', 'Night issue', C='#F5F5F5', N='#FFD23F', A='#FFD23F', BubbleColor='#1E1E2A'),
    ],
    'Corporate': [
        P('green', 'Зелёный бренд', 'Green brand', A='#16A34A'),
        P('violet', 'Фиолетовый бренд', 'Violet brand', A='#7C3AED'),
        P('dark', 'Тёмная', 'Dark', C='#E5E7EB', N='#FFFFFF', B='#111827', A='#5B8DEF', S='#000000'),
    ],
    'Cyberpunk': [
        P('cyan', 'Циан', 'Cyan', N='#9AF8FF', B='#050E14', A='#00F0FF'),
        P('magenta', 'Маджента', 'Magenta', N='#FFB3C9', B='#14050C', A='#FF2A6D'),
        P('red', 'Красный', 'Red', N='#FFB0A8', B='#120606', A='#FF3B30'),
    ],
    'Dos': [
        P('blue', 'Синие панели (Norton)', 'Blue panels (Norton)', C='#FFFFFF', N='#FFFF55', B='#0000AA', A='#55FFFF',
          BackgroundOpacity=100),
        P('green', 'Зелёный терминал', 'Green terminal', C='#33FF66', N='#99FFAA', A='#33FF66'),
        P('amber', 'Янтарный терминал', 'Amber terminal', C='#FFB000', N='#FFD27A', A='#FFB000'),
    ],
    'Egypt': [
        P('turquoise', 'Бирюза', 'Turquoise', N='#0E7C7B', A='#14A39A'),
        P('granite', 'Красный гранит', 'Red granite', C='#2A140C', N='#7A1E12', B='#D9B8A0', A='#8B2E1A'),
        P('night', 'Ночь над Нилом', 'Night on the Nile', C='#F2E6C8', N='#7FB2FF', B='#1A1630', A='#E0B84A', S='#000000'),
    ],
    'Electronika': [
        P('blue', 'Голубой экран', 'Blue screen', C='#12202A', N='#12202A', B='#A9C2CF', A='#D9473B'),
        P('yellow', 'Жёлтая подсветка', 'Yellow backlight', C='#242010', N='#242010', B='#D8CF8A', A='#C0392B'),
        P('dark', 'Ночная подсветка', 'Night backlight', C='#B8F0A0', N='#D6FFC4', B='#1E2A1C', A='#FF9A3C', S='#000000'),
    ],
    'Fantasy': [
        P('elven', 'Эльфийская', 'Elven', C='#26301A', N='#1F6B3A', B='#E3E6C4', A='#2E7D4F'),
        P('royal', 'Королевская', 'Royal', N='#2A3F8F', B='#E9DEC0', A='#2A3F8F'),
        P('dark', 'Тёмная магия', 'Dark magic', C='#E8DCC8', N='#C9A0FF', B='#1E1428', A='#9B6BFF', S='#000000'),
    ],
    'Farm': [
        P('spring', 'Весенняя', 'Spring', C='#233016', N='#2E7D32', B='#E6F5C9', A='#7CB342'),
        P('winter', 'Зимняя', 'Winter', C='#1A2633', N='#1E5AA8', B='#E8F1FA', A='#6FA8DC'),
        P('night', 'Ночная', 'Night', C='#F2E8D0', N='#FFC857', B='#2A2140', A='#FFC857', S='#000000'),
    ],
    'Glass': [
        P('rose', 'Розовое стекло', 'Rose glass', N='#FFB3D1', B='#2B1C25', A='#FF6FAE'),
        P('mint', 'Мятное стекло', 'Mint glass', N='#A8FFE0', B='#1B2B27', A='#3DDBB0'),
        P('amber', 'Янтарное стекло', 'Amber glass', N='#FFD9A0', B='#2B231C', A='#FFB347'),
    ],
    'Gzhel': [
        P('cobalt', 'Кобальт', 'Cobalt', C='#001A66', N='#0033CC', B='#FFFFFF', A='#0033CC'),
        P('gold', 'С золотом', 'With gold', A='#C9A227'),
        P('night', 'Ночная гжель', 'Night gzhel', C='#E8EEFF', N='#9DB8FF', B='#0E1F4D', A='#9DB8FF', S='#000000'),
    ],
    'Halloween': [
        P('potion', 'Ведьмино зелье', 'Witch potion', C='#EFFFE6', N='#B6FF5C', B='#0F1A0B', A='#7CFF3A'),
        P('blood', 'Кровавая', 'Blood', C='#FFE9EC', N='#FF6B6B', B='#1A0508', A='#E01E37'),
        P('ghost', 'Призрачная', 'Ghostly', C='#EEF6FF', N='#BFE3FF', B='#0F1420', A='#8FD3FF'),
    ],
    'KillFeed': [
        P('orange', 'Оранжевая команда', 'Orange team', N='#FFB35A', A='#FF7A1A'),
        P('green', 'Зелёная команда', 'Green team', N='#7CFF8A', A='#22C55E'),
        P('violet', 'Фиолетовая команда', 'Violet team', N='#C59BFF', A='#A855F7'),
    ],
    'Lofi': [
        P('night', 'Ночной синий', 'Night blue', C='#EAF1FF', N='#9EC5FF', B='#16213A', A='#9EC5FF'),
        P('matcha', 'Матча', 'Matcha', C='#EEF6E6', N='#B9E3A0', B='#1F2A22', A='#B9E3A0'),
        P('cream', 'Сливочная (светлая)', 'Cream (light)', C='#3A2A30', N='#C0614A', B='#FFF4E6', A='#E08A6A', S='#FFFFFF'),
    ],
    'Manga': [
        P('red', 'Красный акцент', 'Red accent', A='#D62828'),
        P('sepia', 'Сепия', 'Sepia', C='#2A1E12', B='#F3E9D2', A='#2A1E12'),
        P('negative', 'Негатив', 'Negative', C='#F2F2F2', N='#FFFFFF', B='#111111', A='#FF4D4D'),
    ],
    'Matrix': [
        P('red', 'Красная таблетка', 'Red pill', C='#FFE0E0', N='#FF6464', B='#0A0101', A='#FF6464'),
        P('blue', 'Синяя таблетка', 'Blue pill', C='#D6E8FF', N='#3B9BFF', B='#01040A', A='#3B9BFF'),
        P('gold', 'Золотой код', 'Golden code', C='#FFF1C9', N='#FFC400', B='#0A0701', A='#FFC400'),
    ],
    'Messenger': [
        P('violet', 'Фиолетовая', 'Violet', N='#8B5CF6', A='#8B5CF6', OwnBubbleColor='#EDE4FF'),
        P('green', 'Зелёная', 'Green', N='#128C7E', A='#25D366', OwnBubbleColor='#DCF8C6'),
        P('dark', 'Тёмная', 'Dark', C='#F1F1F1', N='#6AB3F3', B='#1F2936', A='#6AB3F3', S='#000000',
          OwnBubbleColor='#2B5278'),
    ],
    'Metro': [
        P('red', 'Красная ветка', 'Red line', A='#E42313'),
        P('green', 'Зелёная ветка', 'Green line', A='#4FB04F'),
        P('dark', 'Ночной вестибюль', 'Night hall', C='#F2F2F2', N='#FFFFFF', B='#1A1A1A', S='#000000'),
    ],
    'Minecraft': [
        P('diamond', 'Алмаз', 'Diamond', N='#55FFFF', A='#55FFFF'),
        P('gold', 'Золото', 'Gold', N='#FFAA00', A='#FFAA00'),
        P('pink', 'Розовый', 'Pink', N='#FF55FF', A='#FF55FF'),
    ],
    'Minimal': [
        P('blue', 'Синий', 'Blue', A='#3B82F6'),
        P('green', 'Зелёный', 'Green', A='#22C55E'),
        P('yellow', 'Жёлтый', 'Yellow', A='#FACC15'),
        P('light', 'Светлая', 'Light', C='#111827', N='#111827', B='#FFFFFF', A='#3B82F6', S='#FFFFFF', BackgroundOpacity=92, Tone='dark'),
    ],
    'Neon': [
        P('cyan', 'Бирюзовый', 'Cyan', N='#00F0FF', A='#00F0FF'),
        P('acid', 'Кислотный', 'Acid', N='#B6FF00', A='#B6FF00'),
        P('sunset', 'Оранжевый закат', 'Orange sunset', N='#FF8A00', A='#FF8A00'),
    ],
    'Neubrutalism': [
        P('pink', 'Розовый', 'Pink', B='#FF90E8'),
        P('mint', 'Мятный', 'Mint', B='#7DF9C2'),
        P('blue', 'Голубой', 'Blue', B='#8FD3FF'),
        P('dark', 'Тёмная', 'Dark', C='#F5F5F5', N='#FFE14D', B='#222222', A='#FF90E8'),
    ],
    'NewYear': [
        P('red', 'Красный', 'Red', B='#3A0D12', S='#1A0508'),
        P('fir', 'Ёлочный', 'Fir green', B='#0D2A1A', S='#04140B'),
        P('silver', 'Серебро', 'Silver', N='#DDE6F0', B='#1A2233', A='#DDE6F0'),
        P('snow', 'Снежная (светлая)', 'Snowy (light)', C='#1A2233', N='#B91C1C', B='#F4F8FF', A='#B91C1C', S='#FFFFFF'),
    ],
    'Newspaper': [
        P('blue', 'Синий акцент', 'Blue accent', A='#1D4E89'),
        P('pink', 'Розовая бумага', 'Pink paper', B='#FCE8D8', A='#8B1E3F'),
        P('night', 'Ночной выпуск', 'Night edition', C='#E8E2D4', N='#FFFFFF', B='#161616', A='#E63946', S='#000000'),
    ],
    'Noir': [
        P('blue', 'Неоновый синий', 'Neon blue', A='#2F80ED'),
        P('gold', 'Золото', 'Gold', A='#C9A227'),
        P('sepia', 'Сепия', 'Sepia', C='#EADBC4', N='#FFF1D6', B='#1E1710', A='#B5893C'),
    ],
    'Notebook': [
        P('pencil', 'Карандаш', 'Pencil', C='#3A3A3A', N='#111111', A='#555555'),
        P('green', 'Зелёная ручка', 'Green pen', C='#1E6B3A', N='#1F3A93', A='#1F3A93'),
        P('violet', 'Фиолетовая ручка', 'Violet pen', C='#5B2A86'),
        P('chalk', 'Школьная доска (тёмная)', 'Chalkboard (dark)', C='#F2F2F2', N='#FFE08A', B='#1F3A2C', A='#FFE08A', S='#000000'),
    ],
    'Ocean': [
        P('deep', 'Глубина', 'The deep', N='#5FB8FF', B='#04162B', A='#3BA0FF'),
        P('tropic', 'Тропики', 'Tropics', N='#7CFFD9', B='#0B4F4A', A='#2EE6B6'),
        P('coral', 'Коралловый риф', 'Coral reef', C='#FFF0EC', N='#FF9E8A', B='#2A1438', A='#FF7A6B'),
        P('light', 'Светлая (лагуна)', 'Light (lagoon)', C='#0B2A3A', N='#0369A1', B='#E6F6FF', A='#0EA5E9', S='#FFFFFF'),
    ],
    'Panelka': [
        P('brick', 'Кирпичная', 'Brick', B='#C9A08A', A='#8E2B1E'),
        P('mint', 'Мятная', 'Mint', B='#B5CBB7', A='#2E6B4A'),
        P('night', 'Вечер', 'Evening', C='#E6E2D8', N='#F2EEE4', B='#2B2D33', A='#F2C14E', S='#000000'),
    ],
    'PixelRPG': [
        P('blue', 'Синее окно', 'Blue window', B='#1A2A8A'),
        P('red', 'Красное окно', 'Red window', B='#5A0F14'),
        P('forest', 'Лесное окно', 'Forest window', B='#0F3A1A'),
    ],
    'Racing': [
        P('blue', 'Синяя команда', 'Blue team', N='#9CC2FF', A='#1E5BFF'),
        P('green', 'Зелёная команда', 'Green team', N='#B8FF6B', A='#00A651'),
        P('papaya', 'Папайя', 'Papaya', N='#FFC680', A='#FF8000'),
        P('light', 'Светлая', 'Light', C='#111111', N='#E10600', B='#F2F2F2', A='#E10600', S='#FFFFFF'),
    ],
    'Sakura': [
        P('matcha', 'Матча', 'Matcha', C='#2F3A28', N='#4E8A3A', A='#6BAA4E', S='#DDEED0'),
        P('plum', 'Слива', 'Plum', C='#3A1F3A', N='#8E3A8A', A='#8E3A8A', S='#E9C8E9'),
        P('night', 'Ночная сакура', 'Night sakura', C='#FBE6EF', N='#FF9EC0', B='#1E1020', A='#FF9EC0', S='#3A1028'),
    ],
    'Sandbox': [
        P('nether', 'Незер', 'Nether', N='#FFB35A', B='#4A1010', A='#FFB35A', S='#1A0505'),
        P('end', 'Энд', 'The End', N='#E8D5FF', B='#1E1030', A='#C89BFF', S='#0A0514'),
        P('forest', 'Лес', 'Forest', N='#C9FF6B', B='#1E4A22', A='#C9FF6B', S='#0A1A0C'),
    ],
    'Space': [
        P('mars', 'Марс', 'Mars', B='#140805', A='#FF7A45', S='#C2410C'),
        P('nebula', 'Туманность', 'Nebula', B='#0C0614', A='#D08CFF', S='#8B3DFF'),
        P('sun', 'Солнечная', 'Solar', B='#141005', A='#FFD34D', S='#E0A800'),
    ],
    'SplitFlap': [
        P('green', 'Зелёное табло', 'Green board', C='#F2FFF2', A='#39D353'),
        P('orange', 'Оранжевое табло', 'Orange board', C='#FFF6E8', A='#FF8A00'),
        P('white', 'Белое табло', 'White board', C='#111111', N='#333333', B='#EDEDED', A='#D62828', S='#FFFFFF'),
    ],
    'Stadium': [
        P('night', 'Вечерний матч', 'Night game', B='#0E2A44'),
        P('red', 'Красно-белые', 'Red & white', B='#8E1B1B'),
        P('blue', 'Сине-белые', 'Blue & white', B='#1B3F8E'),
    ],
    'Steampunk': [
        P('copper', 'Медь', 'Copper', N='#E8895A', A='#D9733B'),
        P('verdigris', 'Патина', 'Verdigris', C='#E3F0E8', N='#7CC9B0', B='#14231F', A='#5FB49C'),
        P('iron', 'Чугун', 'Cast iron', C='#EDEDED', N='#C9C9CF', B='#1C1C1E', A='#A8A8B3'),
        P('parchment', 'Пергамент (светлая)', 'Parchment (light)', C='#3A2414', N='#8B4513', B='#EAD9B5', A='#B5651D', S='#FFFFFF'),
    ],
    'Summer': [
        P('sunset', 'Закат', 'Sunset', C='#5A2A12', N='#E8453C', B='#FFF1E0', A='#FF8A3D'),
        P('tropic', 'Тропики', 'Tropics', C='#0B4F4A', N='#00A86B', A='#00C9A7'),
        P('night', 'Летняя ночь', 'Summer night', C='#E8F6FF', N='#FFB35A', B='#0B1E33', A='#4FD1FF', S='#000000'),
    ],
    'Tactical': [
        P('amber', 'Янтарный HUD', 'Amber HUD', C='#FFE9C2', N='#FFB000', B='#1A1206', A='#FFB000', S='#4D3300'),
        P('cyan', 'Циан', 'Cyan', C='#D2F6FF', N='#4FE3FF', B='#06161A', A='#4FE3FF', S='#0E3D4D'),
        P('red', 'Красная тревога', 'Red alert', C='#FFD9D9', N='#FF5A5A', B='#1A0808', A='#FF5A5A', S='#4D1212'),
    ],
    'Valentine': [
        P('lavender', 'Лаванда', 'Lavender', C='#3E2266', N='#8A4FD8', B='#F4EEFF', A='#8A4FD8'),
        P('peach', 'Персик', 'Peach', C='#6B2A1F', N='#FF6B4A', B='#FFF3EA', A='#FF6B4A'),
        P('night', 'Вечерняя', 'Evening', C='#FFE3EE', N='#FF6F9C', B='#2A0B18', A='#FF6F9C', S='#000000'),
    ],
    'Vaporwave': [
        P('cyan', 'Циан', 'Cyan', N='#01CDFE', A='#01CDFE'),
        P('mint', 'Мята', 'Mint', N='#05FFA1', A='#05FFA1'),
        P('violet', 'Фиолет', 'Violet', N='#B967FF', A='#B967FF'),
    ],
    'WildWest': [
        P('night', 'Ночь в прерии', 'Prairie night', N='#FFB35A', B='#1F2238', A='#FFB35A'),
        P('sheriff', 'Шериф (серебро)', 'Sheriff (silver)', N='#E3E6EA', B='#3A3A3A', A='#C9CED6'),
        P('canyon', 'Каньон', 'Canyon', N='#FFE0A0', B='#8E3B1E', A='#FFE0A0'),
        P('poster', 'Плакат «Разыскивается» (светлая)', 'Wanted poster (light)', C='#3A2414', N='#7A2E12', B='#E8D3A8', A='#8B4513', S='#FFFFFF'),
    ],
    'Windows95': [
        P('teal', 'Бирюзовая', 'Teal', N='#008080', A='#008080'),
        P('maroon', 'Бордовая', 'Maroon', N='#800000', A='#800000'),
        P('contrast', 'Высокая контрастность', 'High contrast', C='#FFFFFF', N='#FFFF00', B='#000000', A='#00FFFF'),
    ],
    'Winter': [
        P('polar', 'Полярная ночь', 'Polar night', N='#9DFFCB', B='#0B1A24', A='#7CFFCB'),
        P('rowan', 'Рябина', 'Rowan', N='#FF9EA8', B='#2A0F18', A='#FF6B7A'),
        P('light', 'Светлая', 'Light', C='#0E2A4A', N='#2A6FB0', B='#F2F8FF', A='#2A6FB0', S='#FFFFFF'),
    ],
}


def scheme_value(pid, kv, props):
    """Значение пункта Select: 'id|Свойство=значение;…' (только свойства, которые есть в теме)."""
    parts = []
    for k, v in kv.items():
        name = KEYS.get(k, k)
        if name in props:
            parts.append('%s=%s' % (name, v))
        if k == 'A' and 'MentionColor' in props:
            parts.append('MentionColor=%s' % v)
    return pid + '|' + ';'.join(parts)


def scheme_prop(theme, props):
    """(manifest, en) для ColorScheme темы или None."""
    pals = PALETTES.get(theme)
    if not pals:
        return None
    enum = [{'Value': OWN[0], 'Label': OWN[1]}]
    enum_en = [{'Value': OWN[0], 'Label': OWN[2]}]
    for pid, ru, en, kv in pals:
        val = scheme_value(pid, kv, props)
        enum.append({'Value': val, 'Label': ru})
        enum_en.append({'Value': val, 'Label': en})
    return ({'Type': 'Select', 'Label': 'Палитра темы', 'Value': OWN[0], 'Enumerate': enum},
            {'Label': 'Theme palette', 'Enumerate': enum_en})
