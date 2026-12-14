"""Original questions for cars and sports. The five tiers run from familiar to unusual."""

PACK = {
    "cars": [
        (
            "cars_lights",
            "Какая серийная машина подмигивает подъёмными фарами?",
            "Подойдёт модель, у которой хотя бы в одном поколении фары прятались.",
            "Mazda MX-5~Miata~MX5~Миата~Мазда МХ5~Мазда Миата|Mazda RX-7~RX7~Мазда РХ7|Toyota Supra~Супра~Supra~Тойота Супра",
            "Ferrari F40~F40~Феррари Ф40|Lamborghini Countach~Countach~Каунтач~Кунташ|Honda NSX~Acura NSX~NSX~Хонда НСХ",
            "Toyota Celica~Celica~Селика~Тойота Селика|Chevrolet Corvette~Corvette~Корвет~Шевроле Корвет|BMW 8 Series~BMW E31~E31~БМВ Е31",
            "Pontiac Firebird~Firebird~Файрберд|Toyota MR2~MR2~Тойота МР2|Ferrari Testarossa~Testarossa~Тестаросса",
            "Porsche 914~914~Порше 914|Mitsubishi Starion~Starion~Старьон~Старион|Lotus Esprit~Esprit~Лотус Эсприт~Эсприт",
        ),
        (
            "cars_rear",
            "У какой машины двигатель с завода стоял за задней осью?",
            "Вспомни и народные малолитражки, и заднемоторные спорткары.",
            "Porsche 911~Порше 911~911|Volkswagen Beetle~VW Beetle~Фольксваген Жук~Жук~Beetle~Käfer|ЗАЗ-965~Запорожец 965~Горбатый~ZAZ 965~965",
            "Smart Fortwo~Смарт Форту~Fortwo|Fiat 500~Фиат 500~Nuova 500|Renault Twingo III~Рено Твинго~Twingo~Renault Twingo",
            "Porsche 356~Порше 356~356|Fiat 600~Фиат 600|Chevrolet Corvair~Корвейр~Corvair",
            "Renault Dauphine~Дофин~Dauphine|Porsche 959~Порше 959~959|Tatra 603~Татра 603",
            "Renault 4CV~Рено 4CV~4CV|Fiat 850~Фиат 850|Tatra 87~Татра 87",
        ),
        (
            "cars_mans",
            "Машина какой марки побеждала в абсолютном зачёте «24 часов Ле-Мана»?",
            "Вспомни победителей с первого старта в 1923 году по 2024 год включительно.",
            "Ferrari~Феррари|Porsche~Порше~Порш|Ford~Форд",
            "Audi~Ауди|Toyota~Тойота|Mercedes-Benz~Mercedes~Мерседес~Мерседес Бенц",
            "Bentley~Бентли|Jaguar~Ягуар|BMW~БМВ",
            "Mazda~Мазда|Peugeot~Пежо|McLaren~Макларен",
            "Alfa Romeo~Альфа Ромео|Aston Martin~Астон Мартин|Bugatti~Бугатти|Matra~Матра|Lorraine-Dietrich~Лорен Дитрих|Chenard et Walcker~Шенар Валькер~Chenard Walcker",
        ),
        (
            "cars_titles",
            "Какая команда выигрывала Кубок конструкторов Формулы-1 к концу 2024 года?",
            "Важен титул всей конюшни. Вспомни и команды, давно покинувшие чемпионат.",
            "Ferrari~Феррари~Scuderia Ferrari|Mercedes~Мерседес~Mercedes AMG|Red Bull~Ред Булл~Red Bull Racing~Рэд Булл",
            "McLaren~Макларен|Williams~Уильямс~Вильямс|Renault~Рено",
            "Lotus~Лотус~Team Lotus|Benetton~Бенеттон|Brawn GP~Браун~Браун ГП~Brawn",
            "Brabham~Брэбем~Брабем~Брэбхэм|Tyrrell~Тиррелл~Тиррел|Cooper~Купер",
            "Vanwall~Вануолл~Ванволл|Matra~Матра|BRM~БРМ~British Racing Motors",
        ),
        (
            "cars_animals",
            "В имени какой серийной модели авто прячется название животного?",
            "Подойдёт и насекомое, и птица. Назови модель, можно без марки.",
            "Ford Mustang~Mustang~Мустанг~Форд Мустанг|Volkswagen Beetle~Beetle~Жук~Фольксваген Жук|Dodge Viper~Viper~Вайпер~Додж Вайпер",
            "Ford Puma~Пума~Puma~Форд Пума|Fiat Panda~Panda~Панда~Фиат Панда|Chevrolet Impala~Impala~Импала~Шевроле Импала",
            "Mitsubishi Colt~Colt~Кольт~Митсубиси Кольт|Ford Bronco~Bronco~Бронко~Форд Бронко|Ford Falcon~Falcon~Фалькон~Фэлкон",
            "Plymouth Barracuda~Barracuda~Барракуда|Mercury Cougar~Cougar~Кугуар|Volkswagen Fox~VW Fox~Fox~Фокс",
            "Hudson Hornet~Хадсон Хорнет~Hornet~Хорнет|Studebaker Lark~Lark~Ларк|Dodge Ram~Ram~Додж Рам~Рам",
        ),
        (
            "cars_places",
            "Какую серийную модель выпускала испанская марка SEAT?",
            "Ищи названия на карте Испании. Подходят и модели с числовыми индексами.",
            "Ibiza~Ибица~Сеат Ибица~Seat Ibiza~Ибиза|León~Leon~Леон~Seat Leon~Сеат Леон|Toledo~Толедо~Seat Toledo",
            "Alhambra~Альхамбра~Альгамбра~Seat Alhambra|Córdoba~Cordoba~Кордоба~Seat Cordoba|Altea~Альтеа~Seat Altea",
            "Ateca~Атека~Seat Ateca|Arona~Арона~Seat Arona|Tarraco~Таррако~Seat Tarraco",
            "Arosa~Ароса~Ароза~Seat Arosa|Exeo~Эксео~Seat Exeo|Marbella~Марбелья~Марбелла~Seat Marbella",
            "Ronda~Ронда~Seat Ronda|Málaga~Malaga~Малага~Seat Malaga|Fura~Фура~Seat Fura",
        ),
        (
            "cars_doors",
            "У какой серийной машины хотя бы одна боковая дверь открывается вверх?",
            "Вспомни «ножницы», «крыло чайки» или двери типа «бабочка».",
            "Lamborghini Aventador~Авентадор~Aventador|Tesla Model X~Model X~Тесла Модель Икс~Тесла Х|DeLorean DMC-12~DeLorean~DMC 12~Делориан~Де Лореан",
            "Mercedes-Benz 300 SL~300 SL~Мерседес 300 SL~Gullwing|Mercedes-Benz SLS AMG~SLS~SLS AMG~Мерседес СЛС|BMW i8~БМВ i8~i8",
            "Lamborghini Diablo~Diablo~Диабло|McLaren F1~Макларен Ф1|Ferrari Enzo~Энцо~Enzo~Феррари Энцо",
            "LaFerrari~Лаферрари~Ferrari LaFerrari|McLaren P1~Макларен П1|Maserati MC20~MC20~Мазерати МС20",
            "Toyota Sera~Тойота Сера~Sera|McLaren Artura~Артура~Artura|Ferrari Daytona SP3~Daytona SP3~Дайтона SP3",
        ),
        (
            "cars_electric",
            "Назови серийный легковой автомобиль, у которого есть версия без ДВС.",
            "Нужен электромобиль с тяговой батареей, которую заряжают от сети.",
            "Tesla Model 3~Model 3~Тесла Модель 3~Тесла 3|Tesla Model S~Model S~Тесла Модель С~Тесла С|Nissan Leaf~Leaf~Ниссан Лиф~Лиф",
            "Tesla Model Y~Model Y~Тесла Y~Тесла Модель Игрек|Tesla Model X~Model X~Тесла Х|Porsche Taycan~Taycan~Тайкан~Порше Тайкан",
            "BMW i3~БМВ i3~i3|Hyundai Ioniq 5~Ioniq 5~Ионик 5~Хендай Ионик 5|Kia EV6~EV6~Киа EV6",
            "Renault Zoe~Zoe~Рено Зое~Рено Зоэ|Volkswagen ID.3~ID3~VW ID3~Фольксваген ID3|Audi e-tron GT~e-tron GT~Ауди е трон GT",
            "Chevrolet Bolt EV~Bolt~Шевроле Болт~Chevrolet Bolt|Jaguar I-Pace~Ягуар Ай Пейс~I Pace|Honda e~Хонда е",
        ),
        (
            "cars_twelve",
            "Какую серийную модель можно было купить с двигателем V12?",
            "Подходят даже дизельные модели и гибриды с таким мотором.",
            "Lamborghini Aventador~Aventador~Авентадор|Lamborghini Diablo~Diablo~Диабло|Mercedes-Benz S 600~Mercedes S600~Мерседес S600~S600~Шестисотый",
            "Ferrari Enzo~Энцо~Enzo|BMW 750i~БМВ 750i~750i|McLaren F1~Макларен Ф1",
            "Audi Q7~Ауди Q7~Q7~Q7 V12 TDI|Toyota Century~Тойота Сенчури~Century|Aston Martin DB9~DB9~Астон Мартин DB9",
            "Jaguar E-Type~E Type~Ягуар Е Тайп|Jaguar XJS~Ягуар XJS~XJS|BMW 850i~БМВ 850i~850i",
            "Aston Martin Rapide~Rapide~Рапид Астон Мартин|Ferrari 166 Inter~166 Inter|Lamborghini 350 GT~350 GT~Ламборгини 350 GT",
        ),
        (
            "cars_suv",
            "Какой кроссовер или внедорожник носит эмблему японской марки?",
            "Место сборки может быть любым. Важна страна происхождения марки.",
            "Toyota Land Cruiser~Land Cruiser~Тойота Ленд Крузер~Ленд Крузер~Крузак|Toyota RAV4~Рав4~RAV4~Тойота Рав4|Mitsubishi Pajero~Pajero~Паджеро~Montero~Shogun",
            "Nissan X-Trail~X Trail~Икстрейл~Ниссан Икс Трейл|Nissan Qashqai~Qashqai~Кашкай~Ниссан Кашкай|Honda CR-V~CRV~Хонда СРВ",
            "Subaru Forester~Forester~Субару Форестер~Форестер|Suzuki Jimny~Jimny~Джимни~Сузуки Джимни|Mazda CX-5~CX5~Мазда СХ5",
            "Nissan Patrol~Patrol~Патрол~Ниссан Патрол|Lexus RX~Лексус РХ~RX~Лексус RX|Suzuki Vitara~Vitara~Витара~Сузуки Витара",
            "Isuzu Trooper~Trooper~Исузу Трупер|Daihatsu Terios~Terios~Териос|Honda HR-V~HRV~Хонда ХРВ",
        ),
        (
            "cars_hatch",
            "Назови «горячий» хетчбэк с заводской спортивной версией.",
            "Укажи индекс версии. Вспомни буквы рядом с названием обычного хетчбэка.",
            "Volkswagen Golf GTI~VW Golf GTI~Golf GTI~Гольф GTI~Гольф ГТИ|Honda Civic Type R~Civic Type R~Сивик Тайп Р~Хонда Сивик Тайп Р|Ford Focus RS~Focus RS~Фокус РС",
            "Toyota GR Yaris~GR Yaris~Тойота ГР Ярис~Ярис GR|Ford Fiesta ST~Fiesta ST~Фиеста СТ|Volkswagen Golf R~Golf R~Гольф Р",
            "Renault Mégane RS~Renault Megane RS~Megane RS~Меган РС|Hyundai i30 N~i30N~Хендай i30N|Peugeot 205 GTI~205 GTI~Пежо 205 ГТИ",
            "Renault Clio Williams~Clio Williams~Клио Уильямс|Abarth 500~500 Abarth~Абарт 500|Suzuki Swift Sport~Swift Sport~Свифт Спорт",
            "Lancia Delta Integrale~Delta Integrale~Дельта Интеграле~Lancia Delta HF Integrale|Renault 5 Turbo~Рено 5 Турбо~R5 Turbo|Peugeot 106 Rallye~106 Rallye~Пежо 106 Ралли",
        ),
        (
            "cars_roadster",
            "В какой серийной машине двое могут ехать без крыши?",
            "Ищи строго двухместную открытую версию. Подойдёт и съёмный верх.",
            "Mazda MX-5~Miata~Мазда Миата~Миата~MX5|BMW Z4~БМВ Z4~Z4~БМВ З4|Porsche Boxster~Boxster~Бокстер~Порше Бокстер~718 Boxster",
            "Honda S2000~S2000~Хонда С2000|Audi TT Roadster~TT Roadster~Audi TT~Ауди ТТ|Mercedes-Benz SLK~Mercedes SLK~SLK~Мерседес СЛК",
            "BMW Z3~Z3~БМВ Z3|Lotus Elise~Elise~Элиз~Лотус Элиз|Nissan 370Z Roadster~370Z~Nissan 370Z~Ниссан 370Z",
            "Alfa Romeo Spider~Альфа Ромео Спайдер|Fiat 124 Spider~Фиат 124 Спайдер~124 Spider|Porsche 550 Spyder~Порше 550~550 Spyder",
            "Honda S660~S660~Хонда S660|Alfa Romeo 4C Spider~4C Spider~Альфа Ромео 4С Спайдер|Lotus Exige Roadster~Exige Roadster~Лотус Экзидж Родстер",
        ),
        (
            "cars_british",
            "Какую марку легковых машин основали в Великобритании?",
            "Марка могла сменить владельца или совсем исчезнуть.",
            "Rolls-Royce~Роллс Ройс~Ролс Ройс|Bentley~Бентли|Jaguar~Ягуар",
            "Aston Martin~Астон Мартин|Land Rover~Ленд Ровер~Лэнд Ровер|MINI~Мини",
            "McLaren~Макларен|Lotus~Лотус|MG~Эм Джи~Morris Garages",
            "Rover~Ровер|Morgan~Морган|Triumph~Триумф",
            "TVR~ТВР|Caterham~Катерхэм~Кейтерем|Ariel~Ариэль|Austin~Остин",
        ),
        (
            "cars_italian",
            "У какой марки легковых машин итальянские корни?",
            "Вспомни городские малолитражки и ателье, выпускающие суперкары.",
            "Ferrari~Феррари|Lamborghini~Ламборгини~Ламборджини|Fiat~Фиат",
            "Alfa Romeo~Альфа Ромео|Maserati~Мазерати|Lancia~Лянча~Ланча",
            "Pagani~Пагани|Abarth~Абарт|De Tomaso~Де Томазо~Де Томасо",
            "Autobianchi~Аутобьянки|Innocenti~Инноченти|Dallara~Даллара",
            "Bizzarrini~Биццаррини~Биззарини|Cisitalia~Чизиталия|Cizeta~Чизета",
        ),
        (
            "cars_soviet",
            "Какая легковая машина сошла с конвейера в СССР?",
            "Укажи индекс модели или её собственное имя. Подойдут и внедорожники.",
            "ВАЗ-2101~Копейка~VAZ 2101~2101|ВАЗ-2106~Шестёрка~2106~VAZ 2106|ВАЗ-2121~Нива~Лада Нива~Lada Niva~2121",
            "ГАЗ-24~Волга 24~ГАЗ 24 Волга~GAZ 24|ВАЗ-2107~Семёрка~2107~VAZ 2107|Москвич-412~Москвич 412 ИЭ~412~Moskvich 412",
            "ГАЗ-М-20~Победа~ГАЗ Победа~ГАЗ М20 Победа~Pobeda|ГАЗ-21~Волга 21~GAZ 21|ЗАЗ-965~Горбатый~Запорожец 965~ZAZ 965",
            "ВАЗ-2108~Восьмёрка~2108~VAZ 2108|ВАЗ-2109~Девятка~2109~VAZ 2109|ГАЗ-13~Чайка 13~ГАЗ 13 Чайка~GAZ 13",
            "ЗАЗ-968~Запорожец 968~ZAZ 968|Москвич-400~Moskvich 400~Москвич 400 420|ГАЗ-М-1~Эмка~GAZ M1",
        ),
    ],
    "sport": [
        (
            "sport_cup",
            "Какая сборная входила в четвёрку лучших на мужском ЧМ по футболу до 2023 года?",
            "Подойдут и команды стран, которых уже нет на карте.",
            "Бразилия~Brazil|Германия~ФРГ~Germany~West Germany|Аргентина~Argentina|Франция~France|Италия~Italy",
            "Англия~England|Испания~Spain|Нидерланды~Голландия~Netherlands~Holland|Португалия~Portugal|Хорватия~Croatia",
            "Уругвай~Uruguay|СССР~Советский Союз~USSR~Soviet Union|Бельгия~Belgium|Марокко~Morocco|Турция~Turkey~Türkiye",
            "Швеция~Sweden|Венгрия~Hungary|Польша~Poland|Южная Корея~Республика Корея~South Korea~Korea Republic|США~Соединённые Штаты~USA~United States",
            "Австрия~Austria|Болгария~Bulgaria|Чехословакия~Czechoslovakia|Югославия~Yugoslavia|Чили~Chile",
        ),
        (
            "sport_euro",
            "Какая сборная играла в полуфинале мужского Евро по футболу в 1992–2024 годах?",
            "Назови сборную. Вспомни неожиданные прорывы и драматичные серии пенальти.",
            "Испания~Spain|Франция~France|Германия~Germany|Англия~England",
            "Италия~Italy|Португалия~Portugal|Нидерланды~Голландия~Netherlands~Holland",
            "Россия~Russia|Дания~Denmark|Греция~Greece",
            "Чехия~Czechia~Czech Republic|Турция~Turkey~Türkiye",
            "Швеция~Sweden|Уэльс~Wales",
        ),
        (
            "sport_champions",
            "Какой клуб выигрывал Кубок европейских чемпионов или Лигу чемпионов УЕФА?",
            "Кубок европейских чемпионов и Лига чемпионов до финала 2024 года включительно.",
            "Реал Мадрид~Реал~Real Madrid|Барселона~Барса~Barcelona~FC Barcelona|Бавария~Бавария Мюнхен~Bayern~Bayern Munich|Ливерпуль~Liverpool",
            "Милан~AC Milan~Milan|Манчестер Юнайтед~МЮ~Manchester United~Man United|Манчестер Сити~Ман Сити~Manchester City~Man City|Челси~Chelsea",
            "Ювентус~Юве~Juventus|Интер~Интер Милан~Inter~Inter Milan~Internazionale|Аякс~Ajax|Боруссия Дортмунд~Боруссия~Дортмунд~Borussia Dortmund~BVB",
            "Порту~Porto~FC Porto|Бенфика~Benfica|Марсель~Олимпик Марсель~Marseille|Селтик~Celtic|Астон Вилла~Aston Villa",
            "Ноттингем Форест~Ноттингем~Nottingham Forest|Фейеноорд~Feyenoord|ПСВ~ПСВ Эйндховен~PSV|Стяуа~Стяуа Бухарест~Steaua|Црвена Звезда~Red Star Belgrade~Crvena Zvezda|Гамбург~Hamburg~Hamburger SV",
        ),
        (
            "sport_hosts",
            "Какая страна принимала мужской чемпионат мира по футболу в 1930–2022 годах?",
            "Речь о футболе. У одного турнира было сразу два хозяина.",
            "Россия~Russia|Катар~Qatar|Бразилия~Brazil|Германия~ФРГ~Germany~West Germany",
            "Франция~France|Италия~Italy|Англия~England|США~USA~United States",
            "Япония~Japan|Южная Корея~Республика Корея~South Korea|ЮАР~Южная Африка~South Africa",
            "Мексика~Mexico|Испания~Spain|Аргентина~Argentina|Уругвай~Uruguay",
            "Швеция~Sweden|Швейцария~Switzerland|Чили~Chile",
        ),
        (
            "sport_ball",
            "Какой футболист получал мужской «Золотой мяч» с 1990 по 2024 год?",
            "Вспомни ежегодную награду France Football. У двух Роналду разные страны.",
            "Лионель Месси~Месси~Messi~Lionel Messi|Криштиану Роналду~Роналду~Cristiano Ronaldo~CR7|Зинедин Зидан~Зидан~Zidane~Zinedine Zidane",
            "Роналдо~Роналдо Назарио~Роналдо Луис Назарио де Лима~Зубастик~Ronaldo Nazario|Роналдиньо~Ronaldinho|Лука Модрич~Модрич~Modric~Luka Modric|Карим Бензема~Бензема~Benzema~Karim Benzema",
            "Кака~Kaka~Kaká|Андрей Шевченко~Шевченко~Shevchenko~Andriy Shevchenko|Родри~Родриго Эрнандес~Rodri|Луиш Фигу~Фигу~Фиго~Figo~Luis Figo|Ривалдо~Rivaldo",
            "Фабио Каннаваро~Каннаваро~Cannavaro|Майкл Оуэн~Оуэн~Owen|Павел Недвед~Недвед~Nedved|Роберто Баджо~Баджо~Baggio|Марко ван Бастен~Ван Бастен~Van Basten",
            "Лотар Маттеус~Маттеус~Маттеус Лотар~Matthaus~Matthäus|Жан-Пьер Папен~Папен~Papin|Христо Стоичков~Стоичков~Stoichkov|Джордж Веа~Веа~Weah|Маттиас Заммер~Заммер~Sammer",
        ),
        (
            "sport_nba",
            "Какой клуб НБА выигрывал финальную серию с 1980 по 2024 год?",
            "Ориентируйся на год решающего матча. Подойдёт и прозвище команды.",
            "Лос-Анджелес Лейкерс~Лейкерс~Lakers~Los Angeles Lakers|Чикаго Буллз~Буллз~Чикаго Буллс~Bulls~Chicago Bulls|Бостон Селтикс~Селтикс~Boston Celtics~Celtics",
            "Голден Стэйт Уорриорз~Голден Стейт~Уорриорз~Golden State Warriors~Warriors|Майами Хит~Майами~Miami Heat~Heat|Сан-Антонио Спёрс~Спёрс~Сан Антонио~Spurs~San Antonio Spurs",
            "Даллас Маверикс~Даллас~Маверикс~Mavericks~Dallas Mavericks|Кливленд Кавальерс~Кливленд~Кавальерс~Cavaliers~Cleveland Cavaliers|Денвер Наггетс~Денвер~Наггетс~Nuggets~Denver Nuggets",
            "Торонто Рэпторс~Торонто~Рэпторс~Рапторс~Raptors~Toronto Raptors|Милуоки Бакс~Милуоки~Бакс~Bucks~Milwaukee Bucks|Хьюстон Рокетс~Хьюстон~Рокетс~Rockets~Houston Rockets",
            "Детройт Пистонс~Детройт~Пистонс~Pistons~Detroit Pistons|Филадельфия Севенти Сиксерс~Филадельфия~Сиксерс~Philadelphia 76ers~76ers~Sixers",
        ),
        (
            "sport_stanley",
            "В каком клубе НХЛ поднимали Кубок Стэнли с 1990 по 2024 год?",
            "Укажи название команды или город, если он однозначно её определяет.",
            "Вашингтон Кэпиталз~Вашингтон~Кэпиталз~Washington Capitals~Capitals|Питтсбург Пингвинз~Питтсбург~Пингвины~Penguins~Pittsburgh Penguins|Тампа-Бэй Лайтнинг~Тампа~Тампа Бэй~Lightning~Tampa Bay Lightning",
            "Детройт Ред Уингз~Детройт~Ред Уингз~Detroit Red Wings~Red Wings|Чикаго Блэкхокс~Чикаго~Блэкхокс~Blackhawks~Chicago Blackhawks|Колорадо Эвеланш~Колорадо~Эвеланш~Colorado Avalanche~Avalanche|Бостон Брюинз~Бостон~Брюинз~Boston Bruins~Bruins",
            "Флорида Пантерз~Флорида~Пантеры~Florida Panthers~Panthers|Вегас Голден Найтс~Вегас~Лас Вегас~Vegas Golden Knights~Golden Knights|Лос-Анджелес Кингз~Кингз~Los Angeles Kings~Kings|Сент-Луис Блюз~Сент Луис~Блюз~St Louis Blues~Blues",
            "Нью-Йорк Рейнджерс~Рейнджерс~New York Rangers~Rangers|Эдмонтон Ойлерз~Эдмонтон~Ойлерз~Oilers~Edmonton Oilers|Монреаль Канадиенс~Монреаль~Канадиенс~Montreal Canadiens~Canadiens|Даллас Старз~Даллас~Старз~Stars~Dallas Stars",
            "Каролина Харрикейнз~Каролина~Харрикейнз~Carolina Hurricanes~Hurricanes|Анахайм Дакс~Анахайм~Ducks~Anaheim Ducks|Нью-Джерси Девилз~Нью Джерси~Девилз~New Jersey Devils~Devils",
        ),
        (
            "sport_driver",
            "Кто становился чемпионом мира Формулы-1 с 1980 по 2024 год?",
            "Ищем пилота. У чемпионов с одинаковыми фамилиями добавь имя.",
            "Михаэль Шумахер~Шумахер~Шуми~Schumacher~Michael Schumacher|Льюис Хэмилтон~Хэмилтон~Хамильтон~Hamilton~Lewis Hamilton|Макс Ферстаппен~Ферстаппен~Верстаппен~Verstappen~Max Verstappen",
            "Айртон Сенна~Сенна~Аиртон Сенна~Senna~Ayrton Senna|Себастьян Феттель~Феттель~Vettel~Sebastian Vettel|Фернандо Алонсо~Алонсо~Alonso~Fernando Alonso|Кими Райкконен~Райкконен~Райкконен Кими~Raikkonen~Kimi Raikkonen",
            "Ален Прост~Прост~Prost~Alain Prost|Ники Лауда~Лауда~Lauda~Niki Lauda|Мика Хаккинен~Хаккинен~Хяккинен~Hakkinen~Mika Hakkinen|Нико Росберг~Nico Rosberg",
            "Дженсон Баттон~Баттон~Button~Jenson Button|Найджел Мэнселл~Мэнселл~Манселл~Mansell|Деймон Хилл~Хилл~Hill~Damon Hill|Жак Вильнёв~Вильнёв~Villeneuve",
            "Кеке Росберг~Keke Rosberg|Нельсон Пике~Пике~Piquet~Nelson Piquet|Алан Джонс~Джонс~Jones~Alan Jones",
        ),
        (
            "sport_singles",
            "Кто выигрывал мужской турнир Большого шлема в одиночке в 2000–2024 годах?",
            "Большой теннис. Достаточно победы на одном из четырёх турниров.",
            "Роджер Федерер~Федерер~Federer~Roger Federer|Рафаэль Надаль~Надаль~Nadal~Rafael Nadal|Новак Джокович~Джокович~Djokovic~Novak Djokovic",
            "Даниил Медведев~Медведев~Medvedev~Daniil Medvedev|Марат Сафин~Сафин~Safin~Marat Safin|Карлос Алькарас~Алькарас~Алькараз~Alcaraz|Янник Синнер~Синнер~Sinner",
            "Энди Маррей~Маррей~Мюррей~Murray|Пит Сампрас~Сампрас~Sampras|Андре Агасси~Агасси~Agassi|Стан Вавринка~Вавринка~Wawrinka",
            "Ллейтон Хьюитт~Хьюитт~Hewitt|Энди Роддик~Роддик~Roddick|Доминик Тим~Тим~Thiem|Хуан Мартин дель Потро~Дель Потро~Del Potro|Марин Чилич~Чилич~Cilic",
            "Томас Юханссон~Юханссон~Йоханссон~Johansson|Густаво Куэртен~Куэртен~Kuerten|Горан Иванишевич~Иванишевич~Ivanisevic|Альберт Коста~Коста~Costa|Хуан Карлос Ферреро~Ферреро~Ferrero|Гастон Гаудио~Гаудио~Gaudio",
        ),
        (
            "sport_women",
            "Какая теннисистка брала одиночный титул Большого шлема в 2010–2024 годах?",
            "Подойдут Мельбурн, Париж, Уимблдон и Нью-Йорк.",
            "Серена Уильямс~Серена~Serena Williams~Serena|Мария Шарапова~Шарапова~Sharapova~Maria Sharapova|Арина Соболенко~Соболенко~Sabalenka~Aryna Sabalenka",
            "Ига Свёнтек~Свёнтек~Швёнтек~Swiatek~Iga Swiatek|Наоми Осака~Осака~Osaka~Naomi Osaka|Елена Рыбакина~Рыбакина~Rybakina~Elena Rybakina|Виктория Азаренко~Азаренко~Azarenka",
            "Эшли Барти~Барти~Barty|Симона Халеп~Халеп~Halep|Коко Гауфф~Гауфф~Gauff|Эмма Радукану~Радукану~Raducanu|Петра Квитова~Квитова~Kvitova",
            "Анжелика Кербер~Кербер~Kerber|Гарбинье Мугуруса~Мугуруса~Muguruza|Ким Клейстерс~Клейстерс~Clijsters|Ли На~Li Na~Na Li|Каролина Возняцки~Возняцки~Wozniacki|Барбора Крейчикова~Крейчикова~Krejcikova",
            "Франческа Скьявоне~Скьявоне~Schiavone|Саманта Стосур~Стосур~Stosur|Марион Бартоли~Бартоли~Bartoli|Флавия Пеннетта~Пеннетта~Pennetta|Елена Остапенко~Остапенко~Ostapenko|Слоан Стивенс~Стивенс~Stephens|Бьянка Андрееску~Андрееску~Andreescu|София Кенин~Кенин~Kenin",
        ),
        (
            "sport_summer",
            "Какой город принимал летние Олимпийские игры?",
            "Назови официальную столицу летней Олимпиады с 1896 по 2024 год.",
            "Москва~Moscow|Париж~Paris|Лондон~London|Афины~Athens|Токио~Tokyo",
            "Пекин~Beijing~Peking|Лос-Анджелес~Los Angeles~LA|Рио-де-Жанейро~Рио~Rio~Rio de Janeiro|Сидней~Sydney|Барселона~Barcelona",
            "Берлин~Berlin|Рим~Rome~Roma|Сеул~Seoul|Атланта~Atlanta|Мюнхен~Munich",
            "Монреаль~Montreal|Хельсинки~Helsinki|Мельбурн~Melbourne|Мехико~Mexico City",
            "Антверпен~Antwerp|Сент-Луис~St Louis~Saint Louis|Стокгольм~Stockholm|Амстердам~Amsterdam",
        ),
        (
            "sport_winter",
            "Где проходили зимние Олимпийские игры с 1924 по 2022 год?",
            "Нужен официальный город-хозяин, даже если трассы были в горах за городом.",
            "Сочи~Sochi|Пекин~Beijing|Ванкувер~Vancouver|Турин~Turin~Torino",
            "Солт-Лейк-Сити~Salt Lake City|Пхёнчхан~Pyeongchang|Нагано~Nagano|Лиллехаммер~Lillehammer",
            "Саппоро~Sapporo|Калгари~Calgary|Сараево~Sarajevo|Осло~Oslo",
            "Шамони~Шамони Монблан~Chamonix|Инсбрук~Innsbruck|Лейк-Плэсид~Лейк Плесид~Lake Placid|Гренобль~Grenoble",
            "Альбервиль~Albertville|Санкт-Мориц~St Moritz|Кортина-д’Ампеццо~Кортина~Cortina d'Ampezzo|Скво-Вэлли~Скво Велли~Squaw Valley|Гармиш-Партенкирхен~Гармиш~Garmisch Partenkirchen",
        ),
        (
            "sport_paris",
            "По какому виду спорта разыгрывали олимпийские медали в Париже в 2024 году?",
            "Вспомни и стадионы, и залы, и соревнования под открытым небом.",
            "Футбол~football~soccer|Баскетбол~basketball|Волейбол~volleyball|Плавание~swimming|Лёгкая атлетика~athletics~бег",
            "Теннис~большой теннис~tennis|Бокс~boxing|Дзюдо~judo|Спортивная гимнастика~artistic gymnastics|Велоспорт~велосипедный спорт~cycling",
            "Художественная гимнастика~rhythmic gymnastics|Пляжный волейбол~beach volleyball|Водное поло~water polo|Гандбол~handball|Настольный теннис~пинг понг~table tennis|Прыжки в воду~diving",
            "Триатлон~triathlon|Скейтбординг~скейтборд~skateboarding|Сёрфинг~surfing|Скалолазание~спортивное скалолазание~climbing~sport climbing|Брейкинг~брейк данс~breaking|Бадминтон~badminton",
            "Гольф~golf|Регби-7~регби~rugby sevens~rugby 7|Хоккей на траве~field hockey|Прыжки на батуте~батут~trampoline|Конный спорт~equestrian|Парусный спорт~парус~sailing|Академическая гребля~rowing|Тхэквондо~тэквондо~taekwondo",
        ),
        (
            "sport_beijing",
            "Назови одну из 15 дисциплин зимних Олимпийских игр 2022 года в Пекине.",
            "Ищем целую дисциплину. Например, у лыжного спорта их сразу несколько.",
            "Хоккей с шайбой~хоккей~ice hockey~hockey|Фигурное катание~фигурка~figure skating|Биатлон~biathlon",
            "Лыжные гонки~беговые лыжи~cross country skiing|Сноуборд~сноубординг~snowboard~snowboarding|Горнолыжный спорт~горные лыжи~alpine skiing",
            "Кёрлинг~curling|Бобслей~bobsleigh~bobsled|Конькобежный спорт~скоростной бег на коньках~speed skating",
            "Фристайл~лыжный фристайл~freestyle skiing|Шорт-трек~short track~short track speed skating|Прыжки на лыжах с трамплина~прыжки с трамплина~ski jumping",
            "Скелетон~skeleton|Санный спорт~сани~luge|Лыжное двоеборье~северное двоеборье~nordic combined",
        ),
        (
            "sport_chess",
            "Кто из шахматистов носил мировую корону в классической линии чемпионов?",
            "Вспомни 18 чемпионов открытого зачёта с 1886 по 2024 год.",
            "Магнус Карлсен~Карлсен~Карлсон~Magnus Carlsen~Carlsen|Гарри Каспаров~Каспаров~Garry Kasparov~Kasparov|Анатолий Карпов~Карпов~Anatoly Karpov~Karpov",
            "Бобби Фишер~Фишер~Роберт Фишер~Bobby Fischer~Fischer|Михаил Таль~Таль~Tal~Mikhail Tal|Владимир Крамник~Крамник~Kramnik|Михаил Ботвинник~Ботвинник~Botvinnik",
            "Александр Алехин~Алехин~Alekhine|Хосе Рауль Капабланка~Капабланка~Capablanca|Вишванатан Ананд~Ананд~Виши Ананд~Anand|Борис Спасский~Спасский~Spassky",
            "Вильгельм Стейниц~Стейниц~Штейниц~Steinitz|Эмануил Ласкер~Ласкер~Эмануэль Ласкер~Lasker|Тигран Петросян~Петросян~Petrosian|Василий Смыслов~Смыслов~Smyslov",
            "Макс Эйве~Эйве~Эуве~Euwe|Дин Лижэнь~Дин~Дин Лижен~Ding Liren|Гукеш Доммараджу~Гукеш~Доммараджу~Gukesh~Gukesh Dommaraju",
        ),
    ],
}

# Факты и границы выборок сверялись по следующим справочным материалам.
# cars_lights  https://en.wikipedia.org/wiki/List_of_vehicles_with_hidden_headlamps
# cars_rear  https://en.wikipedia.org/wiki/Rear-engine_design
# cars_mans  https://www.lemans.racing/en/museum/winners-by-manufacturer
# cars_titles  https://en.wikipedia.org/wiki/List_of_Formula_One_World_Constructors%27_Champions
# cars_animals  https://www.aacamuseum.org/wp-content/uploads/2019/12/Cars-with-Animal-Names.pdf#page=1
# cars_places  https://en.wikipedia.org/wiki/List_of_SEAT_vehicles
# cars_doors  https://en.wikipedia.org/wiki/List_of_cars_with_non-standard_door_designs
# cars_electric  https://en.wikipedia.org/wiki/List_of_production_battery_electric_vehicles
# cars_twelve  https://en.wikipedia.org/wiki/V12_engine
# cars_suv  https://1cars.org/cars/japanese-suv/
# cars_hatch  https://www.topgear.com/car-news/hot-hatch/these-are-12-best-hot-hatches-all-time?mibextid=Zxz2cZ
# cars_roadster  https://www.convertiblecarmagazine.com/buyers_guide/car_type/roadsters/
# cars_british  https://en.wikipedia.org/wiki/List_of_car_manufacturers_of_the_United_Kingdom
# cars_italian  https://motomarks.io/logos/countries/italy
# cars_soviet  https://www.autoussr.ru/en/catalog
# sport_cup  https://soccer.realgm.com/wiretap/12599/World-Cup-Semifinalists-Since-1990-In-One-Chart
# sport_euro  https://en.wikipedia.org/wiki/UEFA_European_Championship_records_and_statistics
# sport_champions  https://www.uefa.com/news/0275-1541637ad1db-88aeeefefefd-1000--all-time-honours-board/
# sport_hosts  https://en.wikipedia.org/wiki/List_of_FIFA_World_Cup_hosts
# sport_ball  https://www.uefa.com/ballondor/news/0287-195e642735da-0594342b9554-1000%E2%80%93history-of-the-ballon-d-or-all-the-winners/
# sport_nba  https://www.nba.com/news/history-nba-champions
# sport_stanley  https://www.nhl.com/news/topic/nhl-awards/nhl-stanley-cup-champions-winners-complete-list-287705398
# sport_driver  https://en.wikipedia.org/wiki/List_of_Formula_One_World_Drivers%27_Champions
# sport_singles  https://en.wikipedia.org/wiki/List_of_Grand_Slam_men%27s_singles_champions
# sport_women  https://en.wikipedia.org/wiki/List_of_Grand_Slam_women%27s_singles_champions
# sport_summer  https://en.wikipedia.org/wiki/List_of_Olympic_Games_host_cities
# sport_winter  https://en.wikipedia.org/wiki/List_of_Olympic_Games_host_cities
# sport_paris  https://en.wikipedia.org/wiki/2024_Summer_Olympics
# sport_beijing  https://stillmed.olympic.org/media/Document%20Library/OlympicOrg/Games/Winter-Games/Games-Beijing-2022-Winter-Olympic-Games/Sports-programme/Programme-Beijing2022-EN-DEF.pdf#page=3
# sport_chess  https://museum.fide.com/champions
# cars_mans  https://en.wikipedia.org/wiki/List_of_24_Hours_of_Le_Mans_winners
# cars_hatch  https://en.wikipedia.org/wiki/Hot_hatch
# cars_soviet  https://en.wikipedia.org/wiki/Automotive_industry_in_the_Soviet_Union
# cars_roadster  https://en.wikipedia.org/wiki/Roadster_(car)
# sport_cup  https://en.wikipedia.org/wiki/FIFA_World_Cup_records_and_statistics
# sport_chess  https://en.wikipedia.org/wiki/World_Chess_Championship
