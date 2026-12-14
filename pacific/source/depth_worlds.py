"""Два авторских набора вопросов. Группы идут от частых ответов к редким."""

PACK = {
    "games": [
        (
            "games_runs",
            "Назови игру, где между забегами открываются новые предметы или герои",
            "После гибели забег окончен, но в будущих попытках есть что-то новое.",
            "Hades~Хейдес~Хадес~Аид|Dead Cells~Дед Селлс~Дэд Селс~Мёртвые клетки|The Binding of Isaac~Binding of Isaac~Айзек~Исаак~TBOI",
            "Vampire Survivors~Вампир Сурвайворс~Вампиры|Hades II~Hades 2~Хейдес 2~Хадес 2|Enter the Gungeon~Ганжен~Энтер зе Ганжен~Ганджон|Risk of Rain 2~Риск оф Рейн 2~RoR2",
            "Slay the Spire~Слей зе Спайр~Слэй зе Спайр~STS|Brotato~Бротато|The Binding of Isaac Rebirth~Isaac Rebirth~Айзек Ребёрт~Айзек Реберс|Balatro~Балатро",
            "Rogue Legacy~Рог Легаси~Роуг Легаси|Risk of Rain~Риск оф Рейн~RoR|Spelunky~Спеланки~Спелунки|Nuclear Throne~Ядерный трон~Нуклеар Трон",
            "Halls of Torment~Залы мучений~Холлс оф Тормент|Spelunky 2~Спеланки 2~Спелунки 2|Tiny Rogues~Тайни Роугс|Wizard of Legend~Визард оф Ледженд",
        ),
        (
            "games_rewind",
            "В какой игре можно вручную отмотать события назад, не загружая сейв?",
            "Вспомни и приключения со временем, и гонки, где дают переиграть поворот.",
            "Life Is Strange~Лайф из Стрендж~Лайф из Стрейндж~LiS|Prince of Persia The Sands of Time~Пески времени~Принц Персии Пески времени~Принц Персии~Sands of Time|Forza Horizon 5~Форза Хорайзон 5~Форза 5~FH5",
            "Braid~Брейд~Брэйд|Forza Horizon 4~Форза Хорайзон 4~Форза 4~FH4|Prince of Persia Warrior Within~Warrior Within~Схватка с судьбой~Принц Персии Схватка с судьбой",
            "Race Driver GRID~GRID~Грид~Рейс Драйвер Грид|Prince of Persia The Two Thrones~The Two Thrones~Два трона~Принц Персии Два трона|DiRT 3~Дирт 3|Forza Horizon 3~Форза Хорайзон 3~FH3",
            "GRID 2~Грид 2|Forza Motorsport 3~Форза Моторспорт 3~FM3|Prince of Persia The Forgotten Sands~Забытые пески~The Forgotten Sands|Forza Horizon 2~Форза Хорайзон 2~FH2",
            "Blinx The Time Sweeper~Blinx~Блинкс|Colin McRae DiRT 2~DiRT 2~Дирт 2|GRID Autosport~Грид Автоспорт|Forza Motorsport 4~Форза Моторспорт 4~FM4",
        ),
        (
            "games_angling",
            "Назови игру, в которой персонаж может ловить рыбу удочкой",
            "Рыбалка бывает и на пиксельной ферме, и на Диком Западе, и в большой RPG.",
            "Minecraft~Майнкрафт~Майн|Stardew Valley~Стардью Валли~Стардью~Стардью Вэлли|Red Dead Redemption 2~RDR2~РДР2~Ред Дед Редемпшен 2|Terraria~Террария",
            "Genshin Impact~Геншин~Геншин Импакт|World of Warcraft~WoW~Вов~Ворлд оф Варкрафт|The Sims 4~Sims 4~Симс 4|Animal Crossing New Horizons~ACNH~Нью Хорайзонс",
            "Far Cry 5~Фар Край 5~FC5|Sea of Thieves~Море воров~Си оф Тивс~SoT|Valheim~Вальхейм~Валхейм|Fortnite~Фортнайт~Фортнит|Final Fantasy XV~FF15~FFXV~Финальная фантазия 15",
            "Far Cry 6~Фар Край 6~FC6|Fishing Planet~Фишинг Планет|Persona 5~Персона 5~P5|The Elder Scrolls Online~TESO~ESO~Тесо|Core Keeper~Кор Кипер",
            "Dredge~Дредж|Spiritfarer~Спиритфарер|My Time at Portia~Моё время в Портии~Портия|The Legend of Zelda Ocarina of Time~Окарина времени~Ocarina of Time~OoT|Dark Cloud 2~Dark Chronicle~Дарк Клауд 2",
        ),
        (
            "games_animus",
            "По какому реальному городу можно гулять в играх Assassin’s Creed?",
            "Подойдут и древние названия городов, куда попадаешь через Анимус.",
            "Рим~Rome~Roma|Париж~Paris|Лондон~London~Люнден~Lunden|Венеция~Venice~Venezia|Флоренция~Florence~Firenze",
            "Константинополь~Constantinople~Стамбул~Istanbul|Иерусалим~Jerusalem|Афины~Athens|Нью-Йорк~New York~NYC|Александрия~Alexandria",
            "Бостон~Boston|Дамаск~Damascus|Гавана~Havana|Багдад~Baghdad|Спарта~Sparta|Акра~Акко~Acre~Akko",
            "Нассау~Nassau|Кингстон~Kingston|Фивы~Thebes|Коринф~Corinth~Korinth|Мемфис~Memphis",
            "Сан-Джиминьяно~San Gimignano|Монтериджони~Monteriggioni~Монтериджоне|Форли~Forli|Оксфорд~Oxford~Оксенфорд~Oxeneforda|Йорк~York~Йорвик~Jorvik|Винчестер~Winchester~Винчестер Англия",
        ),
        (
            "games_animal_lead",
            "В какой игре один из главных игровых персонажей — зверь или птица?",
            "Антропоморфные герои тоже подходят. Вспомни лис, ежей и наглого гуся.",
            "Stray~Стрей~Стрэй|Sonic the Hedgehog~Соник~Sonic~Ёж Соник|Crash Bandicoot~Крэш Бандикут~Краш Бандикут~Крэш|Untitled Goose Game~Гусь~Игра про гуся~Безымянная игра про гуся",
            "Donkey Kong Country~Донки Конг Кантри~DKC|Goat Simulator~Симулятор козла~Симулятор козы|Sly Cooper and the Thievius Raccoonus~Sly Cooper~Слай Купер|Ecco the Dolphin~Экко~Дельфин Экко~Ecco",
            "Cat Quest~Кэт Квест~Кот Квест|Little Kitty Big City~Маленький котёнок в большом городе~Литл Китти Биг Сити|Banjo-Kazooie~Банджо Казуи|Star Fox 64~Lylat Wars~Стар Фокс 64",
            "Tunic~Туник~Тьюник|Spirit of the North~Дух Севера~Спирит оф зе Норт|Endling Extinction Is Forever~Endling~Эндлинг|A Short Hike~Короткая прогулка~Шорт Хайк|Okami~Оками~Ōkami",
            "Never Alone~Kisima Ingitchuna~Никогда не один~Невер Элоун|Shelter 2~Шелтер 2|The First Tree~Первое дерево~Зе Фёрст Три|DuckTales~Утиные истории~Дак Тейлс|Tails of Iron~Тейлз оф Айрон",
        ),
        (
            "games_zelda",
            "Назови часть основной серии The Legend of Zelda по подзаголовку",
            "Достаточно слов после названия серии. Подойдут и игры с портативных консолей.",
            "Breath of the Wild~BOTW~Дыхание дикой природы~Ботва~Зельда Ботва~The Legend of Zelda Breath of the Wild|Tears of the Kingdom~TOTK~Слёзы королевства~Тотк~The Legend of Zelda Tears of the Kingdom|Ocarina of Time~OoT~Окарина времени~The Legend of Zelda Ocarina of Time",
            "Majora’s Mask~Маска Маджоры~Маска Мажоры~The Legend of Zelda Majoras Mask|Twilight Princess~Сумеречная принцесса~Принцесса сумерек~The Legend of Zelda Twilight Princess|The Wind Waker~Wind Waker~Повелитель ветра~Винд Вейкер~The Legend of Zelda The Wind Waker|A Link to the Past~Link to the Past~Связь с прошлым~ALTTP~The Legend of Zelda A Link to the Past",
            "Link’s Awakening~Пробуждение Линка~The Legend of Zelda Links Awakening|Skyward Sword~Небесный меч~Меч небес~Скайвард Сворд~The Legend of Zelda Skyward Sword|Echoes of Wisdom~Эхо мудрости~Отголоски мудрости~The Legend of Zelda Echoes of Wisdom|The Minish Cap~Minish Cap~Шапка минишей~Миниш Кап~The Legend of Zelda The Minish Cap",
            "A Link Between Worlds~Link Between Worlds~Связь между мирами~ALBW~The Legend of Zelda A Link Between Worlds|Phantom Hourglass~Призрачные песочные часы~The Legend of Zelda Phantom Hourglass|Spirit Tracks~Рельсы духов~Пути духов~The Legend of Zelda Spirit Tracks|The Adventure of Link~Adventure of Link~Приключение Линка~Zelda 2~Зельда 2~Zelda II The Adventure of Link",
            "Four Swords~Четыре меча~The Legend of Zelda Four Swords|Four Swords Adventures~Приключения Четырёх мечей~The Legend of Zelda Four Swords Adventures|Oracle of Seasons~Оракул времён года~Оракул сезонов~The Legend of Zelda Oracle of Seasons|Oracle of Ages~Оракул эпох~Оракул веков~The Legend of Zelda Oracle of Ages|Tri Force Heroes~Герои Трифорса~The Legend of Zelda Tri Force Heroes",
        ),
        (
            "games_goty",
            "Что номинировали на «Игру года» The Game Awards с 2021 по 2024 год?",
            "Считаются все шесть номинантов каждого года, включая победителей и одно DLC.",
            "Elden Ring~Элден Ринг~Элден|Baldur’s Gate 3~BG3~БГ3~Балдурс Гейт 3~Врата Балдура 3|It Takes Two~Ит Тейкс Ту~Ит Тэйкс Ту|God of War Ragnarök~God of War Ragnarok~Рагнарёк~Бог войны Рагнарёк~Год оф Вар Рагнарёк",
            "Black Myth Wukong~Wukong~Вуконг~Чёрный миф Укун~Укун|Astro Bot~Астро Бот|Stray~Стрей~Стрэй|The Legend of Zelda Tears of the Kingdom~Слёзы королевства~Tears of the Kingdom~TOTK|Marvel’s Spider-Man 2~Spider Man 2~Человек паук 2~Спайдермен 2",
            "Resident Evil 4~RE4~Resident Evil 4 Remake~Обитель зла 4~Резидент Ивил 4|Alan Wake 2~Алан Уэйк 2~Алан Вейк 2|Resident Evil Village~RE8~Resident Evil 8~Резидент Ивил 8~Обитель зла Деревня|Horizon Forbidden West~Запретный Запад~Хорайзон Запретный Запад|Balatro~Балатро",
            "Elden Ring Shadow of the Erdtree~Shadow of the Erdtree~Тень Древа Эрд~SOTE|Final Fantasy VII Rebirth~FF7 Rebirth~FFVII Rebirth~Final Fantasy 7 Rebirth~Финальная фантазия 7 Возрождение|Deathloop~Дезлуп~Детлуп|Metroid Dread~Метроид Дред|Super Mario Bros Wonder~Марио Вондер~Super Mario Wonder",
            "Metaphor ReFantazio~Metaphor~Метафор~Рефантазио|A Plague Tale Requiem~Plague Tale Requiem~Плейг Тейл Реквием|Xenoblade Chronicles 3~Ксеноблейд 3~Xenoblade 3|Psychonauts 2~Психонавты 2|Ratchet and Clank Rift Apart~Ratchet Clank Rift Apart~Сквозь миры~Рэтчет и Кланк Сквозь миры",
        ),
        (
            "games_detective",
            "В какой игре герой расследует хотя бы одно убийство?",
            "Подойдут дела полицейского, сыщика, адвоката или случайного свидетеля.",
            "L.A. Noire~ЛА Нуар~Лос Анджелес Нуар|Disco Elysium~Диско Элизиум~Диско Элизиум Финал Кат|Heavy Rain~Хеви Рейн~Хэви Рейн~Проливной дождь|Detroit Become Human~Детройт~Detroit~Детройт Стать человеком",
            "The Wolf Among Us~Волк среди нас~TWAU|The Witcher 3 Wild Hunt~Ведьмак 3~Ведьмак 3 Дикая охота~Witcher 3|Alan Wake 2~Алан Уэйк 2~Алан Вейк 2|Persona 4~Персона 4~Persona 4 Golden~P4",
            "Danganronpa Trigger Happy Havoc~Данганронпа~Danganronpa~Данганронпа 1|Phoenix Wright Ace Attorney~Ace Attorney~Феникс Райт~Первоклассный адвокат|Return of the Obra Dinn~Obra Dinn~Возвращение Обры Динн~Обра Динн|Sherlock Holmes Crimes and Punishments~Шерлок Холмс Преступления и наказания~Преступления и наказания",
            "Murdered Soul Suspect~Murdered~Мёрдеред~Убитый Подозреваемая душа|Pentiment~Пентимент|Judgment~Judge Eyes~Джаджмент~Джаджмент Якудза|The Case of the Golden Idol~Дело золотого идола~Golden Idol|Her Story~Её история~Хёр Стори",
            "The Forgotten City~Забытый город~Форготтен Сити|The Last Express~Последний экспресс~Ласт Экспресс|The Painscreek Killings~Убийства в Пейнскрике~Painscreek|Paradise Killer~Парадайз Киллер|AI The Somnium Files~Somnium Files~Сомниум Файлс",
        ),
        (
            "games_starship",
            "В какой игре можно лично пилотировать космический корабль?",
            "Годятся и исследование планет, и аркады, и симуляторы космонавтики.",
            "No Man’s Sky~Ноу Мэнс Скай~Но Манс Скай~NMS|Starfield~Старфилд|Star Citizen~Стар Ситизен~Стар Ситизэн|Elite Dangerous~Элита~Элит Денджерос~Элит",
            "Outer Wilds~Аутер Вайлдс~Аутер Вайлдз|Kerbal Space Program~KSP~Кербал Спейс Програм~Кербалы|Space Engineers~Спейс Инженерс~Космические инженеры|Star Wars Squadrons~Squadrons~Звёздные войны Эскадрильи",
            "Freelancer~Фрилансер|Star Fox 64~Стар Фокс 64~Lylat Wars|Chorus~Хорус|X4 Foundations~X4~Икс 4|Everspace~Эверспейс",
            "Wing Commander~Винг Коммандер|Star Wars Rogue Squadron~Rogue Squadron~Эскадрилья Изгоев|Everspace 2~Эверспейс 2|Rebel Galaxy Outlaw~Ребел Гэлакси Аутло|X3 Reunion~Икс 3 Воссоединение~X3 Воссоединение",
            "Independence War 2 Edge of Chaos~I War 2~Грань хаоса|Descent Freespace The Great War~Freespace~Conflict Freespace~Фриспейс|Tachyon The Fringe~Тахион Грань~Тахион|House of the Dying Sun~Дом умирающего солнца|Freespace 2~Фриспейс 2",
        ),
        (
            "games_first_roster",
            "Кто входил в стартовый состав Overwatch в мае 2016 года?",
            "На старте был 21 герой. Подойдут и старые имена, и новые.",
            "Трейсер~Tracer~Трейсерша|D.Va~Дива~Хана Сонг|Гэндзи~Genji~Генджи~Гендзи|Ангел~Mercy~Мерси",
            "Жнец~Reaper~Рипер|Хандзо~Hanzo~Ханзо|Райнхардт~Reinhardt~Рейнхардт~Райн|Роковая Вдова~Widowmaker~Вдова~Видоу~Видоумейкер|Солдат 76~Soldier 76~Солдат~Джек Моррисон",
            "Уинстон~Winston~Винстон|Заря~Zarya~Александра Зарянова|Бастион~Bastion|Кэссиди~Cassidy~Маккри~McCree~Коул Кэссиди~Джесси Маккри",
            "Мэй~Mei~Мей|Крысавчик~Junkrat~Джанкрат|Турбосвин~Roadhog~Роудхог~Хог|Фарра~Pharah~Фара",
            "Дзенъятта~Zenyatta~Дзеньятта~Дзен~Зеньятта|Торбьорн~Torbjorn~Torbjörn~Торб~Торбьёрн|Симметра~Symmetra~Симетра|Лусио~Lucio~Lúcio~Люсио",
        ),
        (
            "games_couch",
            "В какой игре двое могут проходить кампанию вместе на одном устройстве?",
            "Без модов. Общий экран и разделённый экран одинаково подходят.",
            "It Takes Two~Ит Тейкс Ту~Ит Тэйкс Ту|A Way Out~Выход~Э Вэй Аут|Split Fiction~Сплит Фикшн~Сплит Фикшен|Overcooked~Оверкукед~Оверкукт",
            "Overcooked 2~Оверкукед 2~Оверкукт 2|Cuphead~Капхед~Капхэд|Unravel Two~Unravel 2~Анравел 2~Анрейвел 2|Baldur’s Gate 3~Балдурс Гейт 3~BG3~БГ3",
            "Portal 2~Портал 2|Rayman Legends~Рейман Легендс~Рэйман Легендс|LEGO Star Wars The Skywalker Saga~Лего Звёздные войны Сага о Скайуокерах~The Skywalker Saga|Castle Crashers~Касл Крашерс~Кастл Крашерс",
            "Divinity Original Sin 2~DOS2~Дивинити Ориджинал Син 2|Trine 2~Трайн 2|LEGO Harry Potter Years 1–4~Лего Гарри Поттер 1 4~Лего Гарри Поттер первые 4 года|Resident Evil 5~RE5~Обитель зла 5~Резидент Ивил 5|Sackboy A Big Adventure~Сэкбой Большое приключение~Sackboy",
            "Lovers in a Dangerous Spacetime~Влюблённые в опасном пространстве времени~Ловерс ин э Дейнджерес Спейстайм|Guacamelee~Гуакамели|Broforce~Брофорс|Moving Out~Мувинг Аут|Children of Morta~Дети Морты~Чилдрен оф Морта",
        ),
        (
            "games_olympus",
            "В какой игре лично появляется хотя бы один бог древнегреческих мифов?",
            "Вспомни игры, где боги беседуют с героем или сами доступны для игры.",
            "God of War~God of War 2005~Бог войны~Год оф Вар~GoW|God of War III~God of War 3~Год оф Вар 3~Бог войны 3~GoW3|Hades~Хейдес~Аид~Хадес|God of War II~God of War 2~Бог войны 2~Год оф Вар 2~GoW2",
            "Hades II~Hades 2~Хейдес 2~Аид 2~Хадес 2|Smite~Смайт|Immortals Fenyx Rising~Fenyx Rising~Бессмертные Феникс Восход~Имморталс|Fortnite~Фортнайт~Фортнит",
            "Hercules~Disney’s Hercules~Геркулес~Геркулес Дисней|Kingdom Hearts~Кингдом Хартс~Сердца королевства|Zeus Master of Olympus~Зевс Повелитель Олимпа~Зевс~Zeus|God of War Ghost of Sparta~Призрак Спарты~Ghost of Sparta",
            "God of War Chains of Olympus~Цепи Олимпа~Chains of Olympus|God of War Ascension~Восхождение~Бог войны Восхождение|Kingdom Hearts III~Kingdom Hearts 3~Кингдом Хартс 3|Stray Gods The Roleplaying Musical~Stray Gods~Бродячие боги",
            "Apotheon~Апофеон~Апотеон|Rise of the Argonauts~Восхождение аргонавтов~Райз оф зе Аргонавтс|Kid Icarus Uprising~Кид Икарус Апрайзинг|Herc’s Adventures~Приключения Геркулеса~Херкс Эдвенчерс",
        ),
        (
            "games_machine",
            "В какой игре можно управлять роботом или андроидом без пилота внутри?",
            "Можно назвать и игру с несколькими героями, если среди них есть робот.",
            "Detroit Become Human~Детройт Стать человеком~Детройт~Detroit|NieR Automata~Нир Автомата~Ниер Автомата|Astro Bot~Астро Бот|WALL-E~ВАЛЛ-И",
            "Machinarium~Машинариум|Portal 2~Портал 2|Overwatch~Овервотч~Овервач|Mega Man~Rockman~Мегамен~Мега Мэн|Astro’s Playroom~Игровая комната Астро~Астрос Плейрум",
            "Apex Legends~Apex~Апекс~Апекс Легендс|Brawlhalla~Бравлхалла~Бравлхала|LEGO Star Wars The Complete Saga~Лего Звёздные войны Полная сага~The Complete Saga|Roboquest~Робоквест",
            "The Talos Principle~Принцип Талоса~Талос|SteamWorld Dig~Стимворлд Диг|The Talos Principle 2~Принцип Талоса 2~Талос 2|Ratchet and Clank Rift Apart~Рэтчет и Кланк Сквозь миры~Rift Apart",
            "Grow Home~Гроу Хоум|Chibi-Robo~Чиби Робо|SteamWorld Heist~Стимворлд Хайст|Metal Arms Glitch in the System~Metal Arms~Глитч в системе|Unmechanical~Анмеханикал",
        ),
        (
            "games_biome",
            "Назови биом Верхнего мира в Minecraft без модов",
            "Вспомни леса, моря, пещеры, ледяные вершины и редкие острова.",
            "Равнины~Равнина~Plains|Пустыня~Desert|Лес~Forest|Тайга~Taiga|Джунгли~Jungle|Болото~Swamp|Океан~Ocean|Саванна~Savanna",
            "Берёзовый лес~Березняк~Birch Forest|Снежные равнины~Снежная равнина~Snowy Plains~Снежная тундра|Тёмный лес~Dark Forest~Крытый лес|Река~River|Пляж~Beach|Грибные поля~Грибной остров~Mushroom Fields|Вишнёвая роща~Cherry Grove~Сакура",
            "Мангровое болото~Mangrove Swamp|Пышные пещеры~Заросшие пещеры~Lush Caves|Цветочный лес~Flower Forest|Бамбуковые джунгли~Bamboo Jungle|Пустошь~Бесплодные земли~Badlands~Меса|Мёрзлый океан~Замёрзший океан~Frozen Ocean|Снежная тайга~Заснеженная тайга~Snowy Taiga",
            "Ледяные пики~Ледяные шипы~Ice Spikes|Луг~Meadow|Глубинная тьма~Тёмные глубины~Deep Dark|Капельниковые пещеры~Карстовые пещеры~Dripstone Caves|Бледный сад~Pale Garden|Глубокий океан~Deep Ocean|Каменистый берег~Каменистое побережье~Stony Shore",
            "Эродированная пустошь~Разрушенная пустошь~Выветренная пустошь~Eroded Badlands|Ветреная саванна~Продуваемая саванна~Windswept Savanna|Зубчатые вершины~Острые вершины~Jagged Peaks|Роща~Grove|Редкие джунгли~Разреженные джунгли~Sparse Jungle|Старовозрастная еловая тайга~Старовозрастная тайга из елей~Old Growth Spruce Taiga|Старовозрастный берёзовый лес~Old Growth Birch Forest",
        ),
        (
            "games_big_screen",
            "По какой серии видеоигр сняли полнометражный фильм для кинотеатров?",
            "Подойдёт и полнометражная анимация. Нужна серия игр, с которой всё началось.",
            "Minecraft~Майнкрафт|Super Mario~Mario~Super Mario Bros~Марио~Супер Марио|Sonic the Hedgehog~Sonic~Соник~Ёж Соник|Mortal Kombat~Мортал Комбат~Смертельная битва~МК|Resident Evil~Обитель зла~Резидент Ивил~Biohazard",
            "Tomb Raider~Лара Крофт~Томб Райдер~Расхитительница гробниц|Warcraft~Варкрафт~World of Warcraft~WoW|Five Nights at Freddy’s~FNAF~ФНАФ~Пять ночей с Фредди|Uncharted~Анчартед~Анчартэд|Pokémon~Pokemon~Покемон~Покемоны",
            "Assassin’s Creed~Кредо убийцы~Ассасин Крид~Ассасинс Крид|Silent Hill~Сайлент Хилл~Тихий холм|Need for Speed~NFS~Жажда скорости~Нид фор Спид|Angry Birds~Злые птицы~Энгри Бёрдс|Prince of Persia~Принц Персии",
            "Street Fighter~Уличный боец~Стритфайтер|Tekken~Теккен|Doom~Дум|Hitman~Хитман|Max Payne~Макс Пейн|Borderlands~Бордерлендс~Бордерлэндс",
            "Rampage~Рэмпейдж~Рампейдж|Monster Hunter~Охотник на монстров~Монстер Хантер|Final Fantasy~Последняя фантазия~Финальная фантазия|Ratchet and Clank~Рэтчет и Кланк~Ратчет и Кланк|Wing Commander~Командир эскадрильи~Винг Коммандер|Double Dragon~Двойной дракон~Дабл Драгон",
        ),
    ],
    "animals": [
        (
            "animals_wild_cats",
            "Назови ныне живущий дикий вид из семейства кошачьих",
            "Вспомни и больших хищников, и маленьких охотников пустынь и лесов.",
            "Лев~Lion|Тигр~Tiger|Леопард~Барс~Leopard|Гепард~Cheetah|Ягуар~Jaguar",
            "Пума~Кугуар~Горный лев~Puma~Cougar~Mountain lion|Обыкновенная рысь~Рысь~Евразийская рысь~Eurasian lynx~Lynx|Ирбис~Снежный барс~Снежный леопард~Snow leopard|Манул~Палласов кот~Pallas cat~Manul",
            "Сервал~Serval|Каракал~Степная рысь~Caracal|Оцелот~Ocelot|Камышовый кот~Хаус~Болотная рысь~Jungle cat|Дымчатый леопард~Clouded leopard",
            "Барханная кошка~Песчаная кошка~Барханный кот~Sand cat|Кошка-рыболов~Виверровая кошка~Fishing cat|Рыжая рысь~Бобкэт~Bobcat|Пиренейская рысь~Иберийская рысь~Iberian lynx|Канадская рысь~Canada lynx|Ягуарунди~Jaguarundi",
            "Кошка Жоффруа~Кот Жоффруа~Geoffroys cat|Маргай~Длиннохвостая кошка~Margay|Андская кошка~Андский кот~Andean cat|Черноногая кошка~Чёрноногий кот~Black footed cat|Ржавая кошка~Пятнисто-рыжая кошка~Rusty spotted cat|Кодкод~Чилийская кошка~Kodkod|Мраморная кошка~Marbled cat|Кошка Темминка~Азиатская золотая кошка~Asian golden cat",
        ),
        (
            "animals_grounded",
            "Назови современную птицу, которая от природы не умеет летать",
            "Помимо бегунов есть ныряльщики, островные пастушки и даже попугай.",
            "Африканский страус~Страус~Ostrich~Common ostrich|Императорский пингвин~Пингвин~Emperor penguin~Penguin|Эму~Страус эму~Emu",
            "Большой нанду~Нанду~Greater rhea~Rhea|Шлемоносный казуар~Казуар~Cassowary~Southern cassowary|Южный киви~Киви~Kiwi~Southern brown kiwi|Королевский пингвин~King penguin",
            "Какапо~Совиный попугай~Kakapo|Такахе~Южный такахе~Takahe~South Island takahe|Пингвин Адели~Адели~Adelie penguin|Малый пингвин~Голубой пингвин~Little penguin",
            "Галапагосский нелетающий баклан~Галапагосский баклан~Нелетающий баклан~Flightless cormorant|Века~Уэка~Пастушок уэка~Weka|Дарвинов нанду~Малый нанду~Darwins rhea|Очковый пингвин~Африканский пингвин~African penguin",
            "Казуар-мурук~Мурук~Карликовый казуар~Dwarf cassowary|Оклендский чирок~Auckland teal|Тасманийская курочка~Tasmanian native hen|Тристанский пастушок~Inaccessible Island rail|Титикакская поганка~Короткокрылая поганка~Titicaca grebe",
        ),
        (
            "animals_good_dads",
            "У кого самец высиживает, охраняет, кормит или носит потомство?",
            "Нужен пример отцовской заботы о кладке или детёнышах. Рыбы тоже подходят.",
            "Императорский пингвин~Пингвин~Emperor penguin|Морской конёк~Конёк~Seahorse|Волк~Серый волк~Wolf|Африканский страус~Страус~Ostrich",
            "Эму~Emu|Большой нанду~Нанду~Rhea|Казуар~Шлемоносный казуар~Cassowary|Лебедь-шипун~Лебедь~Mute swan|Обыкновенная лисица~Лиса~Лисица~Red fox",
            "Бобр~Речной бобр~Бобёр~Beaver|Рыжий фламинго~Фламинго~Карибский фламинго~American flamingo|Белый аист~Аист~White stork|Трёхиглая колюшка~Колюшка~Three spined stickleback",
            "Карликовая игрунка~Игрунка~Pygmy marmoset|Обыкновенная жаба-повитуха~Жаба повитуха~Midwife toad|Ринодерма Дарвина~Лягушка Дарвина~Darwins frog|Африканская роющая лягушка~Африканская лягушка бык~African bullfrog",
            "Жёлтолобая якана~Якана~Northern jacana|Солнечный окунь~Обыкновенная солнечная рыба~Pumpkinseed sunfish|Золотистый львиный тамарин~Львиный тамарин~Golden lion tamarin|Сизый голубь~Голубь~Rock pigeon",
        ),
        (
            "animals_marsupials",
            "Назови сумчатое, живущее в дикой природе Австралии или Тасмании",
            "Кроме известных прыгунов есть сумчатые хищники, планеристы и землекопы.",
            "Большой рыжий кенгуру~Кенгуру~Рыжий кенгуру~Red kangaroo~Kangaroo|Коала~Koala|Короткошёрстный вомбат~Вомбат~Обыкновенный вомбат~Wombat~Common wombat",
            "Тасманийский дьявол~Сумчатый дьявол~Tasmanian devil|Квокка~Короткохвостый кенгуру~Quokka|Рыже-серый валлаби~Валлаби~Wallaby~Red necked wallaby|Восточный серый кенгуру~Серый кенгуру~Eastern grey kangaroo",
            "Сахарная сумчатая летяга~Сахарная летяга~Сахарный поссум~Sugar glider|Большой кроличий бандикут~Билби~Большой билби~Greater bilby~Bilby|Сумчатый муравьед~Намбат~Нумбат~Numbat|Лисий кузу~Кузу~Щёткохвостый поссум~Brushtail possum",
            "Пятнистохвостая сумчатая куница~Тигровая сумчатая куница~Тигровый кволл~Tiger quoll|Западный серый кенгуру~Western grey kangaroo|Обыкновенный кольцехвостый поссум~Кольцехвостый поссум~Common ringtail possum|Длинноносый бандикут~Бандикут~Long nosed bandicoot",
            "Хоботноголовый кускус~Поссум-медоед~Медовый поссум~Honey possum|Карликовый летучий кускус~Перохвостая летяга~Feathertail glider|Южный сумчатый крот~Сумчатый крот~Southern marsupial mole|Восточный кволл~Крапчатая сумчатая куница~Eastern quoll|Южный волосатоносый вомбат~Южный длинношёрстный вомбат~Southern hairy nosed wombat",
        ),
        (
            "animals_plant_eaters",
            "Назови род растительноядных динозавров",
            "Вспомни длинные шеи, рогатые головы, костяные пластины и утиные клювы.",
            "Трицератопс~Triceratops|Стегозавр~Stegosaurus|Диплодок~Diplodocus|Брахиозавр~Brachiosaurus",
            "Бронтозавр~Brontosaurus|Анкилозавр~Ankylosaurus|Игуанодон~Iguanodon|Апатозавр~Apatosaurus",
            "Паразауролоф~Паразауролофус~Parasaurolophus|Аргентинозавр~Argentinosaurus|Платеозавр~Plateosaurus|Протоцератопс~Protoceratops",
            "Стиракозавр~Styracosaurus|Пситтакозавр~Пситакозавр~Psittacosaurus|Эдмонтозавр~Edmontosaurus|Камаразавр~Camarasaurus|Пахиринозавр~Pachyrhinosaurus",
            "Кентрозавр~Kentrosaurus|Майазавра~Майязавра~Maiasaura|Маменчизавр~Mamenchisaurus|Эуоплоцефал~Эвоплоцефал~Euoplocephalus|Коритозавр~Corythosaurus|Сауролоф~Saurolophus|Сальтазавр~Saltasaurus",
        ),
        (
            "animals_lost_species",
            "Назови вид зверей или птиц, полностью исчезнувший после 1500 года",
            "Засчитываются целые виды, исчезнувшие уже в эпоху морских экспедиций.",
            "Маврикийский дронт~Додо~Дронт~Dodo|Стеллерова корова~Морская корова~Стеллерова морская корова~Stellers sea cow|Тилацин~Сумчатый волк~Тасманийский волк~Тасманийский тигр~Thylacine",
            "Странствующий голубь~Passenger pigeon|Бескрылая гагарка~Great auk|Тур~Дикий бык тур~Aurochs",
            "Каролинский попугай~Carolina parakeet|Фолклендская лисица~Фолклендский волк~Falkland Islands wolf~Warrah|Родригесский дронт~Родригесский пустынник~Rodrigues solitaire|Морская норка~Sea mink",
            "Карибский тюлень-монах~Вест-индский тюлень-монах~Caribbean monk seal|Гуамская мухоловка~Guam flycatcher|Лабрадорская гага~Лабрадорская утка~Labrador duck|Гуйя~Разноклювая гуйя~Huia",
            "Стеллеров баклан~Очковый баклан~Spectacled cormorant|Смеющаяся сова~Хохочущая сова~Laughing owl|Кубинский ара~Cuban macaw|Восточный заячий кенгуру~Eastern hare wallaby",
        ),
        (
            "animals_pupae",
            "Какое насекомое проходит через стадию куколки?",
            "Вспомни, у кого личинка совсем не похожа на взрослое насекомое.",
            "Бабочка~Butterfly~Бабочки|Жук~Beetle~Жуки|Муха~Fly~Мухи|Комар~Mosquito~Комары|Пчела~Bee~Пчёлы",
            "Муравей~Ant~Муравьи|Оса~Wasp~Осы|Шмель~Bumblebee|Моль~Moth|Блоха~Flea",
            "Божья коровка~Ladybird~Ladybug|Майский жук~Майский хрущ~Cockchafer|Шершень~Hornet|Колорадский жук~Colorado potato beetle|Светляк~Светлячок~Firefly",
            "Шелкопряд~Тутовый шелкопряд~Silkworm|Слепень~Horsefly|Овод~Botfly|Жук-олень~Stag beetle|Бражник~Hawk moth",
            "Ручейник~Caddisfly|Златоглазка~Lacewing|Муравьиный лев~Antlion|Скорпионница~Scorpionfly|Пилильщик~Sawfly|Наездник~Ichneumon wasp",
        ),
        (
            "animals_sea_run",
            "Назови рыбу, которая может идти из моря в реки на нерест",
            "Так путешествуют не только лососёвые. Подойдёт и вид с жилыми популяциями.",
            "Атлантический лосось~Сёмга~Лосось~Atlantic salmon|Горбуша~Pink salmon|Кета~Chum salmon|Русский осётр~Осётр~Russian sturgeon",
            "Нерка~Красница~Sockeye salmon|Чавыча~Королевский лосось~Chinook salmon|Белуга~Beluga sturgeon|Кижуч~Coho salmon",
            "Севрюга~Starry sturgeon|Кумжа~Морская форель~Sea trout|Стальноголовый лосось~Микижа~Стальноголовая форель~Steelhead|Сима~Вишнёвый лосось~Masu salmon",
            "Европейская корюшка~Корюшка~European smelt|Каспийский залом~Черноспинка~Залом~Alosa kessleri|Европейский осётр~European sturgeon|Арктический голец~Голец~Arctic char",
            "Американский шэд~Американская алоза~American shad|Европейская алоза~Большая алоза~Allis shad|Финта~Twaite shad|Полосатый лаврак~Полосатый окунь~Striped bass|Зелёный осётр~Green sturgeon",
        ),
        (
            "animals_sharks",
            "Назови вид акулы, который встречается в природе сегодня",
            "Ищи в названиях цвета, полосы, инструменты и других животных.",
            "Большая белая акула~Белая акула~Кархародон~Great white shark|Тигровая акула~Тигровая~Tiger shark|Китовая акула~Китовая~Whale shark|Гигантская акула-молот~Акула-молот~Молот~Great hammerhead",
            "Тупорылая акула~Акула-бык~Бычья акула~Bull shark|Гигантская акула~Исполинская акула~Basking shark|Акула-мако~Мако~Короткопёрая мако~Shortfin mako|Голубая акула~Синяя акула~Blue shark",
            "Гренландская полярная акула~Гренландская акула~Полярная акула~Greenland shark|Акула-домовой~Акула-гоблин~Goblin shark|Катран~Колючая акула~Морская собака~Spiny dogfish|Лимонная акула~Лимонная~Lemon shark",
            "Плащеносная акула~Frilled shark|Песчаная тигровая акула~Обыкновенная песчаная акула~Sand tiger shark|Усатая акула-нянька~Акула нянька~Nurse shark|Зебровая акула~Акула-зебра~Zebra shark",
            "Пелагическая большеротая акула~Большеротая акула~Megamouth shark|Обыкновенная морская лисица~Лисья акула~Common thresher|Бразильская светящаяся акула~Сигарная акула~Cookiecutter shark|Длиннокрылая акула~Океаническая белопёрая акула~Oceanic whitetip shark",
        ),
        (
            "animals_toothed",
            "Назови зубатого кита, включая дельфинов и морских свиней",
            "Сюда входят хищники открытого океана, полярных морей и даже рек.",
            "Кашалот~Sperm whale|Косатка~Кит-убийца~Orca~Killer whale|Афалина~Дельфин афалина~Bottlenose dolphin|Белуха~Белый кит~Beluga whale",
            "Нарвал~Морской единорог~Narwhal|Обыкновенный дельфин~Белобочка~Дельфин-белобочка~Common dolphin|Обыкновенная морская свинья~Морская свинья~Harbour porpoise|Обыкновенная гринда~Гринда~Длинноплавниковая гринда~Long finned pilot whale",
            "Амазонский дельфин~Иния~Розовый дельфин~Бото~Amazon river dolphin|Клюворыл~Клюворыл Кювье~Cuviers beaked whale|Серый дельфин~Дельфин Риссо~Rissos dolphin|Малая косатка~Ложная косатка~False killer whale",
            "Карликовый кашалот~Pygmy sperm whale|Гангский дельфин~Сусук~Ganges river dolphin|Полосатый дельфин~Striped dolphin|Иравадийский дельфин~Irrawaddy dolphin",
            "Высоколобый бутылконос~Northern bottlenose whale|Беломордый дельфин~White beaked dolphin|Ремнезуб Блэнвиля~Blainvilles beaked whale|Короткоплавниковая гринда~Short finned pilot whale|Белокрылая морская свинья~Dalls porpoise",
        ),
        (
            "animals_mustelids",
            "Назови представителя семейства куньих",
            "Среди родственников соболя есть лесные охотники и отличные пловцы.",
            "Лесная куница~Куница~Желтодушка~Pine marten|Ласка~Обыкновенная ласка~Least weasel|Соболь~Sable|Горностай~Stoat~Ermine",
            "Лесной хорёк~Хорёк~Чёрный хорёк~European polecat|Европейская норка~Норка~European mink|Речная выдра~Выдра~Обыкновенная выдра~Eurasian otter|Европейский барсук~Барсук~European badger",
            "Росомаха~Wolverine|Медоед~Лысый барсук~Ратель~Honey badger|Калан~Морская выдра~Морской бобр~Sea otter|Американская норка~American mink",
            "Харза~Желтогрудая куница~Yellow throated marten|Каменная куница~Белодушка~Stone marten|Колонок~Siberian weasel|Степной хорёк~Светлый хорёк~Steppe polecat",
            "Солонгой~Горная ласка~Mountain weasel|Перевязка~Перегузна~Marbled polecat|Илька~Куница-рыболов~Фишер~Fisher|Гигантская выдра~Бразильская выдра~Giant otter|Тайра~Tayra|Большой гризон~Гризон~Greater grison",
        ),
        (
            "animals_hibernation",
            "Назови млекопитающее, которое впадает в зимнюю спячку",
            "Вспомни обитателей нор, дупел и пещер. Зимний сон медведей тоже засчитывается.",
            "Бурый медведь~Медведь~Бурый мишка~Brown bear|Обыкновенный ёж~Ёж~Ёжик~Европейский ёж~Hedgehog|Степной сурок~Сурок~Байбак~Bobak marmot",
            "Малый суслик~Суслик~Little ground squirrel|Орешниковая соня~Соня~Мушловка~Hazel dormouse|Сибирский бурундук~Бурундук~Siberian chipmunk|Барибал~Американский чёрный медведь~Black bear",
            "Гималайский медведь~Белогрудый медведь~Asiatic black bear|Альпийский сурок~Alpine marmot|Обыкновенный хомяк~Европейский хомяк~European hamster|Соня-полчок~Полчок~Edible dormouse",
            "Садовая соня~Garden dormouse|Лесная соня~Forest dormouse|Жёлтый суслик~Yellow ground squirrel|Длиннохвостый суслик~Long tailed ground squirrel|Лесной сурок~Groundhog~Woodchuck",
            "Водяная ночница~Ночница Добантона~Daubentons bat|Бурый ушан~Ушан~Brown long eared bat|Большой подковонос~Greater horseshoe bat|Малый подковонос~Lesser horseshoe bat|Арктический суслик~Евражка~Arctic ground squirrel",
        ),
        (
            "animals_cache",
            "Кто в природе прячет пищу про запас?",
            "Подойдут тайники с семенами, подземные кладовые и даже ветки под водой.",
            "Обыкновенная белка~Белка~Векша~Red squirrel|Сибирский бурундук~Бурундук~Siberian chipmunk|Обыкновенный хомяк~Хомяк~European hamster|Речной бобр~Бобр~Бобёр~Eurasian beaver",
            "Сойка~Обыкновенная сойка~Eurasian jay|Кедровка~Ореховка~Spotted nutcracker|Обыкновенный поползень~Поползень~Eurasian nuthatch|Полевая мышь~Striped field mouse",
            "Песец~Полярная лисица~Arctic fox|Обыкновенная лисица~Лиса~Лисица~Red fox|Обыкновенный крот~Крот~European mole|Серая белка~Каролинская белка~Eastern gray squirrel",
            "Американская пищуха~Пищуха~American pika|Буроголовая гаичка~Пухляк~Willow tit|Желудёвый дятел~Муравьиный дятел~Acorn woodpecker|Красная белка~Американская красная белка~American red squirrel",
            "Канадская кукша~Серая сойка~Canada jay~Gray jay|Американская ореховка~Ореховка Кларка~Clarks nutcracker|Чёрношапочная гаичка~Black capped chickadee|Обыкновенный жулан~Жулан~Red backed shrike|Голубая сойка~Blue jay",
        ),
        (
            "animals_dive",
            "Какая птица ныряет под воду за рыбой?",
            "Одни преследуют добычу вплавь, другие бросаются в воду с высоты.",
            "Большой баклан~Баклан~Great cormorant|Императорский пингвин~Пингвин~Emperor penguin|Обыкновенный зимородок~Зимородок~Common kingfisher|Бурый пеликан~Brown pelican",
            "Атлантический тупик~Тупик~Atlantic puffin|Большая поганка~Чомга~Great crested grebe|Северная олуша~Олуша~Northern gannet|Скопа~Osprey",
            "Большой крохаль~Крохаль~Common merganser|Чернозобая гагара~Гагара~Black throated loon|Обыкновенная кайра~Тонкоклювая кайра~Кайра~Common murre|Речная крачка~Крачка~Common tern",
            "Краснозобая гагара~Red throated loon|Обыкновенный чистик~Чистик~Black guillemot|Гагарка~Razorbill|Хохлатый баклан~Длинноносый баклан~European shag",
            "Голубоногая олуша~Blue footed booby|Топорок~Tufted puffin|Малая поганка~Little grebe|Красноногая олуша~Red footed booby|Длинноносый крохаль~Средний крохаль~Red breasted merganser",
        ),
        (
            "animals_sea_names",
            "Назови животное, в русском названии которого есть слово «морской»",
            "Любой род и число слова подходят. Жить в солёной воде необязательно.",
            "Морской конёк~Seahorse|Морская свинка~Guinea pig|Морская звезда~Starfish~Sea star|Морской ёж~Sea urchin|Морской котик~Fur seal",
            "Морской лев~Sea lion|Морской слон~Elephant seal|Морская черепаха~Sea turtle|Морской огурец~Sea cucumber|Морской окунь~Ocean perch",
            "Морской леопард~Leopard seal|Морская корова~Стеллерова морская корова~Sea cow|Морская свинья~Porpoise|Морской дьявол~Гигантский морской дьявол~Giant manta ray|Морская выдра~Sea otter",
            "Морской заяц~Морской заяц тюлень~Bearded seal|Морской ангел~Sea angel|Морская игуана~Marine iguana|Морская змея~Sea snake|Морской кот~Common stingray",
            "Морской петух~Морские петухи~Gurnard|Морская лилия~Морские лилии~Sea lily|Морская оса~Sea wasp|Морская игла~Морские иглы~Pipefish|Морской паук~Морские пауки~Sea spider",
        ),
    ],
}

# Сверка списков, спорных терминов и игровых механик
# https://zelda.nintendo.com/about/
# https://thegameawards.com/rewind/year-2024
# https://en.wikipedia.org/wiki/The_Game_Award_for_Game_of_the_Year
# https://overwatch.blizzard.com/ru-ru/heroes/
# https://us.forums.blizzard.com/en/overwatch/t/favourite-least-favourite-launch-hero-for-each-role/1040200
# https://help.minecraft.net/hc/en-us/articles/360046470431-Minecraft-Types-of-Biomes
# https://www.playstation.com/en-gb/editorial/local-multiplayer-couch-co-op-games-for-ps5/
# https://www.playstation.com/en-us/editorial/local-ps4-multiplayer-games/
# https://www.boxofficemojo.com/genre/sg316600577/
# https://www.mobygames.com/game/35529/braid/
# https://traxion.gg/how-one-button-saved-the-racing-game-genre/
# https://download.microsoft.com/download/F/9/9/F99AB8F0-5191-4EDD-B312-7A9B9E4784FA/Forza3_MNL_EN-AU.pdf
# https://compendium.tallmove.com/mechanics/roguelike-meta-progression
# https://repository.tilburguniversity.edu/bitstreams/0dd01638-2e0a-4481-9e3a-76baf1c43e1b/download
# https://www.catsg.org/cats/livingspecies
# https://www.terranature.org/flightlessbirds.htm
# https://blogs.zeiss.com/sports-optics/birding/en/how-many-species-of-flightless-birds-are-there-how-many-can-you-name/
# https://www.smithsonianmag.com/blogs/national-museum-of-natural-history/2022/06/16/get-to-know-the-natural-worlds-most-devoted-dads/
# https://www.pbs.org/wgbh/nova/seahorse/superdads.html
# https://australian.museum/learn/animals/mammals/
# https://australian.museum/learn/animals/mammals/feathertail-glider/
# https://www.nhm.ac.uk/discover/dino-directory/diet/herbivorous/gallery.html
# https://extinctatlas.com/era/recent
# https://www.amnh.org/content/download/232397/4027716/file/requiem-aeternam-the-last-five-hundred-years-of-mammalian-species-extinctions.PDF
# https://www.amnh.org/learn-teach/curriculum-collections/biodiversity-counts/arthropod-identification/arthropod-morphology/metamorphosis-in-arthropods
# https://www.fisheries.noaa.gov/new-england-mid-atlantic/ecosystems/how-sea-run-fish-connect-ecosystems
# https://www.fisheries.noaa.gov/species/green-sturgeon/science
# https://www.floridamuseum.ufl.edu/discover-fish/sharks/species-profiles/
# https://www.fisheries.noaa.gov/national/science-data/sounds-ocean-mammals
# https://mammalogy.org/uploads/LIST%20OF%20TAXA%20IN%20MAMMAL%20IMAGES%20LIBRARY.pdf
# https://www.woodlandtrust.org.uk/blog/do-bats-hibernate-in-winter-and-more-bat-facts
# https://www.nationalgeographic.com/animals/article/hoard-winter-squirrels-ants-crabs-moles-food-animals
# https://princetonbcmuseum.com/wp-content/uploads/2023/12/Manning-Park-History.pdf
