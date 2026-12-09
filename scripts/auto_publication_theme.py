"""Ensure publication HTML heads reference the current shared theme."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit
import re

ROOT = Path(__file__).resolve().parents[1]
DATE = re.compile(r'\d{4}-\d{2}-\d{2}')
ASSETS = {'link': ('href', '/assets/theme.css'), 'script': ('src', '/assets/theme.js')}

class HeadParser(HTMLParser):
    def __init__(self, html):
        super().__init__(convert_charrefs=False)
        self.lines = html.split('\n')
        self.offsets = [0]
        for line in self.lines:
            self.offsets.append(self.offsets[-1] + len(line) + 1)
        self.in_head = False
        self.end = None
        self.assets = {'link': [], 'script': []}
        self.feed(html)
        self.close()
    def source_offset(self):
        line, col = self.getpos()
        return self.offsets[line-1] + col
    def handle_starttag(self, tag, attrs):
        if tag == 'head':
            self.in_head = True
        if not self.in_head or tag not in ASSETS:
            return
        attr, path = ASSETS[tag]
        value = dict(attrs).get(attr) or ''
        if urlsplit(value).path != path or urlsplit(value).netloc:
            return
        raw = self.get_starttag_text()
        self.assets[tag].append((self.source_offset(), raw, value))
    def handle_endtag(self, tag):
        if tag == 'head' and self.in_head:
            self.end = self.source_offset()
            self.in_head = False


def version_from_css(css):
    matches = re.findall(r'VIKUNDEY ADAPTIVE THEME v(\d+(?:\.\d+)+)', css, re.I)
    if not matches:
        raise ValueError('No theme version marker in assets/theme.css')
    return max(matches, key=lambda v: tuple(map(int, v.split('.'))))


def is_publication(path):
    p = path.parts
    if path.name != 'index.html' or any(x.startswith('.') for x in p):
        return False
    return ((len(p) == 3 and p[0] in ('cpi', 'nfp') and DATE.fullmatch(p[1]) is not None)
            or (len(p) >= 4 and p[0] == 'thoughts' and p[1] not in ('access','assets')))


def update_html(html, version):
    head = HeadParser(html)
    if head.end is None:
        raise ValueError('Missing closing head tag')
    edits, additions = [], []
    for tag, (attr, path) in ASSETS.items():
        url = path + '?v=' + version
        existing = head.assets[tag]
        if len(existing) > 1:
            raise ValueError(f'Duplicate {path} tags; inspect manually')
        if existing:
            start, raw, value = existing[0]
            if value != url:
                # Replace only the actual attribute, preserving all other markup.
                pattern = re.compile(r'(\s'+attr+r'\s*=\s*)(["\'])(.*?)\2', re.I|re.S)
                new, count = pattern.subn(lambda m: m[1]+m[2]+url+m[2], raw, count=1)
                if count != 1:
                    raise ValueError(f'Quote the {attr} attribute for {path}')
                edits.append((start,start+len(raw),new))
        else:
            additions.append(f'<link rel="stylesheet" href="{url}">' if tag=='link' else f'<script src="{url}"></script>')
    if additions:
        nl = '\r\n' if '\r\n' in html else '\n'
        edits.append((head.end,head.end,nl+nl.join(additions)+nl))
    for start,end,new in sorted(edits, reverse=True):
        html=html[:start]+new+html[end:]
    return html


def main():
    version=version_from_css((ROOT/'assets/theme.css').read_text(encoding='utf-8'))
    if not (ROOT/'assets/theme.js').is_file():
        raise FileNotFoundError('assets/theme.js')
    updates=[]
    for folder in ('cpi','nfp','thoughts'):
        for path in sorted((ROOT/folder).rglob('index.html')):
            if not is_publication(path.relative_to(ROOT)) or path.is_symlink():
                continue
            before=path.read_bytes().decode('utf-8')
            after=update_html(before,version)
            if before!=after:
                updates.append((path,after))
    for path,after in updates:
        path.write_bytes(after.encode('utf-8'))
        print('UPDATED',path.relative_to(ROOT))
    print(f'Theme v{version}: {len(updates)} publication(s) updated.')

if __name__=='__main__':
    main()
