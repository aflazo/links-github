#!/usr/bin/env python3
"""Genera index.html a partir de links.md (python3 build.py)."""
import html, re

def slug(t):
    return re.sub(r'[^\w\- ]', '', t.lower()).strip().replace(' ', '-')

def inline(t):
    t = html.escape(t, quote=False)
    t = re.sub(r'\[([^\]]+)\]\(([^)]+)\)',
               r'<a href="\2" target="_blank" rel="noopener noreferrer">\1</a>', t)
    return re.sub(r'`([^`]+)`', r'<code>\1</code>', t)

sections, cur = [], None
for line in open('links.md', encoding='utf-8'):
    line = line.rstrip('\n')
    if line.startswith('## '):
        cur = {'title': line[3:].strip(), 'items': []}
        sections.append(cur)
    elif re.match(r'\t*- ', line):
        depth = len(line) - len(line.lstrip('\t'))
        cur['items'].append((depth, line.lstrip('\t')[2:]))

def render(items):
    out, depth = [], -1
    for d, text in items:
        while depth < d:
            out.append('<ul>'); depth += 1
        while depth > d:
            out.append('</li></ul>'); depth -= 1
        else:
            pass
        out.append(('' if out[-1] == '<ul>' else '</li>') + '<li>' + inline(text))
    out.append('</li></ul>' * (depth + 1))
    return '\n'.join(out).replace('<ul></li>', '<ul>')

toc = '\n'.join(f'<li><a href="#{slug(s["title"])}">{html.escape(s["title"])}</a></li>' for s in sections)
body = '\n'.join(
    f'<section id="{slug(s["title"])}"><h2>{html.escape(s["title"])}</h2>\n{render(s["items"])}</section>'
    for s in sections)
total = sum(1 for s in sections for _ in s['items'])

page = f'''<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Awesome — listas recomendadas</title>
<meta name="description" content="Colección de listas awesome organizadas por temas.">
<style>
:root{{--bg:#fff;--fg:#24292f;--muted:#6e7781;--link:#0969da;--line:#d0d7de;--code:#f6f8fa}}
@media(prefers-color-scheme:dark){{:root{{--bg:#0d1117;--fg:#e6edf3;--muted:#8b949e;--link:#58a6ff;--line:#30363d;--code:#161b22}}}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--fg);font:16px/1.6 -apple-system,BlinkMacSystemFont,"Segoe UI",Helvetica,Arial,sans-serif}}
main{{max-width:900px;margin:0 auto;padding:0 20px 80px}}
a{{color:var(--link);text-decoration:none}} a:hover{{text-decoration:underline}}
header{{text-align:center;padding:70px 0 20px}}
header .logo{{font-size:92px;line-height:1;margin:0}}
header h1{{font-size:3rem;margin:.2em 0 0;letter-spacing:-.02em}}
header p{{color:var(--muted);margin:.4em 0 0}}
hr{{border:0;border-top:1px solid var(--line);margin:36px 0}}
nav.links{{text-align:center}} nav.links a{{margin:0 12px}}
.center{{text-align:center;color:var(--muted)}}
code{{background:var(--code);padding:.1em .35em;border-radius:4px;font-size:.9em}}
h2{{border-bottom:1px solid var(--line);padding-bottom:.3em;margin-top:2em}}
.toc{{columns:2;padding-left:1.2em}} @media(max-width:560px){{.toc{{columns:1}}}}
ul{{padding-left:1.4em}} li{{margin:.15em 0}}
#q{{display:block;width:100%;max-width:480px;margin:24px auto 0;padding:10px 14px;font:inherit;color:var(--fg);background:var(--bg);border:1px solid var(--line);border-radius:8px}}
#none{{display:none;text-align:center;color:var(--muted)}}
.hide{{display:none}}
</style>
</head>
<body>
<main>
<header>
  <p class="logo" aria-hidden="true">😎</p>
  <h1>Awesome</h1>
  <p>Listas recomendadas sobre cualquier tema · {total} enlaces</p>
  <input id="q" type="search" placeholder="Buscar listas…" aria-label="Buscar">
</header>

<nav class="links">
  <a href="#contents">Contenido</a>
  <a href="https://github.com/topics/awesome" target="_blank" rel="noopener noreferrer">Todas las listas awesome</a>
  <a href="https://www.trackawesomelist.com" target="_blank" rel="noopener noreferrer">Track Awesome List</a>
</nav>

<hr>
<h2 id="contents" style="margin-top:0">Contenido</h2>
<ul class="toc">
{toc}
</ul>

<div id="lists">
{body}
</div>
<p id="none">Sin resultados.</p>

<hr>
<p class="center">Contenido basado en la lista <a href="https://github.com/sindresorhus/awesome#readme" target="_blank" rel="noopener noreferrer">sindresorhus/awesome</a>.</p>
</main>
<script>
const q=document.getElementById('q'),secs=[...document.querySelectorAll('#lists section')],none=document.getElementById('none');
q.addEventListener('input',()=>{{
  const v=q.value.trim().toLowerCase();let any=false;
  secs.forEach(s=>{{
    let hit=false;
    s.querySelectorAll('li').forEach(li=>{{
      const own=[...li.childNodes].filter(n=>n.nodeName!=='UL').map(n=>n.textContent).join(' ').toLowerCase();
      const sub=li.querySelector('ul');
      const subHit=sub&&sub.textContent.toLowerCase().includes(v);
      const ok=!v||own.includes(v)||subHit;
      li.classList.toggle('hide',!ok);if(ok&&v)hit=true;
    }});
    const show=!v||hit||s.querySelector('h2').textContent.toLowerCase().includes(v);
    if(show&&v&&!hit)s.querySelectorAll('li').forEach(li=>li.classList.remove('hide'));
    s.classList.toggle('hide',!show);any=any||show;
  }});
  none.style.display=any?'none':'block';
}});
</script>
</body>
</html>
'''
open('index.html', 'w', encoding='utf-8').write(page)
print(len(sections), 'secciones,', total, 'enlaces')
