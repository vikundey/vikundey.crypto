
from pathlib import Path
import argparse
import re

ROOT = Path(__file__).resolve().parents[1]

CSS_PATH = "/assets/theme.css"
JS_PATH = "/assets/theme.js"

DEFAULT_VERSION = "1.2"

CSS_PATTERN = re.compile(
    r'(<link\b[^>]*?\bhref\s*=\s*)(["\'])'
    r'/assets/theme\.css(?:\?[^"\']*)?\2',
    re.IGNORECASE
)


def apply_theme(file, version, write=False):

    html = file.read_bytes().decode("utf-8")
    updated = html

    newline = "\r\n" if "\r\n" in html else "\n"

    css_url = f"{CSS_PATH}?v={version}"

    css_tag = (
        f'<link rel="stylesheet" href="{css_url}">'
    )

    js_tag = (
        f'<script src="{JS_PATH}"></script>'
    )

    if not re.search(r"</head\s*>", html, re.I):
        print(f"SKIP: {file.relative_to(ROOT)}")
        return

    # Update existing CSS version

    if CSS_PATTERN.search(updated):

        updated = CSS_PATTERN.sub(
            lambda m: (
                f"{m.group(1)}"
                f"{m.group(2)}"
                f"{css_url}"
                f"{m.group(2)}"
            ),
            updated
        )

    # Connect theme files if missing

    tags = []

    if not CSS_PATTERN.search(updated):
        tags.append(css_tag)

    if JS_PATH not in updated:
        tags.append(js_tag)

    if tags:

        head = re.search(
            r"</head\s*>",
            updated,
            re.I
        )

        updated = (
            updated[:head.start()]
            + newline
            + newline.join(tags)
            + newline
            + updated[head.start():]
        )

    # Avoid unnecessary changes

    if updated == html:
        print(f"ALREADY: {file.relative_to(ROOT)}")
        return

    # Apply or preview

    if write:

        file.write_bytes(
            updated.encode("utf-8")
        )

        print(
            f"UPDATED: {file.relative_to(ROOT)}"
            f" -> v{version}"
        )

    else:

        print(
            f"PREVIEW: {file.relative_to(ROOT)}"
            f" -> v{version}"
        )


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

    parser.add_argument(
        "--version",
        default=DEFAULT_VERSION
    )

    args = parser.parse_args()

    if not re.fullmatch(
        r"\d+(?:\.\d+)*",
        args.version
    ):
        parser.error("Invalid theme version")

    if args.all:
        files = sorted(ROOT.rglob("*.html"))
    else:
        files = [ROOT / "index.html"]

    print("=" * 50)
    print("Vikundey Adaptive Theme System")
    print(f"CSS Version: {args.version}")
    print(
        f"Mode: {'APPLY' if args.apply else 'PREVIEW'}"
    )
    print("=" * 50)

    for file in files:

        if not file.is_file():
            continue

        if any(
            part.startswith(".")
            for part in file.relative_to(ROOT).parts
        ):
            continue

        apply_theme(
            file,
            version=args.version,
            write=args.apply
        )

    print("=" * 50)
    print("Theme processing completed.")


if __name__ == "__main__":
    main()
