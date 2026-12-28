"""Regenerate tests/golden/ from the Python reference (impl/python/wf.py)."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "impl" / "python"))

from wf import count_tokens, format_rows  # noqa: E402

DATASETS = {
    "data/moby.txt": "tests/golden/moby.full.txt",
    "data/quijote.txt": "tests/golden/quijote.full.txt",
}


def main() -> None:
    for source, target in DATASETS.items():
        text = (ROOT / source).read_bytes().decode("utf-8")
        output = format_rows(count_tokens(text), top=0)
        (ROOT / target).write_bytes(output)
        rows = len(output.splitlines())
        print(f"{target}: {rows} rows")


if __name__ == "__main__":
    main()
