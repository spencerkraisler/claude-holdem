"""Build docs/STRATEGY.html and docs/POKER_BASICS.html: each Markdown doc as one self-contained
page with its diagrams inlined.

    pip install markdown
    python docs/build_html.py

Useful wherever the Markdown's separate image files can't load (phones, file previews, email).
"""
import re
from pathlib import Path

import markdown

DOCS = Path(__file__).parent

HEAD = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Source+Serif+4:opsz,wght@8..60,600;8..60,700&family=Inter:wght@400;600&display=swap" rel="stylesheet">
<style>
/* VOICE  calm card-room handbook; plain sentences, rules you can scan
   IDEA   a printed house-rules booklet kept at a card table
   PICTURE the felt-green card diagrams, full width, between the rules
   COLOUR felt green #1f6b47 leading, paper white / deep night ground, gold #c99a2e accent
   TYPE   Source Serif 4 headings, Inter body; LAYOUT one 760px reading column */
:root{color-scheme:light dark;--bg:light-dark(#fbfaf6,#101512);--ink:light-dark(#1d2420,#e9eee9);
--muted:light-dark(#5d6b63,#9db1a5);--felt:#1f6b47;--gold:light-dark(#9a6f12,#e3b94f);
--line:light-dark(#dfe3dc,#26322b);--card:light-dark(#ffffff,#161d19)}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.6 Inter,system-ui,sans-serif;overflow-x:clip}
@media (prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important}}
</style>
</head>
<body>
"""

BODY_STYLE = """<style>
.top{background:var(--felt);color:#f4f1e8;padding:clamp(28px,5vw,56px) max(5vw,16px) 22px}
.top h1{font:700 clamp(32px,6vw,48px)/1.05 'Source Serif 4',Georgia,serif;margin:0 0 10px;text-wrap:balance}
.top p{margin:0 0 10px;max-width:62ch;color:#cfe2d6}
.top a{color:#f2c95c}
.top blockquote{margin:14px 0 0;padding:12px 16px;background:rgb(0 0 0 / .18);border-left:4px solid #f2c95c;border-radius:8px}
.top blockquote p{font-size:15px;margin:0}
.nav{display:flex;gap:8px;overflow-x:auto;padding:12px max(5vw,16px);border-bottom:1px solid var(--line);background:var(--bg)}
@media(min-width:900px){.nav{position:sticky;top:0;z-index:2}}
.nav a{flex:none;color:var(--ink);text-decoration:none;font-size:14px;padding:8px 12px;border:1px solid var(--line);border-radius:999px}
.nav a:focus-visible,.nav a:hover{border-color:var(--felt)}
main{max-width:760px;margin:0 auto;padding:8px max(4vw,16px) 64px}
h2{font:700 clamp(26px,4vw,32px)/1.15 'Source Serif 4',Georgia,serif;margin:44px 0 12px;scroll-margin-top:72px}
h3{font:600 20px/1.3 'Source Serif 4',Georgia,serif;margin:28px 0 8px}
p,li{max-width:70ch}
strong{font-weight:600}
a{color:var(--gold)}
hr{border:0;border-top:1px solid var(--line);margin:36px 0}
.fig{margin:18px 0}
.fig svg{display:block;width:100%;height:auto;border-radius:14px;box-shadow:0 6px 20px rgb(0 0 0 / .18)}
.scroll{overflow-x:auto;margin:14px 0}
table{border-collapse:collapse;width:100%;font-size:15px;background:var(--card)}
th,td{border:1px solid var(--line);padding:8px 10px;text-align:left;vertical-align:top}
th{background:var(--felt);color:#f4f1e8;font-weight:600}
td:last-child,th:last-child{white-space:normal}
details{border:1px solid var(--line);border-radius:12px;padding:4px 16px;margin:16px 0;background:var(--card)}
summary{cursor:pointer;padding:12px 0;min-height:44px}
code{font-size:14px;background:var(--card);border:1px solid var(--line);border-radius:5px;padding:1px 5px;overflow-wrap:anywhere}
.src{color:var(--muted);font-size:14px;margin-top:40px}
@media(max-width:600px){table{font-size:13px}}
</style>
"""


def build(name):
    md = (DOCS / f'{name}.md').read_text()
    md = md.replace('<details>', '<details markdown="1">')
    md = re.sub(r'\(([A-Z_]+)\.md\)', r'(\1.html)', md)          # links between the docs
    title = re.search(r'^# (.+)$', md, re.M).group(1)
    md = re.sub(r'^# .+\n', '', md, count=1, flags=re.M)
    if '\n---\n' in md.split('\n## ', 1)[0] + '\n':
        intro, rest = md.split('\n---\n', 1)
    else:
        intro, rest = md.split('\n## ', 1)
        rest = '## ' + rest
    html = markdown.markdown(rest, extensions=['tables', 'toc', 'md_in_html'])
    intro_html = markdown.markdown(intro, extensions=['toc'])

    def inline(m):
        alt, src = m.group(1), m.group(2)
        svg = (DOCS / src).read_text()
        svg = re.sub(r"<svg ([^>]*?)width='\d+' height='\d+' ", r"<svg \1", svg, count=1)
        return f'<div class="fig" role="img" aria-label="{alt}">{svg}</div>'

    html = re.sub(r'<p><img alt="([^"]*)" src="([^"]+\.svg)" ?/?></p>', inline, html)
    html = html.replace('<table>', '<div class="scroll"><table>').replace('</table>', '</table></div>')
    sections = re.findall(r'<h2 id="([^"]+)">([^<]+)</h2>', html)
    nav = ''.join(f'<a href="#{i}">{t}</a>' for i, t in sections)
    other = {'STRATEGY': ('POKER_BASICS.html', 'Poker basics'), 'POKER_BASICS': ('STRATEGY.html', 'Strategy')}[name]
    nav += f'<a href="{other[0]}">{other[1]} →</a>'
    page = (HEAD.replace('{title}', title) + BODY_STYLE
            + f'<header class="top"><h1>{title}</h1>{intro_html}</header>'
            + f'<nav class="nav">{nav}</nav><main>{html}'
            + f'<p class="src">Source: docs/{name}.md in github.com/spencerkraisler/claude-holdem</p>'
            + '</main>\n</body>\n</html>\n')
    (DOCS / f'{name}.html').write_text(page)
    print(f'wrote docs/{name}.html', len(page) // 1024, 'KB')


def main():
    for name in ('POKER_BASICS', 'STRATEGY'):
        build(name)


if __name__ == '__main__':
    main()
