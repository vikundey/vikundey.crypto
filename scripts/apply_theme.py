
from pathlib import Path
import argparse
import re

ROOT = Path(__file__).resolve().parents[1]

CSS = '<link rel="stylesheet" href="/assets/theme.css">'
JS = '<script src="/assets/theme.js"></script>'


def apply_theme(file, write=False):
    html = file.read_bytes().decode("utf-8")
    updated = html

    head = re.search(r"</head\s*>", updated, re.I)

    if not head:
        print(f"SKIP: {file.relative_to(ROOT)}")
        return

    tags = []

    if "/assets/theme.css" not in updated:
        tags.append(CSS)

    if "/assets/theme.js" not in updated:
        tags.append(JS)

    if not tags:
        print(f"ALREADY: {file.relative_to(ROOT)}")
        return

    newline = "\r\n" if "\r\n" in html else "\n"

    updated = (
        updated[:head.start()]
        + newline.join(tags)
        + newline
        + updated[head.start():]
    )

    if write:
        file.write_bytes(updated.encode("utf-8"))
        print(f"UPDATED: {file.relative_to(ROOT)}")
    else:
        print(f"PREVIEW: {file.relative_to(ROOT)}")


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--apply",
        action="store_true"
    )

    parser.add_argument(
        "--all",
        action="store_true"
    )

    args = parser.parse_args()

    if args.all:
        files = sorted(ROOT.rglob("*.html"))
    else:
        files = [ROOT / "index.html"]

    for file in files:
        if not file.is_file():
            continue

        if any(
            part.startswith(".")
            for part in file.relative_to(ROOT).parts
        ):
            continue

        apply_theme(file, write=args.apply)

    print("\nVikundey Adaptive Theme System")


if __name__ == "__main__":
    main()
