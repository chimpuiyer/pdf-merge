#!/usr/bin/env python3
"""Merge, split, rotate, and extract pages from PDFs. Requires pypdf."""

import argparse
import sys
from pathlib import Path

try:
    from pypdf import PdfReader, PdfWriter
except ImportError:
    print("error: pypdf required — run: pip install pypdf", file=sys.stderr)
    raise SystemExit(1)


def parse_ranges(spec: str, last_page: int) -> list[int]:
    """'1-3,7,10-' -> [0,1,2,6,9...last-1] (0-based)."""
    pages: list[int] = []
    for part in spec.split(","):
        part = part.strip()
        if "-" in part:
            lo, _, hi = part.partition("-")
            start = int(lo) - 1 if lo.strip() else 0
            end = int(hi) - 1 if hi.strip() else last_page - 1
        elif part:
            start = end = int(part) - 1
        else:
            continue
        if not (0 <= start <= end < last_page):
            raise ValueError(f"range '{part}' outside 1..{last_page}")
        pages.extend(range(start, end + 1))
    if not pages:
        raise ValueError("no valid pages in selection")
    return pages


def cmd_merge(args) -> int:
    writer = PdfWriter()
    for pdf_path in args.inputs:
        reader = PdfReader(pdf_path)
        for page in reader.pages:
            writer.add_page(page)
        print(f"+ {pdf_path} ({len(reader.pages)} pages)")
    with args.output.open("wb") as fh:
        writer.write(fh)
    print(f"wrote {args.output} ({len(writer.pages)} pages)")
    return 0


def cmd_split(args) -> int:
    reader = PdfReader(args.input)
    n = len(reader.pages)
    stem = args.input.stem
    out_dir = args.out_dir or args.input.parent
    out_dir.mkdir(parents=True, exist_ok=True)
    ranges = parse_ranges(args.pages, n) if args.pages != "all" else list(range(n))

    current: list[int] = []
    parts = 0
    flush = lambda group: _write_part(reader, group, Path(f"{out_dir}/{stem}_part{parts + 1}.pdf"))
    for page_idx in ranges:
        current.append(page_idx)
        if len(current) == args.every:
            parts += 1
            flush(current)
            current = []
    if current:
        parts += 1
        flush(current)
    print(f"split into {parts} files in {out_dir}")
    return 0


def _write_part(reader, indices, out_path):
    writer = PdfWriter()
    for i in indices:
        writer.add_page(reader.pages[i])
    with out_path.open("wb") as fh:
        writer.write(fh)


def cmd_extract(args) -> int:
    reader = PdfReader(args.input)
    writer = PdfWriter()
    for i in parse_ranges(args.pages, len(reader.pages)):
        writer.add_page(reader.pages[i])
    with args.output.open("wb") as fh:
        writer.write(fh)
    print(f"extracted {len(writer.pages)} pages -> {args.output}")
    return 0


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="PDF merge/split/extract toolkit.")
    sub = p.add_subparsers(dest="cmd", required=True)

    m = sub.add_parser("merge")
    m.add_argument("inputs", nargs="+", type=Path)
    m.add_argument("-o", "--output", type=Path, default=Path("merged.pdf"))

    s = sub.add_parser("split")
    s.add_argument("input", type=Path)
    s.add_argument("--pages", default="all", help="e.g. '1-5,8,11-'")
    s.add_argument("--every", type=int, default=1, help="pages per output file")
    s.add_argument("--out-dir", type=Path)

    x = sub.add_parser("extract")
    x.add_argument("input", type=Path)
    x.add_argument("--pages", required=True, help="e.g. '1-3,7'")
    x.add_argument("-o", "--output", type=Path, default=Path("extracted.pdf"))

    args = p.parse_args(argv)
    handlers = {"merge": cmd_merge, "split": cmd_split, "extract": cmd_extract}
    try:
        return handlers[args.cmd](args)
    except (ValueError, FileNotFoundError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
