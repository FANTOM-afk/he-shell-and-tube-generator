"""Prepare native Streamlit Markdown/KaTeX without changing stored agent replies."""

from __future__ import annotations

import re


_CODE_START = re.compile(r"(?m)^[ \t]{0,3}(?P<fence>`{3,}|~{3,})[^\n]*(?:\n|$)|(?P<ticks>`+)")
_MATH = re.compile(
    r"(?P<display>(?<!\\)\$\$[\s\S]*?(?<!\\)\$\$)"
    r"|(?P<brackets>(?<!\\)\\\[[\s\S]*?(?<!\\)\\\])"
    r"|(?P<parens>(?<!\\)\\\([\s\S]*?(?<!\\)\\\))"
    r"|(?P<inline>(?<![\\$])\$(?!\$)[^\n$]+?(?<!\\)\$(?!\$))"
)
_INLINE = re.compile(
    r"!?\[[^\]\n]*\]\([^\n]*?\)"
    r"|\*\*[^\n]+?\*\*|__[^\n]+?__|~~[^\n]+?~~"
    r"|(?<!\w)\*[^*\n]+?\*(?!\w)|(?<!\w)_[^_\n]+?_(?!\w)"
)
_STRUCTURED_LINE = re.compile(r"(?m)^[ \t]*(?:#{1,6}\s|[-+*]\s|\d+[.)]\s|>\s?)[^\n]*(?:\n|$)")


def code_spans(text):
    """Protect fenced and inline code, including an unfinished trailing fence."""
    position = 0
    while match := _CODE_START.search(text, position):
        marker = match.group("fence") or match.group("ticks")
        if match.group("fence"):
            close = re.compile(r"(?m)^[ \t]{0,3}" + re.escape(marker[0]) + "{" + str(len(marker)) + r",}[ \t]*(?:\n|$)").search(text, match.end())
            end = close.end() if close else len(text)
        else:
            close = re.compile(r"(?<!`)" + re.escape(marker) + r"(?!`)").search(text, match.end())
            if not close:
                position = match.end()
                continue
            end = close.end()
        yield match.start(), end
        position = end


def _outside_code(text, transform):
    pieces, position = [], 0
    for start, end in code_spans(text):
        pieces.extend((transform(text[position:start]), text[start:end]))
        position = end
    pieces.append(transform(text[position:]))
    return "".join(pieces)


def _normalize_math(text):
    def replace(match):
        if match.lastgroup == "inline":
            return match[0]
        body = match[0][2:-2].strip()
        if match.lastgroup == "parens":
            return "$" + body + "$"
        # remark-math needs display delimiters on their own lines.
        before, after = text[:match.start()], text[match.end():]
        left = "\n" * max(0, 2 - (len(before) - len(before.rstrip("\n")))) if before else ""
        right = "\n" * max(0, 2 - (len(after) - len(after.lstrip("\n")))) if after else ""
        return left + "$$\n" + body + "\n$$" + right
    return _MATH.sub(replace, text)


def prepare_markdown(text):
    r"""Support $...$, $$...$$, \(...\), and \[...\]; leave code literal."""
    return _outside_code(text, _normalize_math)


def prose_for_direction(text):
    """Only prose should determine the surrounding Persian/English direction."""
    pieces, position = [], 0
    for start, end in code_spans(text):
        pieces.extend((text[position:start], " "))
        position = end
    pieces.append(text[position:])
    return _MATH.sub(" ", "".join(pieces))


def _table_spans(text):
    lines = text.splitlines(keepends=True)
    offsets, offset = [], 0
    for line in lines:
        offsets.append(offset)
        offset += len(line)
    index = 0
    while index + 1 < len(lines):
        cells = lines[index + 1].strip().strip("|").split("|")
        rule = len(cells) >= 2 and all(re.fullmatch(r"\s*:?-{3,}:?\s*", cell) for cell in cells)
        if "|" not in lines[index] or not rule:
            index += 1
            continue
        end = index + 2
        while end < len(lines) and lines[end].strip() and "|" in lines[end]:
            end += 1
        yield offsets[index], offsets[end] if end < len(lines) else len(text)
        index = end


def markdown_segments(text):
    """Reveal prose in words, but formulas, code, table rows and markup atomically."""
    spans = list(code_spans(text)) + list(_table_spans(text))
    spans.extend((match.start(), match.end()) for pattern in (_MATH, _INLINE, _STRUCTURED_LINE) for match in pattern.finditer(text))
    merged = []
    for start, end in sorted(spans):
        if merged and start < merged[-1][1]:
            merged[-1] = (merged[-1][0], max(end, merged[-1][1]))
        else:
            merged.append((start, end))
    size = max(6, (len(text) + 119) // 120)

    def words(prose):
        buffer = ""
        for word in re.findall(r"\S+\s*|\s+", prose):
            buffer += word
            if len(buffer) >= size:
                yield buffer
                buffer = ""
        if buffer:
            yield buffer

    position = 0
    for start, end in merged:
        yield from words(text[position:start])
        yield text[start:end]
        position = end
    yield from words(text[position:])
