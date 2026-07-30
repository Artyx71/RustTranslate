# Rust: русское издание

Актуальный перевод книги [The Rust Programming Language](https://doc.rust-lang.org/book/)
с отдельными дополнительными пояснениями.

## Разработка

```bash
npm install
npm run dev
```

Локальная сборка:

```bash
npm run build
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
- `.github/workflows/deploy.yml` — публикация на GitHub Pages.

## Источники и лицензия

Текст основан на книге Стива Клабника, Кэрол Николс и Криса Крайчо с
вкладом сообщества Rust. В качестве терминологической основы также использован
[перевод rust-lang-ru](https://github.com/rust-lang-ru/book).

Как и оригинал, материалы перевода доступны на выбор по лицензии
[MIT](./legal/LICENSE-MIT) или [Apache 2.0](./legal/LICENSE-APACHE).
