#!/usr/bin/env python3
"""bulk-rename: rename many files at once, safely.

Shows a preview first. Nothing changes until you add --apply.

Examples:
    python bulk_rename.py ./photos --pattern "holiday_{n:03}{ext}"
    python bulk_rename.py ./scans --replace " " "_" --lower --apply
    python bulk_rename.py ./invoices --pattern "{date}_{stem}{ext}" --only .pdf --apply
"""
from __future__ import annotations

import argparse
import sys
from datetime import datetime
from pathlib import Path


def plan_renames(
    folder: Path,
    pattern: str | None = None,
    replace: tuple[str, str] | None = None,
    lower: bool = False,
    only: list[str] | None = None,
    start: int = 1,
) -> list[tuple[Path, Path]]:
    """Work out old -> new names without touching anything."""
    exts = {e.lower() if e.startswith(".") else f".{e.lower()}" for e in only or []}
    files = sorted(
        (p for p in folder.iterdir() if p.is_file() and (not exts or p.suffix.lower() in exts)),
        key=lambda p: p.name.lower(),
    )

    plan = []
    for n, path in enumerate(files, start=start):
        stem, ext = path.stem, path.suffix
        if replace:
            stem = stem.replace(*replace)
        if pattern:
            date = datetime.fromtimestamp(path.stat().st_mtime).strftime("%Y-%m-%d")
            name = pattern.format(n=n, stem=stem, ext=ext, date=date)
        else:
            name = stem + ext
        if lower:
            name = name.lower()
        if name != path.name:
            plan.append((path, path.with_name(name)))

    targets = [new.name.lower() for _, new in plan]
    if len(targets) != len(set(targets)):
        raise ValueError("Two files would get the same name. Add {n} to the pattern.")
    renamed = {old for old, _ in plan}
    for _, new in plan:
        if new.exists() and new not in renamed:
            raise ValueError(f"'{new.name}' already exists and would be overwritten.")
    return plan


def apply_renames(plan: list[tuple[Path, Path]]) -> None:
    # Two steps via temporary names, so swaps like a->b, b->a work too
    temp = []
    for i, (old, new) in enumerate(plan):
        tmp = old.with_name(f".bulk_rename_tmp_{i}{old.suffix}")
        old.rename(tmp)
        temp.append((tmp, new))
    for tmp, new in temp:
        tmp.rename(new)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Rename many files at once (preview first).")
    parser.add_argument("folder", type=Path)
    parser.add_argument("--pattern", help="new name, e.g. 'img_{n:03}{ext}'. Fields: {n} {stem} {ext} {date}")
    parser.add_argument("--replace", nargs=2, metavar=("OLD", "NEW"), help="replace text in the file name")
    parser.add_argument("--lower", action="store_true", help="make names lowercase")
    parser.add_argument("--only", nargs="+", metavar="EXT", help="only these extensions, e.g. .jpg .png")
    parser.add_argument("--start", type=int, default=1, help="first number for {n} (default 1)")
    parser.add_argument("--apply", action="store_true", help="actually rename (default is preview only)")
    args = parser.parse_args(argv)

    if not args.folder.is_dir():
        print(f"Not a folder: {args.folder}", file=sys.stderr)
        return 1
    try:
        plan = plan_renames(args.folder, args.pattern, tuple(args.replace) if args.replace else None,
                            args.lower, args.only, args.start)
    except (ValueError, KeyError) as err:
        print(f"Error: {err}", file=sys.stderr)
        return 1

    if not plan:
        print("Nothing to rename.")
        return 0
    for old, new in plan:
        print(f"{old.name}  ->  {new.name}")
    if args.apply:
        apply_renames(plan)
        print(f"\nRenamed {len(plan)} files.")
    else:
        print(f"\nPreview only: {len(plan)} files. Add --apply to rename.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
