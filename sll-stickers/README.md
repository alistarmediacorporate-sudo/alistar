# SLL Cargo — анимированные стикеры Telegram (узбекский язык)

Набор из 25 видео‑стикеров с фирменным персонажем‑пингвином SLL (синяя куртка с логотипом),
в фирменных цветах SLL (синий `#1666F3 → #0C3BE6`, белый, акцент — оранжевый цвет клюва `#FFA826`).

## Формат (требования Telegram к видео‑стикерам)

| Параметр | Значение в наборе | Лимит Telegram |
|---|---|---|
| Контейнер / кодек | WEBM, VP9, прозрачный фон (yuva420p, alpha_mode=1) | WEBM VP9 |
| Размер кадра | 512×512 | одна сторона ровно 512 px |
| Длительность | 2,9 с, бесшовный цикл | ≤ 3 с |
| Частота кадров | 30 fps | ≤ 30 fps |
| Вес файла | 211–235 КБ (иконка пака — 25 КБ) | ≤ 256 КБ (иконка ≤ 32 КБ) |
| Звук | нет | без аудио |

Готовые файлы — папка `stickers/`. Первые кадры для просмотра — `preview/*.png`,
общее превью всего пака — `preview/pack_preview.mp4` и `preview/pack_preview.png`.

## Список стикеров

| № | Файл | Текст (uz) | Эмодзи для бота | Персонаж |
|---|---|---|---|---|
| 01 | `01_assalomu_alaykum.webm` | Assalomu alaykum! | 👋 | машет (кадры из видео) |
| 02 | `02_va_alaykum_assalom.webm` | Va alaykum assalom! | 🤝 | рука к сердцу (видео) |
| 03 | `03_rahmat.webm` | Rahmat! | ❤️ | раскрытые руки + сердечки (видео) |
| 04 | `04_zor.webm` | Zoʻr! | 🔥 | смеётся, вспышка звёзд (видео) |
| 05 | `05_xush_kelibsiz.webm` | Xush kelibsiz! | 🤗 | шаг вперёд, конфетти (видео) |
| 06 | `06_omin.webm` | Omin | 🤲 | дуа, лучи света |
| 07 | `07_alhamdulillah.webm` | Alhamdulillah | 😌 | руки на груди |
| 08 | `08_insha_alloh.webm` | Insha Alloh | ☝️ | смотрит вверх |
| 09 | `09_masha_alloh.webm` | Masha Alloh! | 😍 | восхищение, искры |
| 10 | `10_barakalloh.webm` | Barakalloh | 🙇 | вежливый поклон |
| 11 | `11_albatta.webm` | Albatta! | 👍 | лайк + подмигивает, прыжки |
| 12 | `12_xop_boladi.webm` | Xoʻp boʻladi! | 🫡 | отдаёт честь |
| 13 | `13_yukingiz_yolda.webm` | Yukingiz yoʻlda! | 📦 | бежит с посылкой SLL |
| 14 | `14_yetkazildi.webm` | Yetkazildi! | ✅ | вручает посылку, галочка |
| 15 | `15_buyurtma_qabul.webm` | Buyurtma qabul qilindi! | 📝 | планшет, отметки |
| 16 | `16_kutib_turing.webm` | Kutib turing... | ⏳ | смотрит на часы, тикающий циферблат |
| 17 | `17_juma_muborak.webm` | Juma muborak! | 🌷 | тюльпаны, полумесяц |
| 18 | `18_bayramingiz_muborak.webm` | Bayramingiz muborak! | 🎁 | подарок, конфетти |
| 19 | `19_ishlaringizga_omad.webm` | Ishlaringizga omad! | 💪 | радуется, прыжки |
| 20 | `20_uzr.webm` | Uzr... | 😅 | смущается, капелька |
| 21 | `21_xayrli_tong.webm` | Xayrli tong! | ☕ | чай в пиале, солнце |
| 22 | `22_xayrli_tun.webm` | Xayrli tun! | 😴 | колпак, луна, Zzz |
| 23 | `23_tez_va_xavfsiz.webm` | Tez va xavfsiz! | ✈️ | «летит» как самолёт, облака |
| 24 | `24_maqul.webm` | Maʼqul! | 👌 | довольный кивок, галочка |
| 25 | `25_alloh_rozi_bolsin.webm` | Alloh rozi boʻlsin | 🙏 | рука к сердцу (видео) |

Орфография — официальная узбекская латиница: `oʻ`, `gʻ` (U+02BB) и тутуқ белгиси `ʼ` (U+02BC).

## Как загрузить пак в Telegram

1. Откройте бота **@Stickers** → команда `/newvideo`.
2. Отправьте название пака, например `SLL Cargo`.
3. По очереди отправляйте файлы из `stickers/` **как файл** (скрепка → «Файл», не как видео),
   после каждого — эмодзи из таблицы выше.
4. Когда все 25 загружены — `/publish`.
5. Иконка пака: можно отправить `stickers/_pack_icon.webm` (100×100) или `/skip`.
6. Придумайте короткое имя для ссылки, например `sll_cargo` → ссылка `t.me/addstickers/sll_cargo`.

## Как пересобрать (для дизайнера)

```bash
cd sll-stickers/tools
pip install pillow numpy opencv-python-headless
python make_stickers.py            # все стикеры
python make_stickers.py 13 14      # только выбранные
python preview.py sheet            # контрольный лист: 4 кадра каждого стикера на тёмном и светлом фоне
python preview.py grid             # общее превью pack_preview.mp4
```

- `tools/stk.py` — движок: фирменная типографика (Nunito Black, белая заливка, синяя обводка‑градиент,
  тёмно‑синяя «экструзия»), деформации персонажа (squash & stretch, покачивание, прыжки), эффекты, кодирование WEBM.
- `tools/make_stickers.py` — сцены всех 25 стикеров: текст, анимация, эффекты.
- `assets/poses/` — 18 новых поз персонажа (сгенерированы в ElevenLabs по референсу из видео, фон вырезан BiRefNet).
- `assets/video_cut/` — кадры исходного видео с вырезанным фоном (используются для стикеров 01–05 и 25).
- `source/penguin_reference.png` — референс персонажа.
- Шрифт Nunito — лицензия SIL OFL (`assets/fonts/OFL-Nunito.txt`), можно использовать коммерчески.
