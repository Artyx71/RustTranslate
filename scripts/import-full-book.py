#!/usr/bin/env python3
"""Import the complete Rust Book into the Starlight site.

The script intentionally separates reviewed pages already present in the
repository from imported drafts. Chapters available in the community Russian
translation are reused; the new async chapter is translated with a local
CTranslate2 model. mdBook include directives are expanded so the generated
Markdown works in Astro without mdBook.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import sys
from urllib.parse import unquote
from dataclasses import dataclass
from pathlib import Path


REVIEWED_SOURCES = {
    "title-page.md",
    "foreword.md",
    "ch00-00-introduction.md",
    "ch01-00-getting-started.md",
    "ch01-01-installation.md",
    "ch01-02-hello-world.md",
    "ch01-03-hello-cargo.md",
    "ch02-00-guessing-game-tutorial.md",
    "ch03-00-common-programming-concepts.md",
    "ch03-01-variables-and-mutability.md",
    "ch03-02-data-types.md",
    "ch03-03-how-functions-work.md",
    "ch03-04-comments.md",
    "ch03-05-control-flow.md",
    "ch04-00-understanding-ownership.md",
    "ch04-01-what-is-ownership.md",
    "ch04-02-references-and-borrowing.md",
    "ch04-03-slices.md",
    "ch05-00-structs.md",
    "ch05-01-defining-structs.md",
    "ch05-02-example-structs.md",
    "ch05-03-method-syntax.md",
    "ch06-00-enums.md",
    "ch06-01-defining-an-enum.md",
    "ch06-02-match.md",
    "ch06-03-if-let.md",
    "ch07-00-managing-growing-projects-with-packages-crates-and-modules.md",
    "ch07-01-packages-and-crates.md",
    "ch07-02-defining-modules-to-control-scope-and-privacy.md",
    "ch07-03-paths-for-referring-to-an-item-in-the-module-tree.md",
    "ch07-04-bringing-paths-into-scope-with-the-use-keyword.md",
    "ch07-05-separating-modules-into-different-files.md",
    "ch08-00-common-collections.md",
    "ch08-01-vectors.md",
    "ch08-02-strings.md",
    "ch08-03-hash-maps.md",
    "ch09-00-error-handling.md",
    "ch09-01-unrecoverable-errors-with-panic.md",
    "ch09-02-recoverable-errors-with-result.md",
    "ch09-03-to-panic-or-not-to-panic.md",
    "ch10-00-generics.md",
    "ch10-01-syntax.md",
    "ch10-02-traits.md",
    "ch10-03-lifetime-syntax.md",
    "ch11-00-testing.md",
    "ch11-01-writing-tests.md",
    "ch11-02-running-tests.md",
    "ch11-03-test-organization.md",
    "ch12-00-an-io-project.md",
    "ch12-01-accepting-command-line-arguments.md",
    "ch12-02-reading-a-file.md",
    "ch12-03-improving-error-handling-and-modularity.md",
    "ch12-04-testing-the-librarys-functionality.md",
    "ch12-05-working-with-environment-variables.md",
    "ch12-06-writing-to-stderr-instead-of-stdout.md",
    "ch13-00-functional-features.md",
    "ch13-01-closures.md",
    "ch13-02-iterators.md",
    "ch13-03-improving-our-io-project.md",
    "ch13-04-performance.md",
    "ch14-00-more-about-cargo.md",
    "ch14-01-release-profiles.md",
    "ch14-02-publishing-to-crates-io.md",
    "ch14-03-cargo-workspaces.md",
    "ch14-04-installing-binaries.md",
    "ch14-05-extending-cargo.md",
    "ch15-00-smart-pointers.md",
    "ch15-01-box.md",
    "ch15-02-deref.md",
    "ch15-03-drop.md",
    "ch15-04-rc.md",
    "ch15-05-interior-mutability.md",
    "ch15-06-reference-cycles.md",
    "ch16-00-concurrency.md",
    "ch16-01-threads.md",
    "ch16-02-message-passing.md",
    "ch16-03-shared-state.md",
    "ch16-04-extensible-concurrency-sync-and-send.md",
    "ch17-00-async-await.md",
    "ch17-01-futures-and-syntax.md",
    "ch17-02-concurrency-with-async.md",
    "ch17-03-more-futures.md",
    "ch17-04-streams.md",
    "ch17-05-traits-for-async.md",
    "ch17-06-futures-tasks-threads.md",
    "ch18-00-oop.md",
    "ch18-01-what-is-oo.md",
    "ch18-02-trait-objects.md",
    "ch18-03-oo-design-patterns.md",
    "ch19-00-patterns.md",
    "ch19-01-all-the-places-for-patterns.md",
    "ch19-02-refutability.md",
    "ch19-03-pattern-syntax.md",
    "ch20-00-advanced-features.md",
    "ch20-01-unsafe-rust.md",
    "ch20-02-advanced-traits.md",
    "ch20-03-advanced-types.md",
    "ch20-04-advanced-functions-and-closures.md",
    "ch20-05-macros.md",
    "ch21-00-final-project-a-web-server.md",
    "ch21-01-single-threaded.md",
    "ch21-02-multithreaded.md",
    "ch21-03-graceful-shutdown-and-cleanup.md",
    "appendix-00.md",
    "appendix-01-keywords.md",
    "appendix-02-operators.md",
    "appendix-03-derivable-traits.md",
    "appendix-04-useful-development-tools.md",
    "appendix-05-editions.md",
    "appendix-06-translation.md",
    "appendix-07-nightly-rust.md",
}

APPENDIX_TITLES_RU = {
    "appendix-00.md": "Приложения",
    "appendix-01-keywords.md": "Приложение A: Ключевые слова",
    "appendix-02-operators.md": "Приложение B: Операторы и символы",
    "appendix-03-derivable-traits.md": "Приложение C: Выводимые типажи",
    "appendix-04-useful-development-tools.md": "Приложение D: Полезные инструменты разработки",
    "appendix-05-editions.md": "Приложение E: Редакции",
    "appendix-06-translation.md": "Приложение F: Переводы книги",
    "appendix-07-nightly-rust.md": "Приложение G: Как создаётся Rust и Nightly Rust",
}

SPECIAL_LEGACY_FILES = {
    "ch20-00-advanced-features.md": "ch19-00-advanced-features.md",
    "ch20-01-unsafe-rust.md": "ch19-01-unsafe-rust.md",
    "ch20-02-advanced-traits.md": "ch19-03-advanced-traits.md",
    "ch20-03-advanced-types.md": "ch19-04-advanced-types.md",
    "ch20-04-advanced-functions-and-closures.md": "ch19-05-advanced-functions-and-closures.md",
    "ch20-05-macros.md": "ch19-06-macros.md",
}

INCLUDE_RE = re.compile(
    r"\{\{#(?P<kind>rustdoc_include|include)\s+(?P<spec>[^}]+)\}\}"
)
SOURCE_LINK_RE = re.compile(
    r"(?P<prefix>\]\()(?P<file>(?:ch\d{2}|appendix)-[^)#]+\.(?:html|md))"
    r"(?P<fragment>#[^)]+)?(?P<suffix>\))"
)
REFERENCE_LINK_RE = re.compile(
    r"(?P<prefix>:\s*)(?P<file>(?:ch\d{2}|appendix)-[^\s#]+\.(?:html|md))"
    r"(?P<fragment>#[^\s]+)?"
)
HTML_SOURCE_LINK_RE = re.compile(
    r'(?P<prefix>href=["\'])(?P<file>(?:ch\d{2}|appendix)-[^"\'#]+'
    r'\.(?:html|md))(?P<fragment>#[^"\']+)?(?P<suffix>["\'])'
)
HEADING_RE = re.compile(r"^\s*#{1,2}\s+(.+?)\s*$")
FENCE_RE = re.compile(r"^(?P<prefix>\s*(?:>\s*)?)```(?P<language>[^\s`]*)")
FILE_WITH_SELECTOR_RE = re.compile(
    r"^(?P<file>.+?\.(?:rs|txt|toml|html|css|lock|md|json))"
    r"(?::(?P<selector>.*))?$"
)
ANCHOR_START_RE = re.compile(r"ANCHOR:\s*([A-Za-z0-9_-]+)")
ANCHOR_END_RE = re.compile(r"ANCHOR_END:\s*([A-Za-z0-9_-]+)")


@dataclass(frozen=True)
class BookEntry:
    source: str
    english_title: str
    depth: int


class LocalTranslator:
    def __init__(self, model_root: Path) -> None:
        try:
            import ctranslate2
            import sentencepiece as spm
        except ImportError as error:
            raise RuntimeError(
                "Install ctranslate2 and sentencepiece in the Python environment"
            ) from error

        self.processor = spm.SentencePieceProcessor(
            model_file=str(model_root / "sentencepiece.model")
        )
        self.translator = ctranslate2.Translator(
            str(model_root / "model"),
            device="cpu",
            inter_threads=2,
            intra_threads=4,
            compute_type="int8",
        )

    def translate_many(self, values: list[str]) -> list[str]:
        if not values:
            return []
        encoded = [self.processor.encode(value, out_type=str) for value in values]
        results = self.translator.translate_batch(
            encoded,
            beam_size=4,
            max_batch_size=32,
            batch_type="tokens",
        )
        translated: list[str] = []
        for result in results:
            text = self.processor.decode_pieces(result.hypotheses[0])
            translated.append(text.replace("▁", " ").strip())
        return translated


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--upstream", type=Path, required=True)
    parser.add_argument("--community", type=Path, required=True)
    parser.add_argument("--model-root", type=Path, required=True)
    parser.add_argument(
        "--legacy-listings",
        type=Path,
        help="Optional listings directory matching the community translation vintage",
    )
    parser.add_argument("--project", type=Path, default=Path.cwd())
    parser.add_argument("--source-commit", required=True)
    return parser.parse_args()


def parse_summary(path: Path) -> list[BookEntry]:
    entries: list[BookEntry] = []
    pattern = re.compile(
        r"^(?P<indent>\s*)(?:-\s+)?\[(?P<title>.+?)\]\((?P<source>[^)]+\.md)\)"
    )
    for line in path.read_text(encoding="utf-8").splitlines():
        match = pattern.match(line)
        if not match:
            continue
        indent = len(match.group("indent"))
        depth = 1 if indent >= 2 else 0
        entries.append(
            BookEntry(
                source=match.group("source"),
                english_title=match.group("title"),
                depth=depth,
            )
        )
    return entries


def source_slug(source: str) -> str:
    stem = Path(source).stem
    fixed = {
        "title-page": "title-page",
        "foreword": "foreword",
        "ch00-00-introduction": "introduction",
    }
    if stem in fixed:
        return fixed[stem]
    match = re.match(r"ch(?P<chapter>\d{2})-\d{2}-(?P<name>.+)", stem)
    if match:
        return f"{match.group('chapter')}-{match.group('name')}"
    return stem


def legacy_source_for(current: str) -> str | None:
    if current.startswith("ch17-"):
        return None
    if current in SPECIAL_LEGACY_FILES:
        return SPECIAL_LEGACY_FILES[current]
    match = re.match(r"ch(18|19|21)(-.+)", current)
    if match:
        return f"ch{int(match.group(1)) - 1:02d}{match.group(2)}"
    return current


def current_source_for_legacy(legacy: str, all_sources: set[str]) -> str | None:
    if legacy in all_sources:
        return legacy
    reverse_special = {value: key for key, value in SPECIAL_LEGACY_FILES.items()}
    if legacy in reverse_special:
        return reverse_special[legacy]
    match = re.match(r"ch(17|18|20)(-.+)", legacy)
    if match:
        candidate = f"ch{int(match.group(1)) + 1:02d}{match.group(2)}"
        if candidate in all_sources:
            return candidate
    return None


def remap_listing_path(relative: str) -> str:
    match = re.match(r"ch(17|18|19|20)-", relative)
    if not match:
        return relative
    old = int(match.group(1))
    new = old + 1
    relative = re.sub(rf"^ch{old}-", f"ch{new}-", relative)
    relative = re.sub(rf"listing-{old}-", f"listing-{new}-", relative)
    return relative


def select_include_lines(text: str, selector: str | None) -> str:
    lines = text.splitlines()
    if selector is None or selector == "":
        selected = lines
    elif selector.isdigit():
        index = max(int(selector) - 1, 0)
        selected = lines[index : index + 1]
    elif re.fullmatch(r"\d*:\d*", selector):
        start_text, end_text = selector.split(":", 1)
        start = max(int(start_text) - 1, 0) if start_text else 0
        end = int(end_text) if end_text else len(lines)
        selected = lines[start:end]
    else:
        selected = []
        active = False
        found = False
        for line in lines:
            start_match = ANCHOR_START_RE.search(line)
            end_match = ANCHOR_END_RE.search(line)
            if start_match and start_match.group(1) == selector:
                active = True
                found = True
                continue
            if end_match and end_match.group(1) == selector:
                active = False
                continue
            if active:
                selected.append(line)
        if not found:
            return ""

    visible: list[str] = []
    for line in selected:
        if ANCHOR_START_RE.search(line) or ANCHOR_END_RE.search(line):
            continue
        # mdBook hides Rust test scaffolding prefixed by "# ".
        if re.match(r"^\s*#\s(?!\[)", line):
            continue
        visible.append(line)
    return "\n".join(visible)


def expand_includes(
    text: str,
    listings_root: Path,
    legacy_paths: bool,
    legacy_listings_root: Path | None = None,
) -> tuple[str, list[str]]:
    missing: list[str] = []
    inside_fence = False
    output: list[str] = []

    for original_line in text.splitlines():
        fence_match = FENCE_RE.match(original_line)
        if fence_match:
            if inside_fence:
                inside_fence = False
                output.append(original_line)
            else:
                inside_fence = True
                language = fence_match.group("language").split(",", 1)[0]
                language = {
                    "": "text",
                    "should_panic": "rust",
                    "ignore": "rust",
                    "no_run": "rust",
                }.get(language, language)
                output.append(f"{fence_match.group('prefix')}```{language}")
            continue

        match = INCLUDE_RE.search(original_line)
        if not match:
            output.append(original_line)
            continue

        spec_match = FILE_WITH_SELECTOR_RE.match(match.group("spec").strip())
        if not spec_match:
            missing.append(match.group("spec"))
            output.append("// Не удалось разобрать вставку исходного кода.")
            continue

        original_relative = spec_match.group("file").replace("../listings/", "")
        relative = original_relative
        if legacy_paths:
            relative = remap_listing_path(relative)
        include_path = listings_root / relative
        selector = spec_match.group("selector")

        source_text = (
            include_path.read_text(encoding="utf-8", errors="replace")
            if include_path.exists()
            else None
        )
        replacement = (
            select_include_lines(source_text, selector)
            if source_text is not None
            else ""
        )
        if (
            not replacement
            and legacy_paths
            and legacy_listings_root is not None
        ):
            legacy_path = legacy_listings_root / original_relative
            if legacy_path.exists():
                include_path = legacy_path
                replacement = select_include_lines(
                    legacy_path.read_text(encoding="utf-8", errors="replace"),
                    selector,
                )

        if not include_path.exists():
            missing.append(relative)
            replacement = f"// Фрагмент {relative} отсутствует в текущем оригинале."
        elif not replacement:
            missing.append(f"{relative}:{selector}")
            replacement = (
                f"// Именованный фрагмент {selector} отсутствует "
                "в текущем оригинале."
            )

        before = original_line[: match.start()]
        after = original_line[match.end() :]
        replacement = f"{before}{replacement}{after}"
        if inside_fence:
            output.extend(replacement.splitlines())
        else:
            suffix = include_path.suffix.lower()
            language = {
                ".rs": "rust",
                ".toml": "toml",
                ".html": "html",
                ".css": "css",
                ".json": "json",
            }.get(suffix, "text")
            output.extend([f"```{language}", replacement, "```"])

    return "\n".join(output) + "\n", missing


def replace_listing_tags(text: str) -> str:
    opening = re.compile(r'<Listing\s+([^>]+)>')

    def opening_replacement(match: re.Match[str]) -> str:
        attributes = dict(re.findall(r'([\w-]+)="([^"]*)"', match.group(1)))
        number = attributes.get("number", "")
        filename = attributes.get("file-name", "")
        caption = attributes.get("caption", "")
        details = caption
        if filename:
            details = f"{details} (`{filename}`)" if details else f"`{filename}`"
        return f"**Listing {number}. {details}**"

    text = opening.sub(opening_replacement, text)
    return text.replace("</Listing>", "")


PROTECTED_INLINE_RE = re.compile(
    r"(`+[^`]*`+)"
    r"|(!?\[[^\]]+\]\([^)]+\))"
    r"|(!?\[[^\]]+\]\[[^\]]*\])"
    r"|(<[^>]+>)"
    r"|(https?://[^\s)>]+)"
)


def translate_markdown(text: str, translator: LocalTranslator) -> str:
    # Keep multi-line Markdown links intact before processing wrapped source lines.
    text = re.sub(
        r"!?\[[^\]]+\]\[[^\]]*\]",
        lambda match: match.group(0).replace("\n", " "),
        text,
        flags=re.DOTALL,
    )
    text = re.sub(
        r"!?\[[^\]]+\]\([^)]+\)",
        lambda match: match.group(0).replace("\n", " "),
        text,
        flags=re.DOTALL,
    )
    lines = text.splitlines()
    work: list[tuple[int, int, str]] = []
    rebuilt: list[list[str | tuple[int]]] = []
    inside_fence = False

    for line_index, line in enumerate(lines):
        if re.match(r"^\s*(?:>\s*)?```", line):
            inside_fence = not inside_fence
            rebuilt.append([line])
            continue
        if inside_fence or not line.strip():
            rebuilt.append([line])
            continue
        if re.match(r"^\s*\[[^\]]+\]:\s+", line):
            rebuilt.append([line])
            continue

        prefix_match = re.match(
            r"^(?P<prefix>\s*(?:#{1,6}\s+|>\s*|[-*+]\s+|\d+\.\s+)*)"
            r"(?P<body>.*)$",
            line,
        )
        assert prefix_match
        prefix = prefix_match.group("prefix")
        body = prefix_match.group("body")

        if "|" in body and body.strip().startswith("|"):
            parts = body.split("|")
            rebuilt_line: list[str | tuple[int]] = [prefix]
            for part_index, part in enumerate(parts):
                if part_index:
                    rebuilt_line.append("|")
                if not part.strip() or re.fullmatch(r"\s*:?-+:?\s*", part):
                    rebuilt_line.append(part)
                    continue
                leading = part[: len(part) - len(part.lstrip())]
                trailing = part[len(part.rstrip()) :]
                core = part.strip()
                token = len(work)
                work.append((line_index, token, core))
                rebuilt_line.extend([leading, (token,), trailing])
            rebuilt.append(rebuilt_line)
            continue

        rebuilt_line = [prefix]
        cursor = 0
        for protected in PROTECTED_INLINE_RE.finditer(body):
            natural = body[cursor : protected.start()]
            if natural.strip():
                leading = natural[: len(natural) - len(natural.lstrip())]
                trailing = natural[len(natural.rstrip()) :]
                token = len(work)
                work.append((line_index, token, natural.strip()))
                rebuilt_line.extend([leading, (token,), trailing])
            else:
                rebuilt_line.append(natural)
            rebuilt_line.append(protected.group(0))
            cursor = protected.end()
        natural = body[cursor:]
        if natural.strip():
            leading = natural[: len(natural) - len(natural.lstrip())]
            trailing = natural[len(natural.rstrip()) :]
            token = len(work)
            work.append((line_index, token, natural.strip()))
            rebuilt_line.extend([leading, (token,), trailing])
        else:
            rebuilt_line.append(natural)
        rebuilt.append(rebuilt_line)

    translations: dict[int, str] = {}
    batch_size = 96
    for start in range(0, len(work), batch_size):
        batch = work[start : start + batch_size]
        values = [item[2] for item in batch]
        for (_, token, _), translated in zip(batch, translator.translate_many(values)):
            translations[token] = translated
        print(
            f"  translated {min(start + batch_size, len(work))}/{len(work)} fragments",
            flush=True,
        )

    output: list[str] = []
    for pieces in rebuilt:
        output.append(
            "".join(
                translations[piece[0]] if isinstance(piece, tuple) else piece
                for piece in pieces
            )
        )
    return "\n".join(output) + "\n"


def clean_title(value: str) -> str:
    value = re.sub(r"\[(.+?)\]\([^)]+\)", r"\1", value)
    value = re.sub(r"<a\s+[^>]*></a>", "", value, flags=re.IGNORECASE)
    value = value.replace("`", "").replace("*", "").strip()
    return value


def extract_title(text: str, fallback: str) -> tuple[str, str]:
    lines = text.splitlines()
    for index, line in enumerate(lines):
        match = HEADING_RE.match(line)
        if match:
            title = clean_title(match.group(1))
            del lines[index]
            return title or fallback, "\n".join(lines).lstrip() + "\n"
    return clean_title(fallback), text


def rewrite_links(
    text: str,
    legacy_to_current: dict[str, str],
    slug_by_source: dict[str, str],
) -> str:
    def target(file_value: str, fragment: str | None) -> str | None:
        markdown_name = re.sub(r"\.html$", ".md", file_value)
        current = legacy_to_current.get(markdown_name, markdown_name)
        slug = slug_by_source.get(current)
        if not slug:
            return None
        return f"/RustTranslate/book/{slug}/{fragment or ''}"

    def inline_replacement(match: re.Match[str]) -> str:
        href = target(match.group("file"), match.group("fragment"))
        if not href:
            return match.group(0)
        return f"{match.group('prefix')}{href}{match.group('suffix')}"

    def reference_replacement(match: re.Match[str]) -> str:
        href = target(match.group("file"), match.group("fragment"))
        if not href:
            return match.group(0)
        return f"{match.group('prefix')}{href}"

    text = SOURCE_LINK_RE.sub(inline_replacement, text)
    text = REFERENCE_LINK_RE.sub(reference_replacement, text)
    text = HTML_SOURCE_LINK_RE.sub(inline_replacement, text)
    external_roots = {
        "../std/": "https://doc.rust-lang.org/std/",
        "../reference/": "https://doc.rust-lang.org/reference/",
        "../nomicon/": "https://doc.rust-lang.org/nomicon/",
        "../edition-guide/": "https://doc.rust-lang.org/edition-guide/",
        "../cargo/": "https://doc.rust-lang.org/cargo/",
        "../rust-by-example/": "https://doc.rust-lang.org/rust-by-example/",
    }
    for relative_root, absolute_root in external_roots.items():
        text = text.replace(relative_root, absolute_root)
    text = re.sub(
        r"(?P<prefix>\]\()img/",
        r"\g<prefix>/RustTranslate/book-assets/img/",
        text,
    )
    text = re.sub(
        r'(?P<prefix>src=")img/',
        r"\g<prefix>/RustTranslate/book-assets/img/",
        text,
    )
    return text


def mdbook_anchor(value: str) -> str:
    value = re.sub(r"<[^>]+>", "", value)
    value = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", value)
    value = value.replace("`", "").replace("*", "")
    value = value.strip().lower().replace(" ", "-")
    return re.sub(r"[^a-z0-9_-]", "", value)


def markdown_heading_anchor(value: str) -> str:
    value = re.sub(r"<[^>]+>", "", value)
    value = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", value)
    value = value.replace("`", "").replace("*", "").strip().lower()
    value = re.sub(r"\s+", "-", value)
    return re.sub(r"[^\w\u0400-\u04ff-]", "", value)


def add_referenced_compatibility_anchors(
    docs_dir: Path,
    slug_by_source: dict[str, str],
) -> None:
    slug_to_path = {
        slug: docs_dir / f"{slug}.md" for slug in slug_by_source.values()
    }
    references: dict[Path, set[str]] = {}

    for page in slug_to_path.values():
        text = page.read_text(encoding="utf-8")
        text = re.sub(
            r'^<a id="[^"]+" class="compat-anchor"></a>\n?',
            "",
            text,
            flags=re.MULTILINE,
        )
        page.write_text(text, encoding="utf-8")
        current_slug = page.stem
        for match in re.finditer(
            r"/RustTranslate/book/(?P<slug>[^/#]+)/#(?P<fragment>[^)\"'\s]+)",
            text,
        ):
            target = slug_to_path.get(match.group("slug"))
            if target:
                references.setdefault(target, set()).add(
                    unquote(match.group("fragment"))
                )
        for match in re.finditer(
            r"(?:href=[\"']|\]\()#(?P<fragment>[^)\"'\s]+)",
            text,
        ):
            target = slug_to_path.get(current_slug)
            if target:
                references.setdefault(target, set()).add(
                    unquote(match.group("fragment"))
                )

    for page, referenced_ids in references.items():
        text = page.read_text(encoding="utf-8")
        known_ids = set(
            re.findall(r'<a\s+(?:id|name)="([^"]+)"', text, re.IGNORECASE)
        )
        known_ids.update(
            markdown_heading_anchor(match.group(1))
            for match in re.finditer(
                r"^#{2,6}\s+(.+?)\s*$",
                text,
                re.MULTILINE,
            )
        )
        missing = sorted(referenced_ids - known_ids)
        if not missing:
            continue
        frontmatter_end = text.find("\n---", 4)
        split_at = frontmatter_end + len("\n---")
        anchors = "\n".join(
            f'<a id="{anchor}" class="compat-anchor"></a>' for anchor in missing
        )
        page.write_text(
            f"{text[:split_at]}\n\n{anchors}\n\n{text[split_at:].lstrip()}",
            encoding="utf-8",
        )


def add_source_anchors(text: str, official_text: str) -> str:
    text = re.sub(
        r'^<a id="[^"]+" class="source-anchor"></a>\n?',
        "",
        text,
        flags=re.MULTILINE,
    )
    official_headings = [
        match.group(1)
        for match in re.finditer(r"^#{2,6}\s+(.+?)\s*$", official_text, re.MULTILINE)
    ]
    aliases = [mdbook_anchor(heading) for heading in official_headings]
    aliases = [alias for alias in aliases if alias]
    if not aliases:
        return text

    lines = text.splitlines()
    translated_heading_indexes = [
        index
        for index, line in enumerate(lines)
        if re.match(r"^#{2,6}\s+", line)
    ]
    source_has_h1 = re.search(r"^#\s+", official_text, re.MULTILINE) is not None
    if source_has_h1:
        page_aliases = aliases
        insertions: dict[int, list[str]] = {}
    else:
        page_aliases = aliases[1:]
        insertions = {0: [aliases[0]]}

    for alias, line_index in zip(page_aliases, translated_heading_indexes):
        insertions.setdefault(line_index, []).append(alias)

    output: list[str] = []
    for index, line in enumerate(lines):
        for alias in insertions.get(index, []):
            output.extend([f'<a id="{alias}" class="source-anchor"></a>', ""])
        output.append(line)
    return "\n".join(output).rstrip() + "\n"


def yaml_string(value: str) -> str:
    return json.dumps(value, ensure_ascii=False)


def page_frontmatter(
    title: str,
    source: str,
    source_commit: str,
    machine: bool,
) -> str:
    description = f"Черновой русский перевод раздела «{title}» официальной книги по Rust."
    draft_kind = "машинный перевод" if machine else "перевод сообщества"
    return f"""---
title: {yaml_string(title)}
description: {yaml_string(description)}
sourceFile: {source}
sourceCommit: {source_commit}
reviewStatus: draft
lastUpdated: 2026-07-30
sidebar:
  badge:
    text: черновик
    variant: caution
---

<div class="translation-meta">
  <span>Оригинал: <code>{source_commit[:7]}</code></span>
  <span>Статус: черновик · {draft_kind}</span>
</div>

:::caution[Требуется редакторская сверка]
Раздел опубликован полностью, но ещё не прошёл построчную техническую проверку
против актуального английского оригинала. Код и команды не переводились.
:::

"""


def normalize_markdown(text: str) -> str:
    text = text.replace("<!-- ignore -->", "")
    text = re.sub(r"\n{4,}", "\n\n\n", text)
    # mdBook-only code fence flags are not Shiki language identifiers.
    text = re.sub(
        r"^(?P<prefix>\s*(?:>\s*)?)```"
        r"(?P<language>rust|text|console|toml|html|css|json),[^\n]*$",
        r"\g<prefix>```\g<language>",
        text,
        flags=re.MULTILINE,
    )
    text = re.sub(r"^\*\*\s+", "**", text, flags=re.MULTILINE)
    return text


def polish_machine_translation(text: str) -> str:
    replacements = [
        (r"\bRust's\b", "Rust"),
        (r"\bРжавчин(?:а|ы|е|у|ой|ою)\b", "Rust"),
        (r"\bРжав(?:ый|ого|ому|ым|ом|ая|ую)\b", "Rust"),
        (r"\bРуст(?:а|у|ом|е)?\b", "Rust"),
        (r"\bРаст(?:а|у|ом|е)?\b", "Rust"),
        (r"\bбудущее\b", "фьючерс"),
        (r"\bбудущего\b", "фьючерса"),
        (r"\bбудущему\b", "фьючерсу"),
        (r"\bбудущем\b", "фьючерсе"),
        (r"\bбудущие\b", "фьючерсы"),
        (r"\bбудущих\b", "фьючерсов"),
        (r"\bбудущими\b", "фьючерсами"),
        (r"\bчерта\b", "типаж"),
        (r"\bчерты\b", "типажи"),
        (r"\bчерту\b", "типаж"),
        (r"\bпетли\b", "циклы"),
        (r"\bпетлю\b", "цикл"),
        (r"\bценность\b", "значение"),
        (r"\bценности\b", "значения"),
    ]
    for pattern, replacement in replacements:
        text = re.sub(pattern, replacement, text, flags=re.IGNORECASE)
    text = re.sub(
        r"(`[^`]+`)\s+(?:ящик|коробка|клетка)\b",
        r"\1 крейт",
        text,
        flags=re.IGNORECASE,
    )
    text = re.sub(
        r"\b(?:ящик|коробка|клетка)\s+(`[^`]+`)",
        r"крейт \1",
        text,
        flags=re.IGNORECASE,
    )
    text = re.sub(r"^\*\*Список\s+", "**Листинг ", text, flags=re.MULTILINE)
    text = re.sub(r"(?<=[.!?])(?=[А-ЯA-Z])", " ", text)
    return text


def navigation_label(source: str, title: str, is_root: bool) -> str:
    title = re.sub(r"^\d+(?:\.\d+)?\.\s*", "", title)
    chapter_match = re.match(r"ch(\d{2})-(\d{2})-", source)
    if chapter_match:
        chapter = int(chapter_match.group(1))
        section = int(chapter_match.group(2))
        if is_root:
            return f"{chapter}. {title}"
        return f"{chapter}.{section}. {title}"
    return title


def write_navigation(
    path: Path,
    entries: list[BookEntry],
    titles: dict[str, str],
    slug_by_source: dict[str, str],
) -> None:
    preface: list[dict[str, str]] = []
    groups: list[dict[str, object]] = []
    active_group: dict[str, object] | None = None

    for entry in entries:
        title = titles.get(entry.source, entry.english_title)
        slug = f"book/{slug_by_source[entry.source]}"
        if entry.source in {"title-page.md", "foreword.md", "ch00-00-introduction.md"}:
            preface.append({"label": title, "slug": slug})
            continue
        if entry.depth == 0:
            active_group = {
                "label": navigation_label(entry.source, title, True),
                "items": [{"label": "Обзор раздела", "slug": slug}],
            }
            groups.append(active_group)
            continue
        if active_group is not None:
            active_group["items"].append(
                {
                    "label": navigation_label(entry.source, title, False),
                    "slug": slug,
                }
            )

    sidebar = [
        {"label": "О книге", "items": preface},
        *groups,
    ]
    page_slugs = [f"book/{slug_by_source[entry.source]}/" for entry in entries]
    content = (
        "// Generated by scripts/import-full-book.py.\n"
        f"export const bookSidebar = {json.dumps(sidebar, ensure_ascii=False, indent=2)};\n\n"
        f"export const bookPageSlugs = {json.dumps(page_slugs, ensure_ascii=False, indent=2)};\n"
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def read_existing_title(path: Path) -> str:
    text = path.read_text(encoding="utf-8")
    match = re.search(r'^title:\s*(?:"([^"]+)"|(.+))$', text, re.MULTILINE)
    if not match:
        return path.stem
    return (match.group(1) or match.group(2)).strip()


def copy_images(upstream: Path, community: Path, destination: Path) -> None:
    destination.mkdir(parents=True, exist_ok=True)
    for source_dir in [community / "rustbook-ru/src/img", upstream / "src/img"]:
        if not source_dir.exists():
            continue
        for source in source_dir.rglob("*"):
            if source.is_file():
                relative = source.relative_to(source_dir)
                target = destination / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(source, target)


def main() -> int:
    args = parse_args()
    upstream = args.upstream.resolve()
    community = args.community.resolve()
    project = args.project.resolve()
    docs_dir = project / "src/content/docs/book"
    listings_root = upstream / "listings"
    legacy_listings_root = (
        args.legacy_listings.resolve() if args.legacy_listings else None
    )
    community_src = community / "rustbook-ru/src"
    entries = parse_summary(upstream / "src/SUMMARY.md")
    all_sources = {entry.source for entry in entries}
    slug_by_source = {source: source_slug(source) for source in all_sources}
    legacy_to_current = {
        legacy: current
        for current in all_sources
        if (legacy := legacy_source_for(current)) is not None
    }
    # Also handle legacy HTML link names.
    for legacy in list(legacy_to_current):
        legacy_to_current[legacy.replace(".md", ".html")] = legacy_to_current[legacy]

    docs_dir.mkdir(parents=True, exist_ok=True)
    translator = LocalTranslator(args.model_root.resolve())
    titles: dict[str, str] = {}
    warnings: dict[str, list[str]] = {}

    for entry in entries:
        source = entry.source
        output_path = docs_dir / f"{slug_by_source[source]}.md"
        if source in REVIEWED_SOURCES:
            titles[source] = read_existing_title(output_path)
            existing = output_path.read_text(encoding="utf-8")
            official = (upstream / "src" / source).read_text(encoding="utf-8")
            frontmatter_end = existing.find("\n---", 4)
            if frontmatter_end != -1:
                split_at = frontmatter_end + len("\n---")
                frontmatter = existing[:split_at]
                body = existing[split_at:].lstrip("\n")
                output_path.write_text(
                    f"{frontmatter}\n\n{add_source_anchors(body, official)}",
                    encoding="utf-8",
                )
            print(f"reviewed {source}", flush=True)
            continue

        machine = source.startswith("ch17-")
        if machine:
            raw = (upstream / "src" / source).read_text(encoding="utf-8")
            raw = re.sub(r"<!--.*?-->", "", raw, flags=re.DOTALL)
            raw = replace_listing_tags(raw)
            raw, missing = expand_includes(raw, listings_root, legacy_paths=False)
            print(f"translating {source}", flush=True)
            raw = translate_markdown(raw, translator)
            raw = polish_machine_translation(raw)
        else:
            legacy_source = legacy_source_for(source)
            if legacy_source is None:
                raise RuntimeError(f"No source strategy for {source}")
            source_path = community_src / legacy_source
            if not source_path.exists():
                raise FileNotFoundError(source_path)
            raw = source_path.read_text(encoding="utf-8")
            raw, missing = expand_includes(
                raw,
                listings_root,
                legacy_paths=True,
                legacy_listings_root=legacy_listings_root,
            )
            print(f"imported {source} <- {legacy_source}", flush=True)

        if missing:
            warnings[source] = sorted(set(missing))
        title, body = extract_title(raw, entry.english_title)
        title = APPENDIX_TITLES_RU.get(source, title)
        body = rewrite_links(body, legacy_to_current, slug_by_source)
        body = normalize_markdown(body)
        body = add_source_anchors(
            body,
            (upstream / "src" / source).read_text(encoding="utf-8"),
        )
        output_path.write_text(
            page_frontmatter(title, source, args.source_commit, machine) + body,
            encoding="utf-8",
        )
        titles[source] = title

    add_referenced_compatibility_anchors(docs_dir, slug_by_source)
    write_navigation(
        project / "src/data/book-navigation.mjs",
        entries,
        titles,
        slug_by_source,
    )
    copy_images(
        upstream,
        community,
        project / "public/book-assets/img",
    )

    manifest_pages: dict[str, dict[str, str]] = {}
    for entry in entries:
        source_bytes = (upstream / "src" / entry.source).read_bytes()
        output = f"src/content/docs/book/{slug_by_source[entry.source]}.md"
        manifest_pages[output] = {
            "source": entry.source,
            "sha256": hashlib.sha256(source_bytes).hexdigest(),
            "status": "reviewed" if entry.source in REVIEWED_SOURCES else "draft",
        }
    manifest = {
        "upstream": "https://github.com/rust-lang/book",
        "sourceCommit": args.source_commit,
        "checkedAt": "2026-07-31",
        "pages": manifest_pages,
    }
    (project / "translation-manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    (project / "import-warnings.json").write_text(
        json.dumps(warnings, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    print(
        f"Generated {len(entries)} pages "
        f"({len(REVIEWED_SOURCES)} reviewed, {len(entries) - len(REVIEWED_SOURCES)} drafts).",
        flush=True,
    )
    print(f"Include warnings: {sum(map(len, warnings.values()))}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
