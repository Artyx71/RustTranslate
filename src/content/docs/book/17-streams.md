---
title: "Потоки данных: последовательности фьючерсов"
description: "Проверенный перевод о потоках данных в асинхронном Rust и типажах Stream и StreamExt."
sourceFile: ch17-04-streams.md
sourceCommit: 917544888a55e4da7109bdba8c88c893c0da70f4
reviewStatus: reviewed
lastUpdated: 2026-07-31
sidebar:
  badge:
    text: проверено
    variant: success
---

<a id="composing-streams" class="compat-anchor"></a>

<div class="translation-meta">
  <span>Оригинал: <code>9175448</code></span>
  <span>Статус: сверено с оригиналом</span>
</div>

<a id="streams-futures-in-sequence" class="source-anchor"></a>
<a id="streams"></a>

В разделе [«Передача сообщений»][17-02-messages] мы использовали принимающую
сторону асинхронного канала. Асинхронный метод `recv` выдаёт
последовательность элементов с течением времени. Это частный случай более
общего шаблона — _потока данных_ (_stream_). Многие явления естественно
представляются потоками: элементы появляются в очереди; слишком большой для
памяти набор данных по частям читается из файловой системы; данные постепенно
приходят по сети. Потоки данных основаны на фьючерсах, поэтому их можно сочетать
с любыми другими фьючерсами. Например, группировать события, чтобы не выполнять
слишком много сетевых вызовов, задавать тайм-ауты для последовательности долгих
операций или ограничивать частоту событий интерфейса, избегая лишней работы.

В главе 13 мы уже встречали последовательности элементов, когда изучали типаж
`Iterator` в разделе [«Типаж Iterator и метод next»][iterator-trait]. У
итератора и приёмника асинхронного канала есть два различия. Первое — время:
итераторы синхронны, а приёмник канала асинхронен. Второе — API: у `Iterator`
мы вызываем синхронный метод `next`, а у потока `trpl::Receiver` вызывали
асинхронный `recv`. В остальном API очень похожи, и это не случайность. Поток
данных — асинхронный аналог итерации. Правда, `trpl::Receiver` специально ждёт
сообщения, а универсальный API потока шире: он асинхронно предоставляет
следующий элемент, подобно `Iterator`.

Благодаря сходству итераторов и потоков данных в Rust поток можно создать из
любого итератора. Как и у итератора, у него вызывают `next`, но затем ожидают
результат. Именно так сделано в листинге 17-21, который пока не компилируется.

**Листинг 17-21. Создание потока данных из итератора и вывод его значений (`src/main.rs`)**

```rust
        let values = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10];
        let iter = values.iter().map(|n| n * 2);
        let mut stream = trpl::stream_from_iter(iter);

        while let Some(value) = stream.next().await {
            println!("The value was: {value}");
        }
```

Сначала массив чисел преобразуется в итератор, а `map` удваивает значения.
Затем `trpl::stream_from_iter` превращает итератор в поток данных. Цикл `while
let` обрабатывает элементы по мере их появления.

Попытка запустить код приводит к ошибке: метод `next` не найден.

```text
error[E0599]: no method named `next` found for struct `tokio_stream::iter::Iter` in the current scope
  --> src/main.rs:10:40
   |
10 |         while let Some(value) = stream.next().await {
   |                                        ^^^^
   |
   = help: items from traits can only be used if the trait is in scope
help: the following traits which provide `next` are implemented but not in scope; perhaps you want to import one of them
   |
1  + use crate::trpl::StreamExt;
   |
1  + use futures_util::stream::stream::StreamExt;
   |
1  + use std::iter::Iterator;
   |
1  + use std::str::pattern::Searcher;
   |
help: there is a method `try_next` with a similar name
   |
10 |         while let Some(value) = stream.try_next().await {
   |                                        ~~~~~~~~
```

Как поясняет компилятор, для вызова `next` в области видимости должен находиться
подходящий типаж. Можно предположить, что это `Stream`, однако метод предоставляет
`StreamExt`. Суффикс `Ext`, сокращение от _extension_ («расширение»), часто
используется в экосистеме Rust для типажа, расширяющего другой типаж.

`Stream` определяет низкоуровневый интерфейс, фактически объединяющий идеи
`Iterator` и `Future`. Поверх него `StreamExt` предоставляет высокоуровневый
API: метод `next` и другие вспомогательные методы, похожие на методы
`Iterator`. Типажи `Stream` и `StreamExt` пока не входят в стандартную
библиотеку Rust, но большинство крейтов экосистемы определяют их сходным
образом.

Чтобы исправить ошибку, импортируем `trpl::StreamExt`, как в листинге 17-22.

**Листинг 17-22. Использование итератора как основы потока данных (`src/main.rs`)**

```rust
use trpl::StreamExt;

fn main() {
    trpl::block_on(async {
        let values = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10];
        // --snip--
```

Теперь код работает как задумано. А поскольку `StreamExt` находится в области
видимости, нам доступны все его вспомогательные методы — почти так же, как при
работе с итераторами.

[17-02-messages]: /RustTranslate/book/17-concurrency-with-async/#message-passing
[iterator-trait]: /RustTranslate/book/13-iterators/#the-iterator-trait-and-the-next-method
