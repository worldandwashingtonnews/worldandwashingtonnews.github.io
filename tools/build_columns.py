#!/usr/bin/env python3
"""Builds the static column pages, columns index, homepage column cards, feed.xml and sitemap.xml.
To add a column: add a dict at the TOP of tools/columns_data.py, then run  python3 tools/build_columns.py"""
import html, json, os, re, sys
from datetime import datetime
from email.utils import format_datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from columns_data import COLUMNS
from functools import partial
open = partial(open, encoding='utf-8', newline='\n')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://worldandwashingtonnews.github.io/"
YT = "https://www.youtube.com/@worldandwashingtonnews"
e = html.escape
CAT = {'White House':'#132b52','Congress':'#7a1424','Epstein Files':'#3b2a5c','Iran & Israel':'#8a4b0f','Courts':'#1f4f46','World':'#21456e','Nation':'#3d4b60'}
FONTS = '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@600;700;800;900&family=Inter:wght@400;500;600;700&family=Source+Serif+4:opsz,wght@8..60,400;8..60,600&display=swap" rel="stylesheet">'
def d(c): return datetime.fromisoformat(c['date'])
def nice(c): return d(c).strftime('%B ') + str(d(c).day) + d(c).strftime(', %Y')
def words(c): return len(re.sub('<[^>]+>', ' ', c['body']).split())
def mins(c): return max(2, round(words(c) / 220))
def img(c): return f"https://i.ytimg.com/vi/{c['img']}/hqdefault.jpg"
def url(c): return f"{BASE}columns/{c['slug']}.html"

def shell(title, desc, canon, image, extra, body):
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{canon}">
<meta name="robots" content="max-image-preview:large">
<meta property="og:site_name" content="World &amp; Washington"><meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{canon}"><meta property="og:image" content="{image}">
<meta name="twitter:card" content="summary_large_image">
<link rel="alternate" type="application/rss+xml" title="World &amp; Washington columns" href="{BASE}feed.xml">
{extra}
{FONTS}
<link rel="stylesheet" href="/columns/style.css">
</head>
<body>
<header class="top"><div class="wrap mast"><a class="bn" href="/">World &amp; Washington</a><nav aria-label="Main"><a href="/">Home</a><a href="/columns/">Columns</a><a class="v" href="/#latest">Videos</a></nav><a class="sub" href="{YT}?sub_confirmation=1" target="_blank" rel="noopener">Subscribe</a></div></header>
{body}
<footer class="foot"><div class="wrap"><p><b>World &amp; Washington</b> · America and the world, as it happens.</p><p>Columns are researched and drafted with AI assistance from the sources linked on each page. Video narration uses a synthetic voice. <a href="/#standards">Our standards and corrections</a></p><p>© 2026 World &amp; Washington</p></div></footer>
</body>
</html>
'''

def card(c, h='h3'):
    return f'<article class="cc"><a class="ci" href="/columns/{c["slug"]}.html" tabindex="-1" aria-hidden="true" style="background-color:{CAT[c["cat"]]}"><img loading="lazy" alt="" src="{img(c)}"></a><div class="cb"><div class="ck"><b>{e(c["cat"])}</b><time datetime="{d(c).date()}">{nice(c)}</time></div><{h}><a href="/columns/{c["slug"]}.html">{e(c["title"])}</a></{h}><p>{e(c["dek"])}</p></div></article>'

for c in COLUMNS:
    short = c.get('short')
    more = [x for x in COLUMNS if x is not c][:3]
    ld = {"@context":"https://schema.org","@type":"NewsArticle","headline":c['title'],"description":c['dek'],"image":[img(c)],"datePublished":c['date'],"dateModified":c.get('updated',c['date']),"articleSection":c['cat'],"mainEntityOfPage":url(c),"author":{"@type":"Organization","name":"World & Washington","url":BASE},"publisher":{"@type":"NewsMediaOrganization","name":"World & Washington","url":BASE}}
    src = ''.join(f'<li><a href="{e(u)}" target="_blank" rel="noopener">{e(n)}</a></li>' for n, u in c['sources'])
    pts = ''.join(f'<li>{p}</li>' for p in c['points'])
    rel = ''.join(f'<li><a href="https://www.youtube.com/{"shorts/" if s else "watch?v="}{i}" target="_blank" rel="noopener">{e(t)}</a></li>' for i, t, s in c['related'])
    body = f'''<main class="art">
<article>
<p class="crumb"><a href="/columns/">Columns</a> / {e(c['cat'])}</p>
<h1>{e(c['title'])}</h1>
<p class="dek">{e(c['dek'])}</p>
<p class="by">By the World &amp; Washington desk · <time datetime="{c['date']}">{nice(c)}, {c['stamp']}</time> · {mins(c)} min read</p>
<div class="vid{' tall' if short else ''}"><iframe loading="lazy" src="https://www.youtube-nocookie.com/embed/{c['video']}" title="{e(c['video_title'])}" allow="encrypted-media; picture-in-picture; fullscreen" allowfullscreen referrerpolicy="strict-origin-when-cross-origin"></iframe></div>
<div class="key"><h2>The short version</h2><ul>{pts}</ul></div>
<div class="body">{c['body']}</div>
<div class="ask"><h2>{e(c['question'])}</h2><p><a href="https://www.youtube.com/{'shorts/' if short else 'watch?v='}{c['video']}" target="_blank" rel="noopener">Tell us in the comments on YouTube</a></p></div>
<section class="srcs"><h2>Watch more on this story</h2><ul>{rel}</ul><h2>Sources</h2><ul>{src}</ul></section>
</article>
</main>
<section class="more"><div class="wrap"><h2>More columns</h2><div class="cg">{''.join(card(x) for x in more)}</div></div></section>'''
    open(f"{ROOT}/columns/{c['slug']}.html", 'w').write(shell(f"{c['title']} | World & Washington", c['desc'], url(c), img(c), f'<meta property="og:type" content="article"><meta property="article:published_time" content="{c["date"]}"><script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>', body))

ix = f'<main class="wrap ix"><h1>Columns</h1><p class="dek">The story behind the headline: what is known, what is only claimed, and the date to watch next.</p><div class="cg">{"".join(card(c,"h2") for c in COLUMNS)}</div></main>'
open(f"{ROOT}/columns/index.html", 'w').write(shell("Columns: Washington and World News Explained | World & Washington", "Sourced columns on Trump, Congress, the courts, Iran, Ukraine and the stories shaping Washington, with every claim labelled.", BASE + "columns/", img(COLUMNS[0]), '<meta property="og:type" content="website">', ix))

p = f"{ROOT}/index.html"; s = open(p).read()
a, b = '<!--COLUMNS-->', '<!--/COLUMNS-->'
s = s[:s.index(a) + len(a)] + ''.join(card(c) for c in COLUMNS[:6]) + s[s.index(b):]
open(p, 'w').write(s)

items = ''.join(f'<item><title>{e(c["title"])}</title><link>{url(c)}</link><guid>{url(c)}</guid><pubDate>{format_datetime(d(c))}</pubDate><description>{e(c["dek"])}</description></item>' for c in COLUMNS)
open(f"{ROOT}/feed.xml", 'w').write(f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>World &amp; Washington</title><link>{BASE}</link><description>Columns on Washington and the world</description><language>en-us</language>{items}</channel></rss>\n')
last = max(d(c).date().isoformat() for c in COLUMNS)
urls = [(BASE, last), (BASE + 'columns/', last)] + [(url(c), c.get('updated', c['date'])[:10]) for c in COLUMNS]
open(f"{ROOT}/sitemap.xml", 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'  <url><loc>{u}</loc><lastmod>{m}</lastmod></url>\n' for u, m in urls) + '</urlset>\n')
for c in COLUMNS: print(c['slug'], words(c), 'words', len(c['title']), 'title chars', len(c['desc']), 'desc chars')
