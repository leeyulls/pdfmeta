#!/usr/bin/env python3
"""pdfmeta - Zero-dependency PDF metadata & page-count inspector (<80 lines)."""
from __future__ import annotations
import argparse, re, sys
from pathlib import Path

def inspect_pdf(path: Path) -> dict[str, object]:
    data = path.read_bytes()
    pages = len(re.findall(rb"/Type\s*/Page\b(?!s)", data))
    found: dict[str, str] = {}
    for key in (b"Author", b"Creator", b"Producer", b"Title", b"CreationDate"):
        m = re.search(rb"/" + key + rb"\s*\(([^)]{1,120})\)", data)
        if m:
            found[key.decode()] = m.group(1).decode("latin1", errors="replace")
    return {"file": path.name, "size_kb": round(len(data) / 1024, 1), "pages_est": pages, "metadata_leaks": found}

def main() -> int:
    p = argparse.ArgumentParser(description="Check PDF files for hidden author/software metadata leaks")
    p.add_argument("files", nargs="+", help="PDF file path(s)")
    args = p.parse_args()
    for f in args.files:
        path = Path(f)
        if not path.is_file():
            print(f"[SKIP] Not found: {f}", file=sys.stderr)
            continue
        info = inspect_pdf(path)
        leaks = ", ".join(f"{k}={v}" for k, v in info["metadata_leaks"].items()) or "None detected"
        print(f"{info['file']} ({info['size_kb']} KB, ~{info['pages_est']} pages) | Metadata: {leaks}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
