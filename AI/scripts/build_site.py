"""Publish the bilingual README, fabrication notes and matching project downloads."""
from html import escape, unescape
import os
from pathlib import Path, PurePosixPath
import posixpath
import re
import shutil
from urllib.parse import unquote, urlsplit
from zipfile import ZipFile, ZIP_DEFLATED

import markdown2

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / '_site'
BASE = os.environ.get('PAGES_BASE_PATH', '/Cambridge_640A_PowerAmp').rstrip('/')
SITE = 'https://sssound13.github.io/Cambridge_640A_PowerAmp'
REPO = 'https://github.com/SSSound13/Cambridge_640A_PowerAmp'
PROJECT = 'KiCad Project'
PRODUCTION = PROJECT + '/production'


def destination(path):
    if path == 'README.md':
        return 'index.html'
    if path == 'README.en.md':
        return 'en/index.html'
    # Keep existing public file URLs after moving the source files.
    if path.startswith(PROJECT + '/archives/'):
        path = 'doc/v2/' + path.removeprefix(PROJECT + '/archives/')
    elif path.startswith(PROJECT + '/'):
        path = path.removeprefix(PROJECT + '/')
    elif path.startswith('doc/BOM.'):
        path = path.removeprefix('doc/')
    return str(PurePosixPath(path).with_suffix('.html')) if path.endswith('.md') else path


def link(path):
    return BASE + '/' + destination(path)


def render(markdown, rel):
    def rewrite(match):
        attr, href = match[1], unescape(match[2])
        if href.startswith(SITE + '/'):
            target = BASE + href[len(SITE):]
        else:
            parts = urlsplit(href)
            if parts.scheme or parts.netloc or not parts.path:
                return match[0]
            target = link(posixpath.normpath(posixpath.join(posixpath.dirname(rel), unquote(parts.path))))
            if parts.query:
                target += '?' + parts.query
            if parts.fragment:
                target += '#' + parts.fragment
        return f'{attr}="{escape(target, quote=True)}"'

    body = markdown2.markdown(markdown, extras=['tables', 'header-ids', 'fenced-code-blocks'])
    body = re.sub(r'(href|src)="([^"]+)"', rewrite, body)
    return body.replace('<table>', '<div class="scroll" tabindex="0"><table>').replace('</table>', '</table></div>')


def article(raw, rel, en):
    # Section boundaries are shared by both READMEs. GitHub ignores the markers.
    title, *chunks = re.split(r'<!-- (intro|cover|story|design|calculations|build|docs|sources) -->', raw)
    blocks = {name: render(text.strip(), rel) for name, text in zip(chunks[::2], chunks[1::2])}
    heading = render(title.split(' — ', 1)[0], rel)
    photo = re.search(r'<img [^>]+>', blocks['build'])[0]
    build_text = blocks['build'].replace(f'<p>{photo}</p>', '')
    caption = 'Power amplifier board' if en else 'Плата усилителя мощности'
    return f"""
    <section class="hero">
      <div><div class="eyebrow">{caption}</div>{heading}{blocks['intro']}</div>
      <figure>{blocks['cover']}</figure>
    </section>
    <div class="story" id="story">
      <section>{blocks['story']}</section>
      <section class="design">{blocks['design']}</section>
    </div>
    <section class="calculations" id="calculations">{blocks['calculations']}</section>
    <section class="build">
      <figure>{photo.replace('<img ', '<img loading="lazy" ')}</figure>
      <div>{build_text}</div>
    </section>
    <section class="docs" id="docs">{blocks['docs']}</section>
    <section class="sources">{blocks['sources']}</section>"""


def write_page(source):
    rel = source.relative_to(ROOT).as_posix()
    raw = source.read_text(encoding='utf-8')
    en = '.en.md' in source.name
    lang = 'en' if en else 'ru'
    home = rel in ('README.md', 'README.en.md')
    ru = link(rel.replace('.en.md', '.md'))
    english = link(rel if en else rel[:-3] + '.en.md')
    start = link('README.en.md' if en else 'README.md')
    route = '' if home else start
    title = ('Replacement power amplifier board' if en else 'Новая плата усилителя мощности') if home else ('Fabrication' if en else 'Производство')
    title += ' · Cambridge Audio Azur 640A V1'
    desc = ('A four-layer KiCad board for the Cambridge Audio Azur 640A V1. Build notes, interactive assembly map and fabrication files.'
            if en else 'Как я восстановил Cambridge Audio Azur 640A V1. Четырёхслойная плата KiCad, интерактивная карта монтажа и комплект для производства.')
    content = article(raw, rel, en) if home else render(raw, rel)
    current = ' aria-current="page"'
    output = f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta property="og:type" content="article">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="{SITE}/doc/images/board.jpg">
<meta property="og:image:alt" content="Cambridge Audio Azur 640A V1 · PCB · {'Illustration' if en else 'Иллюстрация'}">
<meta name="twitter:card" content="summary_large_image">
<link rel="alternate" hreflang="ru" href="{ru}">
<link rel="alternate" hreflang="en" href="{english}">
<link rel="stylesheet" href="{BASE}/assets/style.css">
</head>
<body>
<a class="skip" href="#content">{'Skip to content' if en else 'Перейти к содержимому'}</a>
<header><nav>
<a class="brand" href="{start}"><span aria-hidden="true">◉</span> Azur 640A <small>V1</small></a>
<a class="storylink" href="{route}#story">{'The build' if en else 'История'}</a>
<a href="{route}#docs">{'Documentation' if en else 'Документация'}</a>
<a class="repo" href="{REPO}">GitHub ↗</a>
<div class="languages"><a href="{ru}" lang="ru"{'' if en else current}>RU</a><a href="{english}" lang="en"{current if en else ''}>EN</a></div>
</nav></header>
<main id="content" class="{'home' if home else 'technical'}">{content}</main>
<footer><span>SSSound13 · Cambridge Audio Azur 640A V1</span><a href="{REPO}">GitHub ↗</a></footer>
</body></html>"""
    dest = OUT / destination(rel)
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(output, encoding='utf-8')


def build():
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(ROOT / 'AI/site/assets', OUT / 'assets')
    for folder in ('doc', PRODUCTION, PROJECT + '/archives'):
        for source in (ROOT / folder).rglob('*'):
            if source.is_file() and source.suffix != '.md':
                dest = OUT / destination(source.relative_to(ROOT).as_posix())
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(source, dest)
    project = ROOT / PROJECT
    with ZipFile(OUT / 'KiCad-main.zip', 'w', compression=ZIP_DEFLATED) as archive:
        for path in sorted(project.rglob('*')):
            rel = path.relative_to(project)
            if not path.is_file():
                continue
            if rel.parts[0] in ('640A.pretty', '640A.3dshapes'):
                archive.write(path, rel.as_posix())
            elif len(rel.parts) == 1 and (path.suffix.startswith('.kicad_') or path.name.endswith('lib-table')):
                archive.write(path, path.name)
                shutil.copy2(path, OUT / path.name)
    pages = [ROOT / 'README.md', ROOT / 'README.en.md', *sorted((ROOT / PRODUCTION).glob('README*.md'))]
    for source in pages:
        write_page(source)
    (OUT / '.nojekyll').touch()
    print(f'Built {len(pages)} documentation pages in {OUT}')


if __name__ == '__main__':
    build()
