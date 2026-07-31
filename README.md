# Rust: русское издание

Полный русский черновик книги
[The Rust Programming Language](https://doc.rust-lang.org/book/) с поиском,
локальным прогрессом чтения и прозрачными статусами редакторской проверки.

Опубликованы все 111 страниц. Титульная страница, введение и главы 1–17 сверены с
актуальным оригиналом; остальные разделы явно отмечены как черновые.

## Разработка

```bash
npm install
npm run dev
```

Локальная сборка:

```bash
npm run validate
npm run preview
```

Проверка изменений официального оригинала:

```bash
npm run sync:check
```

Связь переводов с исходными файлами хранится в
[`translation-manifest.json`](./translation-manifest.json). Проверка только
сообщает об изменениях и никогда не перезаписывает перевод.

## Структура

- `src/content/docs/book/` — переведённые главы;
- `src/components/` — локальный прогресс чтения;
- `src/styles/` — визуальная тема;
- `scripts/check-upstream.mjs` — проверка актуальности;
- `scripts/import-full-book.py` — воспроизводимый импорт книги и листингов;
- `scripts/check-built-site.mjs` — проверка маршрутов, якорей и ресурсов;
- `.github/workflows/deploy.yml` — публикация на GitHub Pages.

## Источники и лицензия

Текст основан на книге Стива Клабника, Кэрол Николс и Криса Крайчо с вкладом
сообщества Rust. Черновики глав 18–21 адаптированы из открытого
[перевода rust-lang-ru](https://github.com/rust-lang-ru/book).

Как и оригинал, материалы перевода доступны на выбор по лицензии
[MIT](./legal/LICENSE-MIT) или [Apache 2.0](./legal/LICENSE-APACHE).
