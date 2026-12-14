# TourCraft

TourCraft — многостраничный сайт для подбора туристических направлений. Цель проекта — помочь пользователю выбрать место для путешествия с учётом интересов, бюджета и времени года.

В каталоге представлены 40 направлений из 31 страны и территории. Сайт разработан в рамках курсовой работы по дисциплине «WEB-дизайн». Бронирование демонстрационное: реальные заявки и платежи не принимаются.

## Ссылки

- [Сайт TourCraft](https://stas1234455.github.io/TourCraft/)
- [Репозиторий GitHub](https://github.com/Stas1234455/TourCraft)
- [Подготовка данных в Google Colab](https://colab.research.google.com/drive/1faR-oLstExyNUj7RcoHCv0O3Dxs2P-t4?usp=sharing)
- [Исходный набор данных Kaggle](https://www.kaggle.com/datasets/furkanima/worldwide-travel-cities-ratings-and-climate)

## Возможности сайта

- Каталог с поиском, фильтрацией, сортировкой и пагинацией.
- Подбор направлений по предпочтениям пользователя.
- Карточки городов с оценками и графиками температуры.
- Интерактивная карта направлений.
- Избранное и сравнение городов.
- Калькулятор стоимости поездки и демонстрационная форма заявки.
- Адаптивная вёрстка для компьютеров, планшетов и смартфонов.

## Технологии

HTML5, CSS3 (Flexbox, Grid, CSS-переменные, Nested БЭМ), JavaScript, JSON, Chart.js 4.4.9, Leaflet 1.9.4, OpenStreetMap. Для подготовки данных используется Python, для контроля версий — Git. Сайт размещён на GitHub Pages и не требует серверной части.

## Локальный запуск

Необходим установленный Node.js. В терминале:

```bash
git clone https://github.com/Stas1234455/TourCraft.git
cd TourCraft
npm start
```

Открыть http://localhost:8080. Устанавливать npm-зависимости не нужно. Подключение к интернету требуется для онлайн-карты и библиотек CDN; предусмотрены резервные представления.

## Структура проекта

```text
TourCraft/
├── blocks/       # CSS-блоки, элементы и модификаторы
├── data/         # JSON и отчёт импорта
├── images/       # Фотографии и иллюстрации WebP
├── scripts/      # JavaScript, обработка данных и тесты
├── source/       # Выборка исходных полей CSV
├── docs/         # Документация и результаты проверок
├── pages/        # Переходы со старых адресов
├── index.html    # Главная страница
├── tours.html    # Каталог
├── tour.html     # Карточка направления
├── match.html    # Подбор путешествия
├── map.html      # Карта
├── booking.html  # Демо-заявка
├── favorites.html
├── about.html
├── faq.html
├── style.css
└── README.md
```

## Подготовка данных

Используется набор Worldwide Travel Cities (Ratings and Climate), автор furkanima. [Публичная копия CSV](https://github.com/HomlesRichard/travel-bigdata-screen/blob/main/data/Worldwide%20Travel%20Cities%20Dataset%20%28Ratings%20and%20Climate%29.csv) содержит 560 записей. Для сайта отобраны 40 направлений из семи регионов.

Этапы обработки:

1. Выбор нужных столбцов и направлений.
2. Проверка координат, оценок и значений температуры.
3. Приведение данных к единому формату и добавление русских названий.
4. Формирование JSON с направлениями и сводными показателями по регионам.

Скрипт: `scripts/prepare_data.py`. Ноутбук: `scripts/prepare_data.ipynb`.

```bash
python scripts/prepare_data.py source/selected-fields.csv
```

Методика формирования исходных оценок, период климатических наблюдений и лицензия Kaggle не подтверждены. Подробнее — [происхождение данных](docs/DATA_PROVENANCE.md). Выборка не является репрезентативной для всего мира.

## Принцип подбора

Процент совпадения определяется по четырём характеристикам: пляжный отдых, культура, природа и кухня.

Совпадение (%) = (1 − сумма абсолютных разниц оценок / 20) × 100.

Бюджет и температура выбранного месяца используются как дополнительные фильтры. Стоимость рассчитывается по условным значениям перелёта, проживания, количества путешественников и расходов на активности. Это не реальные цены туров.

Избранное и неперсональные параметры расчёта сохраняются в localStorage. Имя и электронная почта не сохраняются и не отправляются.

## Тестирование

```bash
npm test
python scripts/test_import.py
```

Локальные проверки: 10 групп тестов логики, 239 проверок внутренних ссылок, 83 HTTP-ответа со статусом 200. В изолированном Chromium проверены девять основных страниц при ширине 320, 768 и 1280 px. Полные сетевые проверки в Chrome, Firefox и Safari не завершены; открытие опубликованного сайта подтверждено пользователем. Выполнение размещённого ноутбука Colab независимо не проверено.

Подробности: [отчёт о тестировании](docs/TESTS.md).

## Источники и лицензии

Девять фотографий получены из Wikimedia Commons; остальные изображения — условные иллюстрации. Источники и лицензии приведены ниже и в [PHOTO_CREDITS.md](docs/PHOTO_CREDITS.md). Chart.js распространяется по MIT, Leaflet — BSD-2-Clause. Картографические данные © OpenStreetMap contributors. Условия использования исходных данных необходимо подтвердить отдельно; см. [LICENSE](LICENSE).

<!-- PHOTO-IMPORT -->
## Фотографии Wikimedia Commons

Автоматически полученные сведения о лицензиях и авторах. Оригиналы не изменялись кроме изменения размера и конвертации; CSS может кадрировать изображение.

- [Гавань Антальи](https://commons.wikimedia.org/wiki/File:Kalei%C3%A7i_Liman%C4%B1.jpg) — Enessubasi33, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0).
- [Побережье Шарм-эль-Шейха](https://commons.wikimedia.org/wiki/File:Sharm_el-Sheikh_Banner.jpg) — Petar Milošević, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0).
- [Нафплион](https://commons.wikimedia.org/wiki/File:Panorama_of_Nafplio_and_periphery.jpg) — NikosLikomitros, [CC0](http://creativecommons.org/publicdomain/zero/1.0/deed.en).
- [Панорама Лиссабона](https://commons.wikimedia.org/wiki/File:Lisboa,_panor%C3%A1mica.jpg) — LBM1948, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0).
- [Воздушные шары в Каппадокии](https://commons.wikimedia.org/wiki/File:Kapadokya_balonlar.jpg) — Selcuktetik, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0).
- [Эйфелева башня, Париж](https://commons.wikimedia.org/wiki/File:Paris_Eiffel_Tower_from_Trocadero.jpg) — Caliste l, [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0).
- [Колизей в Риме](https://commons.wikimedia.org/wiki/File:Rome_colosseum.jpg) — Alexander Popkov (engineerontour.com), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0).
- [Панорама Дубая](https://commons.wikimedia.org/wiki/File:A_view_of_Dubai%27s_skyline.jpg) — Chatax902, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0).
- [Панорама Токио](https://commons.wikimedia.org/wiki/File:Tokyo-skyline.jpg) — Zara Seemann, [CC BY-SA 2.0 de](https://creativecommons.org/licenses/by-sa/2.0/de/deed.en).
<!-- /PHOTO-IMPORT -->
