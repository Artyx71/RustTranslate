---
title: "Опровержимость: может ли шаблон не совпасть"
description: "Проверенный перевод об опровержимых и неопровержимых шаблонах и выборе let, let...else и match в Rust."
sourceFile: ch19-02-refutability.md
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

<a id="refutability-whether-a-pattern-might-fail-to-match" class="source-anchor"></a>

Шаблоны бывают опровержимыми и неопровержимыми. _Неопровержимый_ шаблон
совпадает с любым возможным переданным значением. Например, `x` в `let x = 5;`
совпадает всегда. _Опровержимый_ шаблон может не совпасть. Например, `Some(x)`
в `if let Some(x) = a_value` не совпадёт, если `a_value` содержит `None`.

Параметры функций, инструкции `let` и циклы `for` принимают только
неопровержимые шаблоны: при несовпадении программа не смогла бы осмысленно
продолжить работу. Выражения `if let`, циклы `while let` и инструкции
`let...else` допускают оба вида, но компилятор предупреждает о неопровержимом
шаблоне. Эти конструкции предназначены именно для разного поведения в случаях
успеха и неудачи.

Обычно об этом различии не приходится задумываться, но оно встречается в
сообщениях об ошибках. Тогда в зависимости от желаемого поведения нужно изменить
либо сам шаблон, либо конструкцию, в которой он применяется.

В листинге 19-8 опровержимый `Some(x)` используется там, где `let` требует
неопровержимый шаблон. Код не компилируется.

**Листинг 19-8. Опровержимый шаблон в `let`**

```rust
let some_option_value: Option<i32> = None;
let Some(x) = some_option_value;
```

При `None` шаблон `Some(x)` не совпадёт, а у обычного `let` нет способа
обработать этот случай. Компилятор справедливо сообщает, что вариант `None` не
покрыт:

```text
error[E0005]: refutable pattern in local binding
 --> src/main.rs:3:9
  |
3 |     let Some(x) = some_option_value;
  |         ^^^^^^^ pattern `None` not covered
  |
  = note: `let` bindings require an "irrefutable pattern", like a `struct` or an `enum` with only one variant
help: you might want to use `let...else` to handle the variant that isn't matched
  |
3 |     let Some(x) = some_option_value else { todo!() };
  |                                     ++++++++++++++++
```

Если опровержимый шаблон нужен в месте, требующем неопровержимый, можно изменить
конструкцию. `let...else` передаст несовпавшее значение блоку `else`. Листинг
19-9 исправляет предыдущий пример.

**Листинг 19-9. `let...else` обрабатывает несовпадение опровержимого шаблона**

```rust
let some_option_value: Option<i32> = None;
let Some(x) = some_option_value else {
    return;
};
```

Теперь у программы есть путь выхода и код корректен. Но неопровержимый шаблон
в `let...else` приведёт к предупреждению. В листинге 19-10 `x` совпадает всегда.

**Листинг 19-10. Неопровержимый шаблон в `let...else`**

```rust
let x = 5 else {
    return;
};
```

Компилятор объясняет, что ветвь `else` недостижима:

```text
warning: unreachable `else` clause
 --> src/main.rs:2:15
  |
2 |     let x = 5 else {
  |     --------- ^^^^
  |     |
  |     assigning to binding pattern will always succeed
  |
  = note: this pattern always matches, so the else clause is unreachable
```

По той же причине ветви `match` должны использовать опровержимые шаблоны, кроме
последней, которая неопровержимо покрывает оставшиеся значения. Rust разрешает
неопровержимый шаблон в `match` с одной ветвью, но такая запись обычно не имеет
смысла и заменяется простым `let`.

Теперь, зная места применения и различие двух видов шаблонов, рассмотрим весь
доступный синтаксис шаблонов.
