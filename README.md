# Rust: русское издание

Русское издание книги
[The Rust Programming Language](https://doc.rust-lang.org/book/) с поиском,
локальным прогрессом чтения и прозрачными статусами редакторской проверки.

В [манифесте](translation-manifest.json) 111 страниц, включая предисловие, введение, 21 главу и приложения. В основе издания — работа [русскоязычного сообщества Rust](https://github.com/rust-lang-ru/book).

**[Читать онлайн](https://artyx71.github.io/RustTranslate/)** · [Начать с введения](https://artyx71.github.io/RustTranslate/book/introduction/) · [Читать главы на GitHub](src/content/docs/book/) · [Как отслеживается оригинал](scripts/check-upstream.mjs) · [Проверка сайта](scripts/check-built-site.mjs)

## Как проверить перевод после обновления книги

`npm run sync:check` фиксирует текущую ревизию оригинала для всего прохода и сравнивает SHA-256 исходных страниц с манифестом. Если изменился один файл, в отчёте будут его путь и соответствующая страница перевода. Это очередь для редактора. Команда сохраняет текст перевода без изменений.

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
сообщества Rust. Перевод опирается в том числе на открытый
[перевод rust-lang-ru](https://github.com/rust-lang-ru/book).

Как и оригинал, материалы перевода доступны на выбор по лицензии
[MIT](./legal/LICENSE-MIT) или [Apache 2.0](./legal/LICENSE-APACHE).
