"""Original film and music questions. Five editorial tiers per question, easiest first."""

PACK = {
    "cinema": [
        (
            "cinema_loop",
            "В каком фильме герой раз за разом проживает один отрезок времени?",
            "Петля может длиться и сутки, и несколько минут. Вспомни ещё и комедии.",
            "День сурка~Groundhog Day|Грань будущего~Edge of Tomorrow~Live Die Repeat|Зависнуть в Палм-Спрингс~Палм-Спрингс~Palm Springs",
            "Счастливого дня смерти~Happy Death Day|День курка~Boss Level|Исходный код~Source Code",
            "Матрица времени~Before I Fall|Карта совершенных мгновений~Карта идеальных мгновений~The Map of Tiny Perfect Things~Карта крошечных совершенных вещей|Счастливого нового дня смерти~Happy Death Day 2U",
            "Треугольник~Triangle|Арка~ARQ|Голышом~Naked|Двенадцать ноль одна пополуночи~12:01~Двенадцать ноль одна",
            "Повторяющие реальность~Repeaters~Повторяющие|Бесконечное Рождество~Christmas Do-Over|Где-то во времени~The Fare",
        ),
        (
            "cinema_train",
            "В каком игровом фильме важная часть действия происходит в поезде?",
            "Вспомни ночные экспрессы, японские скоростные поезда и вагоны метро.",
            "Поезд в Пусан~Train to Busan|Убийство в Восточном экспрессе~Murder on the Orient Express|Сквозь снег~Snowpiercer",
            "Быстрее пули~Bullet Train|Исходный код~Source Code|Пассажир~The Commuter|Неуправляемый~Unstoppable",
            "Опасные пассажиры поезда 123~Захват поезда Пелэм 123~The Taking of Pelham 123|В осаде 2: Тёмная территория~В осаде 2~Under Siege 2~Under Siege 2 Dark Territory|Поезд на Дарджилинг. Отчаянные путешественники~Поезд на Дарджилинг~The Darjeeling Limited",
            "Леди исчезает~The Lady Vanishes|Поезд-беглец~Runaway Train|Полуночный экспресс~The Midnight Meat Train~Полуночный поезд с мясом|Транссибирский экспресс~Transsiberian",
            "Перевал Кассандры~The Cassandra Crossing|Серебряная стрела~Silver Streak|Экспресс ужасов~Поезд ужасов~Horror Express|Из России с любовью~From Russia with Love",
        ),
        (
            "cinema_vessel",
            "В каком фильме значительная часть действия идёт на судне или подлодке?",
            "Подойдут плавание на шлюпке, морская экспедиция и рейс круизного лайнера.",
            "Титаник~Titanic|Жизнь Пи~Life of Pi|Пираты Карибского моря: Проклятие Чёрной жемчужины~Проклятие Чёрной жемчужины~Пираты Карибского моря~Pirates of the Caribbean~The Curse of the Black Pearl",
            "Корабль-призрак~Ghost Ship|Посейдон~Poseidon|Подводная лодка~Лодка~Das Boot|Скорость 2: Контроль над круизом~Скорость 2~Speed 2~Speed 2 Cruise Control",
            "Хозяин морей: На краю Земли~Хозяин морей~Master and Commander~Master and Commander The Far Side of the World|Охота за «Красным Октябрём»~The Hunt for Red October|В сердце моря~In the Heart of the Sea|Круиз по джунглям~Jungle Cruise",
            "Треугольник~Triangle|Мёртвый штиль~Dead Calm|Идеальный шторм~The Perfect Storm|Не угаснет надежда~All Is Lost",
            "20 000 лье под водой~Двадцать тысяч лье под водой~20000 Leagues Under the Sea|Африканская королева~The African Queen|Кон-Тики~Kon Tiki|Спасательная шлюпка~Lifeboat",
        ),
        (
            "cinema_space",
            "В каком фильме герои летят в космосе на корабле или орбитальной станции?",
            "От реальных полётов к Луне до рейсов в другие галактики.",
            "Интерстеллар~Interstellar|Марсианин~The Martian|Гравитация~Gravity|Звёздные войны: Новая надежда~Звёздные войны~Новая надежда~Star Wars~A New Hope",
            "Чужой~Alien|Пятый элемент~The Fifth Element|Пассажиры~Passengers|Стражи Галактики~Guardians of the Galaxy|Армагеддон~Armageddon",
            "Аполлон-13~Аполлон тринадцать~Apollo 13|2001 год: Космическая одиссея~Космическая одиссея 2001 года~Космическая одиссея~2001 A Space Odyssey|Солярис~Solaris|ВАЛЛ-И~WALL E",
            "Пекло~Sunshine|Человек на Луне~First Man|Салют-7~Salyut 7|Европа~Europa Report|Сквозь горизонт~Event Horizon",
            "Тихое бегство~Silent Running|Время первых~The Spacewalker|Высшее общество~High Life|Тёмная звезда~Dark Star|Пандорум~Pandorum",
        ),
        (
            "cinema_oscar",
            "Какой фильм взял главный «Оскар» на церемонии с 2000 по 2025 год?",
            "Нужна победа в категории «Лучший фильм». Считаем год самой церемонии.",
            "Оппенгеймер~Oppenheimer|Зелёная книга~Green Book|Гладиатор~Gladiator|Властелин колец: Возвращение короля~Возвращение короля~Властелин колец 3~The Return of the King~The Lord of the Rings The Return of the King|Паразиты~Parasite",
            "Анора~Anora|Всё везде и сразу~Everything Everywhere All at Once|Игры разума~A Beautiful Mind|Миллионер из трущоб~Slumdog Millionaire|Отступники~The Departed",
            "Красота по-американски~American Beauty|Старикам тут не место~No Country for Old Men|Король говорит!~The Kings Speech|12 лет рабства~Двенадцать лет рабства~12 Years a Slave|Форма воды~The Shape of Water|Бёрдмэн~Birdman",
            "Малышка на миллион~Million Dollar Baby|Лунный свет~Moonlight|Чикаго~Chicago|Артист~The Artist|Земля кочевников~Nomadland",
            "Столкновение~Crash|Повелитель бури~The Hurt Locker|Операция «Арго»~Арго~Argo|В центре внимания~Spotlight|CODA: Ребёнок глухих родителей~CODA~Кода~Ребёнок глухих родителей",
        ),
        (
            "cinema_pixar",
            "Назови полнометражный мультфильм Pixar, вышедший не позднее 2024 года.",
            "У студии с лампой на заставке в этот период вышло 28 полнометражных картин.",
            "История игрушек~Toy Story|Тачки~Cars|Корпорация монстров~Monsters Inc|ВАЛЛ-И~WALL E|В поисках Немо~Finding Nemo|Головоломка~Inside Out",
            "Рататуй~Ratatouille|Вверх~Up|Душа~Soul|Тайна Коко~Коко~Coco|Суперсемейка~The Incredibles|Головоломка 2~Inside Out 2",
            "Храбрая сердцем~Brave|Лука~Luca|Университет монстров~Monsters University|История игрушек 2~Toy Story 2|В поисках Дори~Finding Dory|Тачки 2~Cars 2|Тачки 3~Cars 3",
            "Элементарно~Elemental|Вперёд~Onward|Я краснею~Turning Red|История игрушек 3: Большой побег~История игрушек 3~Toy Story 3|Суперсемейка 2~Incredibles 2",
            "Приключения Флика~Жизнь жуков~A Bugs Life|Хороший динозавр~The Good Dinosaur|Базз Лайтер~Базз Лайтер Звёздная история~Lightyear|История игрушек 4~Toy Story 4",
        ),
        (
            "cinema_director",
            "На какой картине Стивен Спилберг работал режиссёром?",
            "От его раннего триллера про грузовик до фильмов об истории своей семьи.",
            "Парк юрского периода~Jurassic Park|Челюсти~Jaws|Список Шиндлера~Schindlers List|Спасти рядового Райана~Saving Private Ryan|Инопланетянин~ET~ET the Extra Terrestrial",
            "Поймай меня, если сможешь~Catch Me If You Can|Индиана Джонс: В поисках утраченного ковчега~В поисках утраченного ковчега~Raiders of the Lost Ark|Война миров~War of the Worlds|Первому игроку приготовиться~Ready Player One|Терминал~The Terminal",
            "Искусственный разум~Искусственный интеллект~AI Artificial Intelligence|Особое мнение~Minority Report|Близкие контакты третьей степени~Close Encounters of the Third Kind|Индиана Джонс и последний крестовый поход~Последний крестовый поход~Indiana Jones and the Last Crusade|Парк юрского периода 2: Затерянный мир~Парк юрского периода 2~The Lost World Jurassic Park",
            "Дуэль~Duel|Мюнхен~Munich|Линкольн~Lincoln|Шпионский мост~Bridge of Spies|Вестсайдская история~West Side Story|Индиана Джонс и храм судьбы~Храм судьбы~Indiana Jones and the Temple of Doom",
            "Фабельманы~The Fabelmans|Боевой конь~War Horse|Империя Солнца~Empire of the Sun|Амистад~Amistad|Шугарлендский экспресс~The Sugarland Express|Капитан Крюк~Hook|Цветы лиловые полей~Цвет пурпурный~The Color Purple|Секретное досье~The Post|Большой и добрый великан~The BFG",
        ),
        (
            "cinema_actor",
            "В каком игровом фильме Леонардо Ди Каприо исполнил одну из ролей?",
            "Подойдут ранние роли, исторические драмы и совместные работы со Скорсезе.",
            "Титаник~Titanic|Начало~Inception|Волк с Уолл-стрит~The Wolf of Wall Street|Выживший~The Revenant|Остров проклятых~Shutter Island",
            "Поймай меня, если сможешь~Catch Me If You Can|Великий Гэтсби~The Great Gatsby|Джанго освобождённый~Джанго~Django Unchained|Однажды в… Голливуде~Once Upon a Time in Hollywood",
            "Отступники~The Departed|Не смотрите наверх~Don't Look Up|Авиатор~The Aviator|Ромео + Джульетта~Ромео и Джульетта~Romeo and Juliet|Банды Нью-Йорка~Gangs of New York",
            "Кровавый алмаз~Blood Diamond|Пляж~The Beach|Убийцы цветочной луны~Killers of the Flower Moon|Что гложет Гилберта Грейпа?~Whats Eating Gilbert Grape|Человек в железной маске~The Man in the Iron Mask",
            "Дневник баскетболиста~The Basketball Diaries|Дорога перемен~Revolutionary Road|Совокупность лжи~Body of Lies|Комната Марвина~Marvins Room|Зубастики 3~Critters 3|Жизнь этого парня~This Boys Life|Быстрый и мёртвый~The Quick and the Dead",
        ),
        (
            "cinema_king",
            "Какой полнометражный фильм снят по произведению Стивена Кинга?",
            "Кроме ужасов у писателя есть истории о дружбе и тюремной жизни.",
            "Оно~It|Сияние~The Shining|Зелёная миля~The Green Mile|Побег из Шоушенка~The Shawshank Redemption|Кладбище домашних животных~Кладбище домашних любимцев~Pet Sematary",
            "Кэрри~Телекинез~Carrie|Мизери~Misery|Мгла~The Mist|1408~Номер 1408|Доктор Сон~Doctor Sleep",
            "Кристина~Christine|Тёмная башня~The Dark Tower|Дети кукурузы~Children of the Corn|Останься со мной~Stand by Me|Бегущий человек~The Running Man|Игра Джералда~Geralds Game",
            "Куджо~Cujo|Мёртвая зона~The Dead Zone|Долорес Клейборн~Dolores Claiborne|Худеющий~Thinner|Мобильник~Cell|Воспламеняющая взглядом~Порождающая огонь~Firestarter",
            "Способный ученик~Apt Pupil|Тайное окно~Secret Window|1922|Ловец снов~Dreamcatcher|Нужные вещи~Needful Things|Сердца в Атлантиде~Hearts in Atlantis|Ночная смена~Graveyard Shift",
        ),
        (
            "cinema_soviet",
            "Назови советскую кинокомедию, вышедшую в 1960-х или 1970-х годах.",
            "Подойдут и музыкальные, и лирические комедии, в том числе телевизионные.",
            "Бриллиантовая рука~The Diamond Arm|Иван Васильевич меняет профессию~Иван Васильевич~Ivan Vasilievich Changes Profession|Кавказская пленница, или Новые приключения Шурика~Кавказская пленница~Kidnapping Caucasian Style|Джентльмены удачи~Gentlemen of Fortune",
            "Операция «Ы» и другие приключения Шурика~Операция Ы~Operation Y|Ирония судьбы, или С лёгким паром!~Ирония судьбы~С лёгким паром~The Irony of Fate|Служебный роман~Office Romance|Девчата~The Girls|Двенадцать стульев~12 стульев~The Twelve Chairs",
            "Афоня~Afonya|Мимино~Mimino|Берегись автомобиля~Beware of the Car|Полосатый рейс~Striped Trip|Невероятные приключения итальянцев в России~Итальянцы в России~Unbelievable Adventures of Italians in Russia",
            "Добро пожаловать, или Посторонним вход воспрещён~Посторонним вход воспрещён~Welcome or No Trespassing|Старики-разбойники~Old Men Robbers|Зигзаг удачи~Zigzag of Success|Большая перемена~Big School Break|Три плюс два~3 плюс 2~Three Plus Two",
            "Не может быть!~It Cant Be|Золотой телёнок~The Golden Calf|Семь стариков и одна девушка~7 стариков и одна девушка|Свадьба в Малиновке~Wedding in Malinovka|Соломенная шляпка~The Straw Hat",
        ),
        (
            "cinema_ghibli",
            "Назови полнометражный мультфильм японской студии «Гибли».",
            "Нужны работы самой студии, включая фильмы Такахаты и обоих Миядзаки.",
            "Унесённые призраками~Spirited Away|Ходячий замок~Howls Moving Castle|Мой сосед Тоторо~Тоторо~My Neighbor Totoro~My Neighbour Totoro",
            "Принцесса Мононоке~Мононоке~Princess Mononoke|Ведьмина служба доставки~Kikis Delivery Service|Мальчик и птица~Как поживаете~The Boy and the Heron|Рыбка Поньо на утёсе~Поньо~Рыбка Поньо~Ponyo",
            "Небесный замок Лапута~Лапута~Castle in the Sky|Могила светлячков~Grave of the Fireflies|Ветер крепчает~The Wind Rises|Порко Россо~Porco Rosso",
            "Шёпот сердца~Whisper of the Heart|Возвращение кота~The Cat Returns|Ариэтти из страны лилипутов~Ариэтти~Arrietty~The Secret World of Arrietty|Сказание о принцессе Кагуя~Принцесса Кагуя~The Tale of the Princess Kaguya",
            "Ещё вчера~Only Yesterday|Со склонов Кокурико~From Up on Poppy Hill|Воспоминания о Марни~Когда здесь была Марни~When Marnie Was There|Сказания Земноморья~Tales from Earthsea|Мои соседи Ямада~My Neighbors the Yamadas|Помпоко: Война тануки~Помпоко~Pom Poko",
        ),
        (
            "cinema_sound",
            "В каком игровом фильме главный герой играет на инструменте или поёт на сцене?",
            "От занятий в консерватории до большого рок-концерта. Укажи название фильма.",
            "Богемская рапсодия~Bohemian Rhapsody|Одержимость~Whiplash|Ла-Ла Ленд~La La Land|Звезда родилась~A Star Is Born",
            "Пианист~The Pianist|Рокетмен~Rocketman|Элвис~Elvis|Восьмая миля~8 миля~8 Mile|Школа рока~School of Rock",
            "Амадей~Amadeus|Легенда о пианисте~The Legend of 1900|Переступить черту~Walk the Line|Рэй~Ray|Стиляги~Hipsters",
            "Внутри Льюина Дэвиса~Inside Llewyn Davis|Звук металла~Sound of Metal|Август Раш~August Rush|Жизнь в розовом цвете~La Vie en Rose",
            "Пианино~The Piano|Блеск~Shine|Однажды~Once|Человек-оркестр~The One Man Band|Джуди~Judy",
        ),
        (
            "cinema_comic",
            "Какой игровой фильм основан на комиксе, манге или графическом романе?",
            "Есть и детективы, и истории без единого супергероя.",
            "Человек-паук~Spider Man|Бэтмен~Batman|Мстители~The Avengers~Avengers|Железный человек~Iron Man|Дэдпул~Deadpool",
            "Тёмный рыцарь~The Dark Knight|Люди Икс~Люди X~X Men|Супермен~Superman|Стражи Галактики~Guardians of the Galaxy|Маска~The Mask",
            "Город грехов~Sin City|Хранители~Watchmen|V — значит вендетта~В значит вендетта~V for Vendetta|Хеллбой: Герой из пекла~Хеллбой~Hellboy|300 спартанцев~300",
            "Скотт Пилигрим против всех~Скотт Пилигрим~Scott Pilgrim vs the World|Призрак в доспехах~Ghost in the Shell|Алита: Боевой ангел~Алита~Alita Battle Angel|Ворон~The Crow",
            "Проклятый путь~Road to Perdition|Олдбой~Oldboy|Оправданная жестокость~A History of Violence|Сквозь снег~Snowpiercer|Мир призраков~Ghost World|РЭД~RED",
        ),
        (
            "cinema_heist",
            "В каком фильме важная часть сюжета — планирование или совершение ограбления?",
            "Целью может быть банк, казино, музей, хранилище или грузовик.",
            "Одиннадцать друзей Оушена~11 друзей Оушена~Oceans Eleven|Иллюзия обмана~Now You See Me|Форсаж 5~Fast Five|Малыш на драйве~Baby Driver",
            "Ограбление по-итальянски~The Italian Job|Схватка~Heat|Ограбление по-английски~The Bank Job|Большой куш~Snatch|Не пойман — не вор~Inside Man",
            "Город воров~The Town|Карты, деньги, два ствола~Карты деньги 2 ствола~Lock Stock and Two Smoking Barrels|Восемь подруг Оушена~8 подруг Оушена~Oceans Eight~Oceans 8",
            "На гребне волны~Point Break|Удача Логана~Logan Lucky|Афера Томаса Крауна~The Thomas Crown Affair|Любой ценой~Hell or High Water",
            "Убийство~The Killing|Собачий полдень~Dog Day Afternoon|Как украсть миллион~How to Steal a Million|Вор~Thief|Медвежатник~The Score|Красный круг~Le Cercle Rouge",
        ),
        (
            "cinema_number",
            "В русском названии какого фильма есть число, помимо номера продолжения?",
            "Засчитываются числа и цифрами, и прописью. Вспомни также названия с годом.",
            "12~Двенадцать|Три плюс два~3 плюс 2~Three Plus Two|Семь~Se7en~Seven~7|Пятый элемент~The Fifth Element|300 спартанцев~300",
            "Двенадцать стульев~12 стульев~The Twelve Chairs|Одиннадцать друзей Оушена~11 друзей Оушена~Oceans Eleven|Восемь подруг Оушена~8 подруг Оушена~Oceans 8|Двенадцать обезьян~12 обезьян~12 Monkeys~Twelve Monkeys|Двенадцать разгневанных мужчин~12 разгневанных мужчин~12 Angry Men",
            "Семь жизней~7 жизней~Seven Pounds|Шестое чувство~The Sixth Sense|Пятьдесят оттенков серого~50 оттенков серого~Fifty Shades of Grey|2012|1917",
            "28 дней спустя~Двадцать восемь дней спустя~28 Days Later|127 часов~Сто двадцать семь часов~127 Hours|Три билборда на границе Эббинга, Миссури~Три билборда~Three Billboards Outside Ebbing Missouri|Четыре свадьбы и одни похороны~Four Weddings and a Funeral|8 миля~Восьмая миля~8 Mile",
            "1408|21 грамм~Двадцать один грамм~21 Grams|39 ступеней~Тридцать девять ступеней~The 39 Steps|Восемь с половиной~8 с половиной~8 1 2|Двадцать дней без войны~20 дней без войны|Три тополя на Плющихе~3 тополя на Плющихе",
        ),
    ],
    "music": [
        (
            "music_bond",
            "Кто записал заглавную песню к фильму о Джеймсе Бонде?",
            "Назови певца, певицу или группу. Подойдут и участники заглавных дуэтов.",
            "Адель~Adele|Билли Айлиш~Айлиш~Billie Eilish|Мадонна~Madonna|Тина Тёрнер~Тёрнер~Tina Turner",
            "Пол Маккартни и Wings~Пол Маккартни~Маккартни~Wings~Paul McCartney~Paul McCartney and Wings|Сэм Смит~Сэм Смитт~Sam Smith|Ширли Бэсси~Ширли Басси~Бэсси~Shirley Bassey|Duran Duran~Дюран Дюран",
            "A-ha~Аха|Крис Корнелл~Корнелл~Chris Cornell|Джек Уайт~Jack White|Алиша Киз~Алисия Киз~Alicia Keys|Том Джонс~Tom Jones",
            "Нэнси Синатра~Nancy Sinatra|Шерил Кроу~Sheryl Crow|Garbage~Гарбидж~Гарбэдж|Карли Саймон~Carly Simon",
            "Лулу~Lulu|Рита Кулидж~Rita Coolidge|Шина Истон~Sheena Easton|Глэдис Найт~Gladys Knight|Мэтт Монро~Matt Monro",
        ),
        (
            "music_euro",
            "Кто побеждал на «Евровидении» с 2000 по 2025 год включительно?",
            "Введи имя исполнителя или название группы. Повторный победитель считается раз.",
            "Дима Билан~Билан~Дмитрий Билан~Dima Bilan|Александр Рыбак~Рыбак~Alexander Rybak|Måneskin~Maneskin~Манескин~Монескин|Лорин~Лорен~Loreen|Кончита Вурст~Кончита~Conchita Wurst",
            "Lordi~Лорди|Руслана~Руслана Лыжичко~Ruslana|Джамала~Jamala|Kalush Orchestra~Калуш Оркестра~Калуш~Kalush|Nemo~Немо",
            "Нетта~Нетта Барзилай~Netta~Netta Barzilai|Дункан Лоуренс~Дункан Лоренс~Duncan Laurence|Лена Майер-Ландрут~Лена~Lena~Lena Meyer Landrut|JJ~Джей Джей~Йоханнес Пич~Johannes Pietsch",
            "Манс Зелмерлёв~Манс Сельмерлёв~Mans Zelmerlow~Måns Zelmerlöw|Сальвадор Собрал~Собрал~Salvador Sobral|Эль и Никки~Эл и Никки~Ell and Nikki~Ell Nikki~Эльдар и Нигяр|Елена Папаризу~Хелена Папаризу~Helena Paparizou|Мария Шерифович~Шерифович~Marija Serifovic",
            "Братья Олсен~Олсен~Olsen Brothers|Танель Падар, Дэйв Бентон и 2XL~Танель Падар~Дэйв Бентон~Дейв Бентон~Tanel Padar~Dave Benton~2XL|Мари Эн~Мари Н~Мария Наумова~Marie N|Сертаб Эренер~Сертаб~Sertab Erener|Эммили де Форест~Эмели де Форест~Emmelie de Forest",
        ),
        (
            "music_live",
            "Кто выступал на стадионе «Уэмбли» в Лондоне на Live Aid в 1985 году?",
            "Назови группу или сольного исполнителя с британской площадки фестиваля.",
            "Queen~Куин~Квин~Фредди Меркьюри~Freddie Mercury|Элтон Джон~Elton John|Дэвид Боуи~Боуи~David Bowie|Пол Маккартни~Маккартни~Paul McCartney",
            "U2~Ю ту~Ю2~Боно~Bono|Стинг~Sting|Фил Коллинз~Фил Коллинс~Phil Collins|The Who~Ху~Зе Ху",
            "Dire Straits~Дайр Стрейтс~Дайр Стрэйтс|Элвис Костелло~Elvis Costello|Брайан Ферри~Bryan Ferry",
            "Status Quo~Статус Кво|Spandau Ballet~Спандау Балет|Sade~Шаде|Adam Ant~Адам Ант",
            "The Boomtown Rats~Boomtown Rats~Боб Гелдоф~Bob Geldof|Ultravox~Ультравокс|Nik Kershaw~Ник Кершоу|Howard Jones~Ховард Джонс~Говард Джонс|Alison Moyet~Элисон Мойе",
        ),
        (
            "music_beatles",
            "Какую песню The Beatles выпустили в студийной записи до конца 1970 года?",
            "Укажи название, без исполнителя. Подойдут и синглы, и песни с альбомов.",
            "Yesterday~Естедей~Йестердей~Вчера|Let It Be~Лет ит би|Hey Jude~Хей Джуд~Эй Джуд|Yellow Submarine~Жёлтая подводная лодка|Help!~Хелп",
            "Come Together~Кам тугезер|All You Need Is Love~Всё что тебе нужно это любовь|Here Comes the Sun~Хир камс зе сан|Love Me Do~Лав ми ду|Twist and Shout~Твист энд шаут",
            "Michelle~Мишель|Something~Самсинг|Back in the U.S.S.R.~Назад в СССР~Back in USSR|Eleanor Rigby~Элеанор Ригби|A Hard Day’s Night~Вечер трудного дня|Ob-La-Di, Ob-La-Da~Об ла ди об ла да",
            "Strawberry Fields Forever~Земляничные поляны навсегда|Penny Lane~Пенни Лейн|Lucy in the Sky with Diamonds~Люси в небесах с алмазами|Blackbird~Чёрный дрозд|While My Guitar Gently Weeps~Пока моя гитара тихо плачет|Get Back~Гет бэк",
            "Across the Universe~Через Вселенную|Norwegian Wood~Norwegian Wood This Bird Has Flown~Норвежское дерево|A Day in the Life~День из жизни|In My Life~В моей жизни|I Am the Walrus~Я морж|Octopus’s Garden~Сад осьминога",
        ),
        (
            "music_queen",
            "Назови песню группы Queen, записанную при жизни Фредди Меркьюри.",
            "Вспомни гимны со стадионов, песни для кино и ранние пластинки.",
            "Bohemian Rhapsody~Богемская рапсодия|We Will Rock You~Ви вил рок ю~Ви вилл рок ю|We Are the Champions~Мы чемпионы~Ви ар зе чемпионс|The Show Must Go On~Шоу должно продолжаться~Шоу маст гоу он",
            "Don't Stop Me Now~Донт стоп ми нау|I Want to Break Free~Ай вонт ту брейк фри|Another One Bites the Dust~Ещё один повержен в прах|Somebody to Love~Самбади ту лав|Radio Ga Ga~Радио га га",
            "Under Pressure~Под давлением~Андер прешер|Killer Queen~Киллер Квин|Love of My Life~Любовь моей жизни|Who Wants to Live Forever~Кто хочет жить вечно|A Kind of Magic~Э кайнд оф мэджик",
            "Crazy Little Thing Called Love~Безумная вещичка под названием любовь|I Want It All~Я хочу всё|Bicycle Race~Велогонка|Fat Bottomed Girls~Фэт боттомд герлз|Friends Will Be Friends~Друзья останутся друзьями",
            "Innuendo~Иннуэндо|Seven Seas of Rhye~Семь морей Рай|Good Old-Fashioned Lover Boy~Старомодный влюблённый парень|The March of the Black Queen~Марш чёрной королевы|Stone Cold Crazy~Стоун колд крейзи|Princes of the Universe~Принцы Вселенной",
        ),
        (
            "music_kino",
            "Какую песню Виктор Цой записал с группой «Кино»?",
            "От акустических записей ранних лет до записей последних лет группы.",
            "Группа крови~Blood Type|Звезда по имени Солнце~A Star Called Sun|Перемен!~Хочу перемен~Мы ждём перемен~Changes|Кукушка~Cuckoo|Пачка сигарет~Pack of Cigarettes",
            "Спокойная ночь~Good Night|Восьмиклассница~8 классница|Последний герой~The Last Hero|Когда твоя девушка больна|Закрой за мной дверь, я ухожу~Закрой за мной дверь",
            "Место для шага вперёд|Песня без слов~Song Without Words|Бошетунмай|Алюминиевые огурцы|Видели ночь|Мама, мы все сошли с ума",
            "Электричка|Время есть, а денег нет|Печаль~Sorrow|Мои друзья~My Friends|Война~War|В наших глазах",
            "Муравейник|Стук|Сказка|Транквилизатор|Солнечные дни|Дождь для нас|Каждую ночь",
        ),
        (
            "music_strings",
            "У какого музыкального инструмента основной звук рождают колеблющиеся струны?",
            "Струны можно щипать, тереть смычком или ударять по ним молоточками.",
            "Гитара~Акустическая гитара~Классическая гитара~Guitar|Скрипка~Violin|Арфа~Harp|Балалайка~Balalaika|Виолончель~Cello",
            "Контрабас~Double Bass|Фортепиано~Пианино~Рояль~Piano|Бас-гитара~Бас гитара электрическая~Bass Guitar|Электрогитара~Electric Guitar|Укулеле~Ukulele",
            "Альт~Viola|Гусли~Gusli|Банджо~Banjo|Мандолина~Mandolin|Лютня~Lute|Клавесин~Harpsichord",
            "Домра~Domra|Домбра~Dombra|Ситар~Sitar|Цимбалы~Cimbalom|Кифара~Kithara|Лира~Lyre|Цитра~Zither",
            "Кото~Koto|Сямисэн~Сямисен~Шамисен~Shamisen|Уд~Oud|Клавикорд~Clavichord|Эрху~Erhu|Кобза~Kobza|Бузуки~Bouzouki",
        ),
        (
            "music_air",
            "Назови духовой инструмент, в который музыкант вдувает воздух.",
            "Вспомни джаз, симфонический оркестр, уличные ансамбли и народную музыку.",
            "Флейта~Поперечная флейта~Flute|Труба~Trumpet|Саксофон~Saxophone|Дудка~Дудочка",
            "Кларнет~Clarinet|Тромбон~Trombone|Туба~Tuba|Волынка~Bagpipes|Губная гармоника~Губная гармошка~Harmonica",
            "Валторна~French Horn|Гобой~Oboe|Фагот~Bassoon|Блокфлейта~Recorder|Флейта-пикколо~Пикколо~Piccolo|Свирель",
            "Дудук~Duduk|Окарина~Ocarina|Горн~Bugle|Корнет~Cornet|Рожок~Пастуший рожок|Флейта Пана~Панфлейта~Pan Flute",
            "Английский рожок~Cor Anglais~English Horn|Диджериду~Didgeridoo|Сузафон~Sousaphone|Эвфониум~Эуфониум~Euphonium|Флюгельгорн~Flugelhorn|Контрафагот~Contrabassoon|Сякухати~Shakuhachi|Зурна~Zurna",
        ),
        (
            "music_screen",
            "Кто сочинил оригинальную музыку хотя бы к одному полнометражному фильму?",
            "Вспомни композиторов из титров советского, голливудского и японского кино.",
            "Ханс Циммер~Циммер~Ханс Зиммер~Зиммер~Hans Zimmer|Эннио Морриконе~Морриконе~Ennio Morricone|Джон Уильямс~Уильямс~Джон Вильямс~John Williams",
            "Александр Зацепин~Зацепин~Alexander Zatsepin|Эдуард Артемьев~Артемьев~Eduard Artemyev|Исаак Дунаевский~И Дунаевский~Isaak Dunayevsky|Максим Дунаевский~М Дунаевский~Maxim Dunayevsky|Джо Хисаиси~Хисаиси~Дзё Хисаиси~Joe Hisaishi",
            "Говард Шор~Шор~Howard Shore|Алан Сильвестри~Сильвестри~Alan Silvestri|Дэнни Эльфман~Эльфман~Danny Elfman|Джеймс Хорнер~Хорнер~James Horner|Ян Тирсен~Тирсен~Yann Tiersen",
            "Микаэл Таривердиев~Таривердиев~Mikael Tariverdiev|Владимир Дашкевич~Дашкевич~Vladimir Dashkevich|Геннадий Гладков~Гладков~Gennady Gladkov|Дмитрий Шостакович~Шостакович~Dmitri Shostakovich|Сергей Прокофьев~Прокофьев~Sergei Prokofiev",
            "Хильдур Гуднадоуттир~Хильдур Гуднадоттир~Hildur Gudnadottir|Рюити Сакамото~Сакамото~Ryuichi Sakamoto|Нино Рота~Рота~Nino Rota|Александр Деспла~Деспла~Alexandre Desplat|Алексей Рыбников~Рыбников~Alexey Rybnikov|Альфред Шнитке~Шнитке~Alfred Schnittke",
        ),
        (
            "music_opera",
            "Какую оперу могли бы поставить на сцене? Назови произведение.",
            "Нужна опера. Подойдут и русская классика, и итальянское бельканто.",
            "Кармен~Carmen|Евгений Онегин~Онегин~Eugene Onegin|Аида~Aida|Травиата~Травиата Верди~La Traviata|Севильский цирюльник~The Barber of Seville~Il Barbiere di Siviglia",
            "Свадьба Фигаро~Женитьба Фигаро~The Marriage of Figaro~Le Nozze di Figaro|Волшебная флейта~The Magic Flute~Die Zauberflote|Пиковая дама~The Queen of Spades|Борис Годунов~Boris Godunov|Князь Игорь~Prince Igor",
            "Руслан и Людмила~Ruslan and Lyudmila|Риголетто~Rigoletto|Тоска~Tosca|Богема~La Boheme|Мадам Баттерфляй~Чио Чио Сан~Madama Butterfly",
            "Турандот~Turandot|Дон Жуан~Don Giovanni|Отелло~Otello|Фауст~Faust|Иоланта~Iolanta|Иван Сусанин~Жизнь за царя~A Life for the Tsar",
            "Хованщина~Khovanshchina|Садко~Sadko|Любовный напиток~Lelisir damore|Набукко~Nabucco|Любовь к трём апельсинам~The Love for Three Oranges|Воццек~Wozzeck|Сельская честь~Cavalleria Rusticana",
        ),
        (
            "music_grammy",
            "Какой альбом взял «Грэмми» как альбом года на церемониях 2000–2025 годов?",
            "Считаем год вручения. У Адель два победивших альбома с числами.",
            "1989~Тейлор Свифт 1989|21~Адель 21~Adele 21|25~Адель 25~Adele 25|Midnights~Миднайтс|Cowboy Carter~Ковбой Картер",
            "Random Access Memories~Рандом Аксесс Меморис|Folklore~Фольклор|Fearless~Фирлесс|Harry’s House~Дом Гарри|24K Magic~24 карат мэджик",
            "Supernatural~Супернатурал|When We All Fall Asleep, Where Do We Go?~When We All Fall Asleep|Babel~Бабель~Вавилон|Golden Hour~Золотой час|The Suburbs~Сабербс",
            "Come Away with Me~Кам эвэй виз ми|We Are~Ви ар|Morning Phase~Морнинг фейз|How to Dismantle an Atomic Bomb~Как разобрать атомную бомбу|Raising Sand~Рейзинг сэнд",
            "Two Against Nature~Двое против природы|O Brother, Where Art Thou?~О где же ты брат|Speakerboxxx/The Love Below~Speakerboxxx~The Love Below|Genius Loves Company~Гениус лавс компани|Taking the Long Way~Тейкинг зе лонг вэй|River: The Joni Letters~The Joni Letters",
        ),
        (
            "music_numbers",
            "В названии какой группы есть цифра или числительное?",
            "Вспомни коллективы, в названии которых есть возраст или номер.",
            "Би-2~Би два~Bi 2|5’nizza~Пятница~5ницца~Пятницца|Maroon 5~Марун 5~Марун файв|U2~Ю ту~Ю2",
            "Uma2rman~Уматурман~Ума 2 рман|Blink-182~Блинк 182|Sum 41~Сам 41~Сум 41|5ive~Five~Файв|30 Seconds to Mars~Thirty Seconds to Mars~30 секунд до Марса",
            "5 Seconds of Summer~5SOS~5 секунд лета|The Jackson 5~Jackson 5~Джексон 5|B-52’s~The B 52s~Би 52|UB40~Юби 40|The 1975~1975",
            "7Б~7Б группа~Семь Б|25/17~Двадцать пять семнадцать|2 Unlimited~Ту Анлимитед|East 17~Ист 17|3 Doors Down~Три Дорс Даун",
            "Level 42~Левел 42|Eiffel 65~Эйфель 65|4 Non Blondes~Четыре не блондинки|D12~Ди 12|311~Three Eleven|The 5th Dimension~5th Dimension",
        ),
        (
            "music_color",
            "В названии какой песни есть слово, обозначающее цвет?",
            "Назови саму песню на русском или английском, от поп-музыки до тяжёлого рока.",
            "Белые розы~White Roses|Чёрный бумер~Чёрный Бумер Серёга|Синий иней~Blue Frost|Розовое вино~Pink Wine|Yellow~Йеллоу~Coldplay Yellow",
            "Чёрный ворон~Чёрный ворон народная|Белая ночь~Белая ночь Форум|Голубой вагон~Голубой вагон Шаинского|Purple Rain~Пурпурный дождь|Paint It Black~Пейнт ит блэк",
            "Синий платочек~Синий платок|Чёрные глаза~Черные глаза Айдамир Мугу|Оранжевая песня~Оранжевое небо|Back in Black~Бэк ин блэк|Black or White~Чёрное или белое",
            "Blue (Da Ba Dee)~Blue~Блю да ба ди|Black Hole Sun~Блэк хоул сан|White Christmas~Белое Рождество|Red Red Wine~Красное красное вино",
            "Blue Suede Shoes~Синие замшевые туфли|White Rabbit~Белый кролик|Brown Eyed Girl~Кареглазая девушка|Pink Moon~Розовая луна|A Whiter Shade of Pale~Whiter Shade of Pale",
        ),
        (
            "music_cities",
            "В названии какой песни прямо назван город?",
            "Подходят и старые названия городов, и песни на английском.",
            "Москва~Moscow|В Питере — пить~В Питере пить Ленинград|Лондон, гудбай~London Goodbye|New York, New York~Нью Йорк Нью Йорк~Theme from New York New York",
            "Москва — Владивосток~Moscow Vladivostok|Владивосток 2000~Владивосток две тысячи|Moscow Never Sleeps~Москва никогда не спит|Барселона~Barcelona",
            "Город Сочи~В городе Сочи|Еду в Магадан~Магадан|London Calling~Лондон зовёт|Englishman in New York~Англичанин в Нью Йорке",
            "Сан-Франциско~San Francisco~San Francisco Be Sure to Wear Flowers in Your Hair|Viva Las Vegas~Вива Лас Вегас|Budapest~Будапешт|Paris~Париж|Vienna~Вена",
            "Streets of Philadelphia~Улицы Филадельфии|Walking in Memphis~Прогулка по Мемфису|Amsterdam~Амстердам|Belfast~Белфаст|One Night in Bangkok~Одна ночь в Бангкоке",
        ),
        (
            "music_animals",
            "В названии какой музыкальной группы есть название животного или птицы?",
            "Подойдут русские группы и иностранные коллективы. Насекомых тоже считаем.",
            "Божья Коровка~Божья коровка группа|Scorpions~Скорпионс~Скорпионы|Eagles~The Eagles~Иглз~Орлы",
            "Белый орёл~White Eagle|Маша и Медведи~Маша и медведи группа|Тараканы!~Тараканы группа|Arctic Monkeys~Арктик Манкис~Арктические обезьяны",
            "Чиж и Ко~Чиж и компания~Чиж|Наутилус Помпилиус~Nautilus Pompilius~Наутилус|The Pussycat Dolls~Пуссикэт Доллс|Three Dog Night~Три Дог Найт",
            "Counting Crows~Каунтинг Кроуз|The Stray Cats~Stray Cats~Стрей Кэтс|Papa Roach~Папа Роуч|Iron Butterfly~Железная бабочка",
            "Fleet Foxes~Флит Фоксес|Wolf Alice~Вулф Элис|The Turtles~Тёртлз~Черепахи|The Flamingos~Фламингос|Cage the Elephant~Кейдж зе Элефант",
        ),
    ],
}

# Источники для сверки фактов и локализованных названий. При импорте сеть не нужна.
# Фильмы с временной петлёй и названия в российском прокате:
# https://www.rottentomatoes.com/m/arq
# https://www.rottentomatoes.com/m/the_map_of_tiny_perfect_things
# https://www.kinopoisk.ru/film/1346672/
# https://www.kinopoisk.ru/film/1094601/
# https://www.kinopoisk.ru/film/493948/
# https://www.kinopoisk.ru/film/301225/
# https://www.kinopoisk.ru/film/256447/
# Фильмы о поездах и русский вариант названия The Midnight Meat Train:
# https://www.kinopoisk.ru/lists/m_act%5Bkeyword%5D/26559888/
# https://www.kinopoisk.ru/film/258775/
# Главная награда Академии, годы церемоний:
# https://awardsdatabase.oscars.org/search
# https://www.oscars.org/oscars/ceremonies/2000
# https://www.oscars.org/oscars/ceremonies/2025
# Фильмографии студий, режиссёра и экранизации:
# https://www.pixar.com/feature-films/
# https://www.ghibli.jp/works/
# https://amblin.com/movie/spielberg/
# https://stephenking.com/works/movie/index.html
# Исполнители песен бондианы:
# https://www.007.com/billie-eilish-announced-for-no-time-to-die-title-song/
# https://www.007.com/focus-week-view-kill/
# https://www.007.com/the-films/casino-royale
# https://de.wikipedia.org/wiki/Liste_der_James-Bond-Titellieder
# Участники Live Aid и победители Евровидения:
# https://www.radiox.co.uk/features/live-aid-1985-line-up-setlist-headliners-bill/
# https://eurovision.tv/sites/default/files/uploads/2023-04/EUROVISION%202023%20MEDIA%20HANDBOOK.pdf#page=63
# https://www.eurovisioon.ee/eng/winners.php
# Каталог песен, дискографии, опера и музыкальные награды:
# https://www.thebeatles.com/songs
# https://www.hollywoodrecords.com/press/queen/
# https://ivankornev.com/ru/articles/music/rock/diskografiya-kino-spisok-pesen-albomy-strimingi/
# https://www.classical-music.com/features/works/best-operas
# https://www.grammy.com/awards/categories/album-of-the-year/
# https://www.grammy.com/news/album-of-the-year-grammy-winners-00s-and-10s/
# https://www.grammy.com/awards/categories/album-of-the-year/2025/
