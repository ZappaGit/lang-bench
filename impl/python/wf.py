"""Reference implementation of SPEC.md (word frequency).

Also the source of truth for tests/golden/: see scripts/make_golden.py.
"""

import re
import sys
from collections import Counter

DEFAULT_TOP = 20

# Token characters per SPEC.md: ASCII alphanumerics plus U+00C0–U+00FF except × (D7) and ÷ (F7).
TOKEN_RE = re.compile(
    "[0-9A-Za-z\u00c0-\u00d6\u00d8-\u00f6\u00f8-\u00ff]+"
)


def tokenize(text: str) -> list[str]:
    """Split text into tokens (not yet lowercased)."""
    return TOKEN_RE.findall(text)


def count_tokens(text: str) -> list[tuple[str, int]]:
    """Return (token, count) pairs sorted by count descending, then token ascending.

    str.lower() matches the SPEC.md mapping on these characters: every token character
    is ASCII or in U+00C0–U+00FE (excluding D7/F7), and Python lowercases exactly
    those by +0x20 within that range.
    """
    counts = Counter(token.lower() for token in tokenize(text))
    return sorted(counts.items(), key=lambda item: (-item[1], item[0]))


def format_rows(rows: list[tuple[str, int]], top: int) -> bytes:
    """Render rows as 'count<TAB>token<LF>' bytes. top == 0 means all rows."""
    selected = rows if top == 0 else rows[:top]
    return "".join(f"{count}\t{token}\n" for token, count in selected).encode("utf-8")


def _usage() -> int:
    sys.stderr.write("usage: wf.py FILE [N]\n")
    return 2


def _parse_top(raw: str) -> int | None:
    if not raw.isdigit():
        return None
    return int(raw)


def main(argv: list[str]) -> int:
    if len(argv) not in (2, 3):
        return _usage()

    path = argv[1]
    top = DEFAULT_TOP
    if len(argv) == 3:
        parsed = _parse_top(argv[2])
        if parsed is None:
            return _usage()
        top = parsed

    try:
        with open(path, "rb") as handle:
            text = handle.read().decode("utf-8")
    except OSError:
        sys.stderr.write(f"error: cannot open {path}\n")
        return 1

    sys.stdout.buffer.write(format_rows(count_tokens(text), top))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
