---
title: "Конкурентность с помощью async"
description: "Проверенный перевод о конкурентных асинхронных задачах, каналах, владении и объединении фьючерсов в Rust."
sourceFile: ch17-02-concurrency-with-async.md
sourceCommit: 917544888a55e4da7109bdba8c88c893c0da70f4
reviewStatus: reviewed
lastUpdated: 2026-07-31
sidebar:
  badge:
    text: проверено
    variant: success
---

<div class="translation-meta">
  <span>Оригинал: <code>9175448</code></span>
  <span>Статус: сверено с оригиналом</span>
</div>

<a id="applying-concurrency-with-async" class="source-anchor"></a>
<a id="concurrency-with-async"></a>

В этом разделе мы применим асинхронность к некоторым задачам конкурентности,
которые решали с помощью потоков в главе 16. Основные идеи уже знакомы, поэтому
сосредоточимся на различиях между потоками и фьючерсами.

Асинхронные API для конкурентности часто похожи на API потоков, а иногда сильно
отличаются. Даже внешне похожие API нередко ведут себя по-разному и почти всегда
обладают разными характеристиками производительности.

<a id="counting"></a>
<a id="creating-a-new-task-with-spawn_task" class="source-anchor"></a>

### Создание новой задачи с помощью `spawn_task`

В разделе [«Создание нового потока с помощью spawn»][thread-spawn] главы 16 мы
считали числа в двух потоках. Повторим пример асинхронно. Крейт `trpl`
предоставляет похожую на `thread::spawn` функцию `spawn_task` и асинхронный
аналог `thread::sleep` — функцию `sleep` (листинг 17-6).

**Листинг 17-6. Новая задача печатает сообщения одновременно с главной задачей (`src/main.rs`)**

```rust
use std::time::Duration;

fn main() {
    trpl::block_on(async {
        trpl::spawn_task(async {
            for i in 1..10 {
                println!("hi number {i} from the first task!");
                trpl::sleep(Duration::from_millis(500)).await;
            }
        });

        for i in 1..5 {
            println!("hi number {i} from the second task!");
            trpl::sleep(Duration::from_millis(500)).await;
        }
    });
}
```

В `main` вызывается `trpl::block_on`, чтобы верхнеуровневый блок мог быть
асинхронным.

> Примечание. Во всех следующих примерах главы используется такая же обёртка с
> `trpl::block_on` в `main`, поэтому мы часто будем опускать её вместе с самой
> `main`. Не забудьте добавить обёртку в свой код.

Внутри блока находятся два цикла. Перед следующим сообщением каждый ожидает
`trpl::sleep` продолжительностью полсекунды. Один цикл помещён в задачу
`trpl::spawn_task`, второй выполняется в верхнеуровневом блоке.

Поведение похоже на версию с потоками. При запуске порядок сообщений может
отличаться:

```text
hi number 1 from the second task!
hi number 1 from the first task!
hi number 2 from the first task!
hi number 2 from the second task!
hi number 3 from the first task!
hi number 3 from the second task!
hi number 4 from the first task!
hi number 4 from the second task!
hi number 5 from the first task!
```

Программа останавливается, как только завершается цикл главного асинхронного
блока: при выходе из `main` порождённая задача закрывается. Чтобы дождаться её
до конца, нужен дескриптор объединения. Для потока мы блокирующе вызывали
`join`; дескриптор асинхронной задачи сам является фьючерсом, поэтому в листинге
17-7 его можно ожидать. Его `Output` имеет тип `Result`, который затем
распаковывается.

**Листинг 17-7. `await` дескриптора позволяет задаче завершиться (`src/main.rs`)**

```rust
        let handle = trpl::spawn_task(async {
            for i in 1..10 {
                println!("hi number {i} from the first task!");
                trpl::sleep(Duration::from_millis(500)).await;
            }
        });

        for i in 1..5 {
            println!("hi number {i} from the second task!");
            trpl::sleep(Duration::from_millis(500)).await;
        }

        handle.await.unwrap();
```

Теперь оба цикла выполняются полностью:

```text
hi number 1 from the second task!
hi number 1 from the first task!
hi number 2 from the first task!
hi number 2 from the second task!
hi number 3 from the first task!
hi number 3 from the second task!
hi number 4 from the first task!
hi number 4 from the second task!
hi number 5 from the first task!
hi number 6 from the first task!
hi number 7 from the first task!
hi number 8 from the first task!
hi number 9 from the first task!
```

Пока различается в основном синтаксис: вместо `join` у дескриптора мы применяем
`await` и ожидаем вызовы `sleep`.

Но важнее то, что дополнительный поток ОС вообще не потребовался. Более того,
здесь не обязательно создавать даже отдельную задачу. Асинхронные блоки
компилируются в анонимные фьючерсы, и среда может выполнить оба до конца с
помощью `trpl::join`.

В разделе [«Ожидание завершения всех потоков»][join-handles] мы вызывали `join`
у `JoinHandle`, возвращённого `std::thread::spawn`. Функция `trpl::join` делает
похожее для фьючерсов. Получив два фьючерса, она создаёт новый, результат
которого после завершения _обоих_ — кортеж их результатов. Поэтому в листинге
17-8 ожидается не каждый `fut1` и `fut2` отдельно, а фьючерс, созданный
`trpl::join`. Его кортеж из двух значений `()` нам не нужен.

**Листинг 17-8. Ожидание двух анонимных фьючерсов через `trpl::join` (`src/main.rs`)**

```rust
        let fut1 = async {
            for i in 1..10 {
                println!("hi number {i} from the first task!");
                trpl::sleep(Duration::from_millis(500)).await;
            }
        };

        let fut2 = async {
            for i in 1..5 {
                println!("hi number {i} from the second task!");
                trpl::sleep(Duration::from_millis(500)).await;
            }
        };

        trpl::join(fut1, fut2).await;
```

Оба фьючерса завершаются полностью:

```text
hi number 1 from the first task!
hi number 1 from the second task!
hi number 2 from the first task!
hi number 2 from the second task!
hi number 3 from the first task!
hi number 3 from the second task!
hi number 4 from the first task!
hi number 4 from the second task!
hi number 5 from the first task!
hi number 6 from the first task!
hi number 7 from the first task!
hi number 8 from the first task!
hi number 9 from the first task!
```

Теперь порядок будет одинаковым при каждом запуске — в отличие от потоков и
`trpl::spawn_task`. Функция `trpl::join` _справедлива_: она поочерёдно и с
одинаковой частотой проверяет фьючерсы, не позволяя одному уйти вперёд, если
готов второй. Потоками распоряжается ОС, выбирая поток и длительность его
работы; асинхронными задачами распоряжается среда выполнения. На практике среда
сама может использовать потоки ОС, и обеспечить справедливость сложнее, но это
возможно. Среды не обязаны гарантировать её для любой операции и часто дают
разные API, позволяющие выбрать нужное поведение.

Поэкспериментируйте:

- уберите асинхронный блок вокруг одного или обоих циклов;
- ожидайте каждый блок сразу после его объявления;
- оберните только первый цикл, а его фьючерс ожидайте после второго цикла.

Попробуйте предсказать вывод каждого варианта до запуска.

<a id="message-passing"></a>
<a id="counting-up-on-two-tasks-using-message-passing"></a>
<a id="sending-data-between-two-tasks-using-message-passing" class="source-anchor"></a>

### Передача данных между задачами с помощью сообщений

Для обмена данными между фьючерсами снова воспользуемся передачей сообщений, но
с асинхронными типами и функциями. Путь немного отличается от раздела
[«Передача данных между потоками с помощью сообщений»][message-passing-threads]
главы 16, чтобы подчеркнуть различия потоков и фьючерсов. В листинге 17-9 есть
только один асинхронный блок — отдельная задача пока не создаётся.

**Листинг 17-9. Создание асинхронного канала со сторонами `tx` и `rx` (`src/main.rs`)**

```rust
        let (tx, mut rx) = trpl::channel();

        let val = String::from("hi");
        tx.send(val).unwrap();

        let received = rx.recv().await.unwrap();
        println!("received '{received}'");
```

`trpl::channel` — асинхронная версия многопроизводительного
однопотребительского канала из главы 16. Отличий немного: приёмник `rx`
изменяемый, а `recv` не возвращает значение сразу, а создаёт ожидаемый фьючерс.
Для отправки сообщения не требуется создавать поток или задачу — достаточно
ожидать `rx.recv`.

Синхронный `Receiver::recv` из `std::mpsc::channel` блокирует поток до прихода
сообщения. Асинхронный `trpl::Receiver::recv` вместо блокировки возвращает
управление среде, пока не придёт сообщение либо не закроется отправляющая
сторона. `send` ожидать не нужно: он не блокируется, поскольку канал не имеет
ограничения ёмкости.

> Примечание. Весь код внутри асинхронного блока `trpl::block_on` может не
> блокироваться, однако внешний код блокируется до возврата `block_on`. В этом
> и смысл функции: она позволяет выбрать место блокировки на наборе
> асинхронных операций — границу синхронного и асинхронного кода.

Сообщение приходит сразу, а конкурентности здесь пока нет: всё происходит
последовательно, как если бы фьючерсы вообще не использовались.

Исправим первую часть, отправляя несколько сообщений с паузой между ними
(листинг 17-10).

**Листинг 17-10. Отправка и получение нескольких сообщений через асинхронный канал (`src/main.rs`)**

```rust
        let (tx, mut rx) = trpl::channel();

        let vals = vec![
            String::from("hi"),
            String::from("from"),
            String::from("the"),
            String::from("future"),
        ];

        for val in vals {
            tx.send(val).unwrap();
            trpl::sleep(Duration::from_millis(500)).await;
        }

        while let Some(value) = rx.recv().await {
            println!("received '{value}'");
        }
```

Сообщения нужно ещё и получить. Их число здесь известно, поэтому можно было бы
четырежды вызвать `rx.recv().await`. Но обычно число сообщений заранее
неизвестно, и ждать нужно до тех пор, пока канал не сообщит об их окончании.

В листинге 16-10 элементы синхронного канала обрабатывались циклом `for`. Для
асинхронно создаваемой последовательности `for` пока использовать нельзя,
поэтому применим условный цикл `while let` — циклический аналог конструкции
`if let` из раздела [«Краткий поток управления с if let и
let...else»][if-let] главы 6. Он работает, пока образец совпадает со значением.

Вызов `rx.recv` создаёт ожидаемый фьючерс, который среда приостанавливает до
готовности. Для каждого пришедшего сообщения он выдаёт `Some(message)`. После
закрытия канала — даже если ни одного сообщения не было — он выдаёт `None`,
сообщая, что опрос и ожидание можно прекратить.

Цикл `while let` объединяет эти части. При `Some(message)` сообщение доступно
в теле, а при `None` цикл завершается. После каждой итерации код снова доходит
до `await`, и среда приостанавливает его до следующего сообщения.

Теперь сообщения отправляются и принимаются, но остаются две проблемы. Они
появляются не каждые полсекунды, а все сразу через две секунды после запуска.
Кроме того, программа никогда не завершается и бесконечно ждёт новых сообщений;
остановить её можно сочетанием <kbd>Ctrl</kbd>+<kbd>C</kbd>.

<a id="code-within-one-async-block-executes-linearly" class="source-anchor"></a>

#### Код внутри одного асинхронного блока выполняется последовательно

Почему сообщения приходят разом после полной задержки? Внутри одного
асинхронного блока точки `await` выполняются в том порядке, в каком записаны.

В листинге 17-10 лишь один асинхронный блок, поэтому всё в нём идёт
последовательно — конкурентности нет. Сначала выполняются все `tx.send`,
перемежаясь с вызовами `trpl::sleep` и их точками ожидания. Только после этого
цикл `while let` доходит до ожидаемых вызовов `recv`.

Чтобы пауза действительно разделяла сообщения, операции `tx` и `rx` нужно
поместить в разные асинхронные блоки (листинг 17-11). Среда сможет исполнять их
отдельно через `trpl::join`, как в листинге 17-8. Мы ожидаем результат `join`,
а не фьючерсы по одному: последовательное ожидание снова создало бы именно тот
линейный поток исполнения, от которого мы избавляемся.

**Листинг 17-11. `send` и `recv` разделены между асинхронными блоками (`src/main.rs`)**

```rust
        let tx_fut = async {
            let vals = vec![
                String::from("hi"),
                String::from("from"),
                String::from("the"),
                String::from("future"),
            ];

            for val in vals {
                tx.send(val).unwrap();
                trpl::sleep(Duration::from_millis(500)).await;
            }
        };

        let rx_fut = async {
            while let Some(value) = rx.recv().await {
                println!("received '{value}'");
            }
        };

        trpl::join(tx_fut, rx_fut).await;
```

Теперь сообщения печатаются с интервалом 500 миллисекунд, а не все вместе
через две секунды.

<a id="moving-ownership-into-an-async-block" class="source-anchor"></a>

#### Перемещение владения в асинхронный блок

Программа по-прежнему не завершается из-за взаимодействия `while let` и
`trpl::join`:

- фьючерс `trpl::join` завершается только после _обоих_ аргументов;
- `tx_fut` завершается после паузы, следующей за последним сообщением из `vals`;
- `rx_fut` завершается только после выхода из `while let`;
- цикл завершится, только когда `rx.recv` выдаст `None`;
- это произойдёт только после закрытия отправляющей стороны канала;
- канал закроется после `rx.close` либо уничтожения `tx`;
- `rx.close` нигде не вызывается, а `tx` останется жить до завершения внешнего
  блока, переданного в `trpl::block_on`;
- внешний блок не завершится, пока ожидает `trpl::join`, и цепочка замыкается.

Сейчас отправляющий блок лишь _заимствует_ `tx`, поскольку для `send` владение
не требуется. Если _переместить_ `tx` в этот блок, отправитель будет уничтожен
при завершении блока. В разделе [«Заимствование или перемещение захваченных
значений»][capture-or-move] главы 13 мы применяли `move` к замыканиям, а в
разделе [«Замыкания move в потоках»][move-threads] главы 16 перемещали в них
данные для потоков. С асинхронными блоками `move` работает так же.

В листинге 17-12 отправляющий блок заменён с `async` на `async move`.

**Листинг 17-12. Исправленная версия корректно завершается (`src/main.rs`)**

```rust
        let (tx, mut rx) = trpl::channel();

        let tx_fut = async move {
            // --snip--
```

После последней отправки и получения эта версия корректно закрывается. Теперь
посмотрим, как отправлять данные из нескольких фьючерсов.

<a id="joining-a-number-of-futures-with-the-join-macro" class="source-anchor"></a>

#### Объединение нескольких фьючерсов макросом `join!`

Асинхронный канал поддерживает несколько производителей, поэтому `tx` можно
клонировать и отправлять сообщения из нескольких фьючерсов (листинг 17-13).

**Листинг 17-13. Несколько производителей в асинхронных блоках (`src/main.rs`)**

```rust
        let (tx, mut rx) = trpl::channel();

        let tx1 = tx.clone();
        let tx1_fut = async move {
            let vals = vec![
                String::from("hi"),
                String::from("from"),
                String::from("the"),
                String::from("future"),
            ];

            for val in vals {
                tx1.send(val).unwrap();
                trpl::sleep(Duration::from_millis(500)).await;
            }
        };

        let rx_fut = async {
            while let Some(value) = rx.recv().await {
                println!("received '{value}'");
            }
        };

        let tx_fut = async move {
            let vals = vec![
                String::from("more"),
                String::from("messages"),
                String::from("for"),
                String::from("you"),
            ];

            for val in vals {
                tx.send(val).unwrap();
                trpl::sleep(Duration::from_millis(1500)).await;
            }
        };

        trpl::join!(tx1_fut, tx_fut, rx_fut);
```

Сначала вне первого блока клонируется `tx`, создавая `tx1`, который затем
перемещается в блок. Исходный `tx` перемещается во второй отправляющий блок, где
сообщения идут с большей задержкой. Этот блок объявлен после принимающего, но
мог бы находиться и раньше: важен порядок ожидания фьючерсов, а не их создания.

Оба отправляющих блока должны быть `async move`, чтобы `tx1` и `tx`
уничтожились после их завершения. Иначе программа снова попала бы в бесконечное
ожидание.

Для третьего фьючерса вместо `trpl::join` применяется `trpl::join!`. Макрос
ожидает любое известное на этапе компиляции число фьючерсов. Коллекции заранее
неизвестного размера мы обсудим позднее.

Сообщения обоих производителей приходят с соответствующими задержками:

```text
received 'hi'
received 'more'
received 'from'
received 'the'
received 'messages'
received 'future'
received 'for'
received 'you'
```

Мы научились передавать данные между фьючерсами, увидели последовательное
выполнение внутри одного асинхронного блока, переместили владение в такой блок и
объединили несколько фьючерсов. Далее разберём, как и зачем явно сообщать среде,
что она может переключиться на другую задачу.

[thread-spawn]: /RustTranslate/book/16-threads/#creating-a-new-thread-with-spawn
[join-handles]: /RustTranslate/book/16-threads/#waiting-for-all-threads-to-finish
[message-passing-threads]: /RustTranslate/book/16-message-passing/
[if-let]: /RustTranslate/book/06-if-let/
[capture-or-move]: /RustTranslate/book/13-closures/#capturing-references-or-moving-ownership
[move-threads]: /RustTranslate/book/16-threads/#using-move-closures-with-threads
