---
title: "Комментарии"
description: "Проверенный русский перевод раздела «Комментарии» официальной книги по Rust."
sourceFile: ch03-04-comments.md
sourceCommit: 917544888a55e4da7109bdba8c88c893c0da70f4
reviewStatus: reviewed
lastUpdated: 2026-07-31
sidebar:
  badge:
    text: сверено
    variant: success
---

<div class="translation-meta">
  <span>Оригинал: <code>9175448</code></span>
  <span>Статус: сверено с актуальным оригиналом</span>
</div>

<a id="comments" class="source-anchor"></a>

Все программисты стремятся писать понятный код, но иногда без дополнительного объяснения не обойтись. В таких случаях в исходном коде оставляют *комментарии*: компилятор их игнорирует, а читателю они могут помочь.

Пример простого комментария:

```rust
// Hello, world.
```

Обычный комментарий в Rust начинается с двух косых черт `//` и продолжается до конца строки. В многострочном комментарии `//` ставят в начале каждой строки:

```rust
// So we're doing something complicated here, long enough that we need
// multiple lines of comments to do it! Whew! Hopefully, this comment will
// explain what's going on.
```

Комментарии также можно размещать в конце строк, содержащих код:

<span class="filename">Имя файла: src/main.rs</span>

```rust
fn main() {
    let lucky_number = 7; // I'm feeling lucky today
}
```

Но чаще всего они используются в таком формате: комментарий располагается на отдельной строке над кодом, который он аннотирует:

<span class="filename">Имя файла: src/main.rs</span>

```rust
fn main() {
    // I'm feeling lucky today
    let lucky_number = 7;
}
```

В Rust есть ещё один вид — документационные комментарии. Они рассматриваются в разделе [«Публикация крейта на Crates.io»] главы 14.


[«Публикация крейта на Crates.io»]: /RustTranslate/book/14-publishing-to-crates-io/
