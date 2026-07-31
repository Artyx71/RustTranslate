---
title: "Установка двоичных файлов с помощью cargo install"
description: "Проверенный русский перевод раздела об установке программ с помощью cargo install."
sourceFile: ch14-04-installing-binaries.md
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
  <span>Статус: проверено · перевод сообщества</span>
</div>

<a id="installing-binaries-with-cargo-install" class="source-anchor"></a>

<!-- Old link, do not remove -->

<a id="installing-binaries-from-cratesio-with-cargo-install" class="compat-anchor"></a>


Команда `cargo install` позволяет локально устанавливать и использовать исполняемые крейты. Она не предназначена для замены системных пакетов; она используется как удобный способ Rust разработчикам устанавливать инструменты, которыми другие разработчики поделились на сайте [crates.io](https://crates.io/). Заметьте, можно устанавливать только пакеты, имеющие исполняемые целевые крейты. *Исполняемой целью* (binary target) является запускаемая программа, созданная и имеющая в составе крейта файл *src/main.rs* или другой файл, указанный как исполняемый, в отличии от библиотечных крейтов, которые не могут запускаться сами по себе, но подходят для включения в другие программы. Обычно крейт содержит информацию в файле *README*, является ли он библиотекой, исполняемым файлом или обоими вместе.

Все исполняемые файлы установленные командой `cargo install` сохранены в корневой установочной папке *bin*. Если вы установили Rust с помощью *rustup.rs* и у вас его нет в пользовательских конфигурациях, то этим каталогом будет *$HOME/.cargo/bin*. Он гарантирует, что каталог находится в вашем окружении `$PATH`, чтобы вы имели возможность запускать программы, которые вы установили командой `cargo install`.

Так, например, в главе 12 мы упоминали, что для поиска файлов существует реализация утилиты `grep` на Rust под названием `ripgrep`. Чтобы установить `ripgrep`, мы можем выполнить следующее:

<!-- manual-regeneration
cargo install something you don't have, copy relevant output below
-->

```console
$ cargo install ripgrep
    Updating crates.io index
  Downloaded ripgrep v13.0.0
  Downloaded 1 crate (243.3 KB) in 0.88s
  Installing ripgrep v13.0.0
--snip--
   Compiling ripgrep v13.0.0
    Finished release [optimized + debuginfo] target(s) in 3m 10s
  Installing ~/.cargo/bin/rg
   Installed package `ripgrep v13.0.0` (executable `rg`)
```

Последняя строка вывода показывает местоположение и название установленного исполняемого файла, который в случае `ripgrep` называется `rg`. Если вашей установочной директорией является `$PATH`, как уже упоминалось ранее, вы можете запустить `rg --help` и начать использовать более быстрый и грубый инструмент для поиска файлов!
