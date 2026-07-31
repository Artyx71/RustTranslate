---
title: "Ссылки и заимствование"
description: "Неизменяемые и изменяемые ссылки, заимствование и защита от висячих ссылок."
sourceFile: ch04-02-references-and-borrowing.md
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

<a id="references-and-borrowing" class="source-anchor"></a>

Проблема кода с кортежем из листинга 4-5 в том, что функция должна вернуть `String` вызывающему коду, иначе строкой нельзя будет пользоваться после вызова `calculate_length`: значение было перемещено в эту функцию. Вместо передачи владения можно предоставить ссылку на значение `String`. *Ссылка* похожа на указатель: это адрес, по которому можно получить доступ к данным, принадлежащим другой переменной. В отличие от указателя, ссылка гарантированно указывает на допустимое значение определённого типа в течение всего времени своего существования.

Вот как можно определить и использовать функцию `calculate_length`, принимающую ссылку вместо владения значением:

<span class="filename">Файл: src/main.rs</span>

```rust
fn main() {
    let s1 = String::from("hello");

    let len = calculate_length(&s1);

    println!("The length of '{s1}' is {len}.");
}

fn calculate_length(s: &String) -> usize {
    s.len()
}
```

Во-первых, код с кортежем исчез и из объявления переменной, и из возвращаемого значения функции. Во-вторых, мы передаём `&s1` в `calculate_length`, а в определении функции указываем `&String` вместо `String`. Амперсанд обозначает *ссылку*: она позволяет обратиться к значению, не получая владение им. Эта связь показана на рисунке 4-6.

<img alt="Ссылка &amp;String s указывает на стековое представление String s1, которое указывает на данные строки в куче." src="/RustTranslate/book-assets/img/trpl04-06.svg" class="center">

<span class="caption">Рисунок 4-6: ссылка <code>&amp;String s</code>, указывающая на <code>String s1</code></span>

> Примечание: противоположностью ссылки с использованием `&` является *разыменование*, выполняемое с помощью оператора разыменования `*`. Мы увидим некоторые варианты использования оператора разыменования в главе 8 и обсудим детали разыменования в главе 15.

Давайте подробнее рассмотрим механизм вызова функции:

```rust
    let s1 = String::from("hello");

    let len = calculate_length(&s1);
```

`&s1` позволяет нам создать ссылку, которая *ссылается* на значение `s1`, но не владеет им. Поскольку она не владеет им, значение, на которое она указывает, не будет удалено, когда ссылка перестанет использоваться.

Сигнатура функции использует `&`, чтобы показать, что параметр `s` имеет тип ссылки. Добавим поясняющие комментарии:

```rust
fn calculate_length(s: &String) -> usize { // s is a reference to a String
    s.len()
} // Here, s goes out of scope. But because s does not have ownership of what
  // it refers to, the String is not dropped.
```

Область действия `s` такая же, как и область действия любого параметра функции, но значение, на которое указывает ссылка, не удаляется, когда `s` перестаёт использоваться, потому что `s` не является его владельцем. Когда функции имеют ссылки в качестве параметров вместо фактических значений, нам не нужно возвращать значения, чтобы вернуть право владения, потому что мы никогда не владели ими.

Процесс создания ссылки называется *заимствованием*. Как и в жизни, если человек чем-то владеет, вы можете это у него позаимствовать, а закончив — вернуть. Владельцем вы не становитесь.

А что произойдёт, если попытаться изменить заимствованное значение? Попробуйте код из листинга 4-6. Спойлер: он не сработает!

<span class="filename">Файл: src/main.rs</span>

```rust
fn main() {
    let s = String::from("hello");

    change(&s);
}

fn change(some_string: &String) {
    some_string.push_str(", world");
}
```

<span class="caption">Листинг 4-6: попытка модификации заимствованной переменной</span>

Вот ошибка:

```console
$ cargo run
   Compiling ownership v0.1.0 (file:///projects/ownership)
error[E0596]: cannot borrow `*some_string` as mutable, as it is behind a `&` reference
 --> src/main.rs:8:5
  |
8 |     some_string.push_str(", world");
  |     ^^^^^^^^^^^ `some_string` is a `&` reference, so it cannot be borrowed as mutable
  |
help: consider changing this to be a mutable reference
  |
7 | fn change(some_string: &mut String) {
  |                         +++

For more information about this error, try `rustc --explain E0596`.
error: could not compile `ownership` (bin "ownership") due to 1 previous error
```

Как переменные неизменяемы по умолчанию, так и ссылки. Нам не разрешено изменять то, на что у нас есть ссылка.

<a id="mutable-references" class="source-anchor"></a>

### Изменяемые ссылки

Мы можем исправить код из листинга 4-6, чтобы позволить себе изменять заимствованное значение, с помощью нескольких небольших настроек, которые используют *изменяемую ссылку*:

<span class="filename">Файл: src/main.rs</span>

```rust
fn main() {
    let mut s = String::from("hello");

    change(&mut s);
}

fn change(some_string: &mut String) {
    some_string.push_str(", world");
}
```

Сначала объявляем `s` изменяемой. Затем при вызове `change` создаём изменяемую ссылку `&mut s`, а в сигнатуре функции принимаем её как `some_string: &mut String`. Теперь ясно, что `change` может изменить заимствованное значение.

Изменяемые ссылки имеют одно большое ограничение: если у вас есть изменяемая ссылка на значение, у вас не может быть других ссылок на это же значение. Код, который пытается создать две изменяемые ссылки на `s`, завершится ошибкой:

<span class="filename">Файл: src/main.rs</span>

```rust
    let mut s = String::from("hello");

    let r1 = &mut s;
    let r2 = &mut s;

    println!("{r1}, {r2}");
```

Описание ошибки:

```console
$ cargo run
   Compiling ownership v0.1.0 (file:///projects/ownership)
error[E0499]: cannot borrow `s` as mutable more than once at a time
 --> src/main.rs:5:14
  |
4 |     let r1 = &mut s;
  |              ------ first mutable borrow occurs here
5 |     let r2 = &mut s;
  |              ^^^^^^ second mutable borrow occurs here
6 |
7 |     println!("{r1}, {r2}");
  |                -- first borrow later used here

For more information about this error, try `rustc --explain E0499`.
error: could not compile `ownership` (bin "ownership") due to 1 previous error
```

Ошибка сообщает, что `s` нельзя заимствовать как изменяемую более одного раза одновременно. Первое изменяемое заимствование находится в `r1` и продолжается до использования в `println!`. Между созданием этой ссылки и её использованием мы попытались создать `r2`, заимствующую те же данные.

Запрет на несколько одновременных изменяемых ссылок разрешает изменение данных, но делает его контролируемым. Новичкам в Rust к этому бывает непросто привыкнуть, поскольку многие языки позволяют изменять значение в любой момент. Зато Rust может предотвращать гонки данных при компиляции. *Гонка данных* похожа на состояние гонки и возникает при одновременном выполнении трёх условий:

- Два или более указателя одновременно обращаются к одним и тем же данным.
- Хотя бы один указатель используется для записи.
- Доступ к данным не синхронизируется.

Гонки данных вызывают неопределённое поведение, и их может быть сложно диагностировать и исправить, когда вы пытаетесь отследить их во время выполнения. Rust предотвращает такую проблему, отказываясь компилировать код с гонками данных!

Как всегда, мы можем использовать фигурные скобки для создания новой области видимости, позволяющей использовать несколько изменяемых ссылок, но не *одновременно*:

```rust
    let mut s = String::from("hello");

    {
        let r1 = &mut s;
    } // r1 goes out of scope here, so we can make a new reference with no problems.

    let r2 = &mut s;
```

Rust применяет аналогичное правило для комбинирования изменяемых и неизменяемых ссылок. Этот код приводит к ошибке:

```rust
    let mut s = String::from("hello");

    let r1 = &s; // no problem
    let r2 = &s; // no problem
    let r3 = &mut s; // BIG PROBLEM

    println!("{r1}, {r2}, and {r3}");
```

Ошибка:

```console
$ cargo run
   Compiling ownership v0.1.0 (file:///projects/ownership)
error[E0502]: cannot borrow `s` as mutable because it is also borrowed as immutable
 --> src/main.rs:6:14
  |
4 |     let r1 = &s; // no problem
  |              -- immutable borrow occurs here
5 |     let r2 = &s; // no problem
6 |     let r3 = &mut s; // BIG PROBLEM
  |              ^^^^^^ mutable borrow occurs here
7 |
8 |     println!("{r1}, {r2}, and {r3}");
  |                -- immutable borrow later used here

For more information about this error, try `rustc --explain E0502`.
error: could not compile `ownership` (bin "ownership") due to 1 previous error
```

Итак, изменяемая ссылка *также* не может существовать одновременно с неизменяемой ссылкой на то же значение.

Пользователи неизменяемой ссылки не ожидают, что значение внезапно изменится из-под них! Однако разрешены множественные неизменяемые ссылки, потому что никто, кто просто читает данные, не может повлиять на чтение данных кем-либо ещё.

Область действия ссылки начинается в месте её создания и продолжается до последнего использования. Например, следующий код компилируется, потому что неизменяемые ссылки последний раз используются в `println!` до создания изменяемой ссылки:

```rust
    let mut s = String::from("hello");

    let r1 = &s; // no problem
    let r2 = &s; // no problem
    println!("{r1} and {r2}");
    // Variables r1 and r2 will not be used after this point.

    let r3 = &mut s; // no problem
    println!("{r3}");
```

Области неизменяемых ссылок `r1` и `r2` заканчиваются после `println!`, где они использовались в последний раз, то есть до создания изменяемой ссылки `r3`. Области не пересекаются, поэтому код допустим: компилятор видит, что ссылки уже не используются, хотя лексическая область видимости ещё не закончилась.

Несмотря на то, что ошибки заимствования могут иногда вызывать разочарование, помните, что компилятор Rust заранее указывает на потенциальную ошибку (во время компиляции, а не во время выполнения) и точно показывает, в чем проблема. Тогда вам не придётся выяснять, почему ваши данные оказались не такими, как вы ожидали.

<a id="dangling-references" class="source-anchor"></a>

### Висячие ссылки

В языках с указателями легко по ошибке создать *висячий указатель* — указатель на участок памяти, который после освобождения мог быть отдан другому коду. В Rust компилятор гарантирует, что ссылки не бывают висячими: если существует ссылка на данные, эти данные не выйдут из области видимости раньше ссылки.

Давайте попробуем создать висячую ссылку, чтобы увидеть, как Rust предотвращает их появление с помощью ошибки во время компиляции:

<span class="filename">Файл: src/main.rs</span>

```rust
fn main() {
    let reference_to_nothing = dangle();
}

fn dangle() -> &String {
    let s = String::from("hello");

    &s
}
```

Здесь ошибка:

```console
$ cargo run
   Compiling ownership v0.1.0 (file:///projects/ownership)
error[E0106]: missing lifetime specifier
 --> src/main.rs:5:16
  |
5 | fn dangle() -> &String {
  |                ^ expected named lifetime parameter
  |
  = help: this function's return type contains a borrowed value, but there is no value for it to be borrowed from
help: consider using the `'static` lifetime, but this is uncommon unless you're returning a borrowed value from a `const` or a `static`
  |
5 | fn dangle() -> &'static String {
  |                 +++++++
help: instead, you are more likely to want to return an owned value
  |
5 - fn dangle() -> &String {
5 + fn dangle() -> String {
  |

For more information about this error, try `rustc --explain E0106`.
error: could not compile `ownership` (bin "ownership") due to 1 previous error
```

Это сообщение об ошибке относится к особенности языка, которую мы ещё не рассмотрели: времени жизни. Мы подробно обсудим времена жизни в главе 10. Но если вы не обращаете внимания на части, касающиеся времени жизни, сообщение будет содержать ключ к тому, почему этот код является проблемой:

```text
this function's return type contains a borrowed value, but there is no value
for it to be borrowed from
```

Давайте подробнее рассмотрим, что именно происходит на каждом этапе нашего кода `dangle`:

<span class="filename">Файл: src/main.rs</span>

```rust
fn dangle() -> &String { // dangle returns a reference to a String

    let s = String::from("hello"); // s is a new String

    &s // we return a reference to the String, s
} // Here, s goes out of scope and is dropped, so its memory goes away.
  // Danger!
```

Поскольку `s` создаётся внутри `dangle`, когда код `dangle` будет завершён, `s` будет освобождена. Но мы попытались вернуть ссылку на неё. Это означает, что эта ссылка будет указывать на недопустимую `String`. Это нехорошо! Rust не позволит нам сделать это.

Решением будет вернуть непосредственно `String`:

```rust
fn no_dangle() -> String {
    let s = String::from("hello");

    s
}
```

Это работает без проблем. Владение перемещено, и ничего не освобождено.

<a id="the-rules-of-references" class="source-anchor"></a>

### Правила работы с ссылками

Повторим правила работы со ссылками:

- В любой момент времени может существовать *либо* одна изменяемая ссылка, *либо* любое количество неизменяемых ссылок.
- Все ссылки должны быть действительными.

Далее мы рассмотрим другой вид ссылок — срезы.
