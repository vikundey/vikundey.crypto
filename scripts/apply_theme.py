from pathlib import Path
import argparse
import re

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_VERSION = '1.8'
ASSETS = (
    ('link', 'href', '/assets/theme.css', '<link rel="stylesheet" href="{url}">'),
    ('script', 'src', '/assets/theme.js', '<script src="{url}"></script>'),
)

def apply_theme(file, version, write=False):
    html = file.read_bytes().decode('utf-8')
    updated = html
    newline = '\r\n' if '\r\n' in html else '\n'
    if not re.search(r'</head\s*>', html, re.I):
        print(f'SKIP: {file.relative_to(ROOT)}')
        return
    tags = []
    for tag, attr, path, template in ASSETS:
        pattern = re.compile(
            rf'(<{tag}\b[^>]*?\b{attr}\s*=\s*)(["\'])'
            + re.escape(path) + r'(?:\?[^"\']*)?\2', re.I
        )
        url = f'{path}?v={version}'
        if pattern.search(updated):
            updated = pattern.sub(lambda m: m.group(1) + m.group(2) + url + m.group(2), updated)
        else:
            tags.append(template.format(url=url))
    if tags:
        head = re.search(r'</head\s*>', updated, re.I)
        updated = updated[:head.start()] + newline + newline.join(tags) + newline + updated[head.start():]
    if updated == html:
        print(f'ALREADY: {file.relative_to(ROOT)}')
        return
    if write:
        file.write_bytes(updated.encode('utf-8'))
    print(f'{"UPDATED" if write else "PREVIEW"}: {file.relative_to(ROOT)} -> v{version}')

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--apply', action='store_true')
    parser.add_argument('--all', action='store_true')
    parser.add_argument('--version', default=DEFAULT_VERSION)
    args = parser.parse_args()
    if not re.fullmatch(r'\d+(?:\.\d+)*', args.version):
        parser.error('Invalid theme version')
    files = sorted(ROOT.rglob('*.html')) if args.all else [ROOT / 'index.html']
    print(f'Vikundey Adaptive Theme | v{args.version} | {"APPLY" if args.apply else "PREVIEW"}')
    for file in files:
        if not file.is_file() or any(part.startswith('.') for part in file.relative_to(ROOT).parts):
            continue
        apply_theme(file, args.version, args.apply)
    print('Theme processing completed.')

if __name__ == '__main__':
    main()
