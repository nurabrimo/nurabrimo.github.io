#!/usr/bin/env python3
"""Build the static site: wraps each src/<page>.html fragment in the shared layout.

Usage:  python3 build.py        (writes <page>.html files at the repo root)

Each fragment starts with a header comment:
<!-- title: Page title | description: One-sentence meta description -->
"""
import pathlib, re, datetime

ROOT = pathlib.Path(__file__).parent
SITE_URL = "https://nurabrimo.github.io"

NAV = [
    ("index.html", "About"),
    ("publications.html", "Publications"),
    ("talks.html", "Talks"),
    ("experience.html", "Experience"),
    ("awards.html", "Awards"),
    ("news.html", "News"),
]

ICONS = {
    "mail": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="2" y="4" width="20" height="16" rx="2"/><path d="m22 7-10 6L2 7"/></svg>',
    "scholar": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 3 1 9l11 6 9-4.91V17h2V9L12 3zm-7 10.18v3.5C5 18.53 8.13 20 12 20s7-1.47 7-3.32v-3.5L12 17l-7-3.82z"/></svg>',
    "linkedin": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M4.98 3.5a2.5 2.5 0 1 1 0 5 2.5 2.5 0 0 1 0-5zM3 9h4v12H3zM9 9h3.8v1.7h.05c.53-1 1.83-2.05 3.77-2.05 4.03 0 4.78 2.65 4.78 6.1V21h-4v-5.6c0-1.34-.03-3.06-1.86-3.06-1.87 0-2.15 1.46-2.15 2.96V21H9z"/></svg>',
    "github": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 .5C5.65.5.5 5.65.5 12c0 5.08 3.29 9.39 7.86 10.91.58.1.79-.25.79-.56v-2c-3.2.7-3.87-1.37-3.87-1.37-.52-1.33-1.28-1.69-1.28-1.69-1.04-.71.08-.7.08-.7 1.15.08 1.76 1.18 1.76 1.18 1.03 1.76 2.69 1.25 3.35.96.1-.75.4-1.25.73-1.54-2.55-.29-5.24-1.28-5.24-5.68 0-1.25.45-2.28 1.18-3.08-.12-.29-.51-1.46.11-3.04 0 0 .97-.31 3.17 1.18a11 11 0 0 1 5.77 0c2.2-1.49 3.17-1.18 3.17-1.18.63 1.58.23 2.75.11 3.04.74.8 1.18 1.83 1.18 3.08 0 4.41-2.69 5.38-5.25 5.67.41.36.78 1.06.78 2.14v3.17c0 .31.21.67.8.56A11.5 11.5 0 0 0 23.5 12C23.5 5.65 18.35.5 12 .5z"/></svg>',
    "cv": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6M8 13h8M8 17h5"/></svg>',
    "instagram": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r="1" fill="currentColor"/></svg>',
}

SOCIAL = [
    ("mailto:nura.brimo@duke.edu", "Email", "mail"),
    ("https://scholar.google.com/citations?user=Id3-XR8AAAAJ&hl=en", "Google Scholar", "scholar"),
    ("https://www.linkedin.com/in/nura-brimo-24298217b/", "LinkedIn", "linkedin"),
    ("https://github.com/nurabrimo", "GitHub", "github"),
    ("https://www.instagram.com/nura_brimo0/", "Instagram", "instagram"),
]

LAYOUT = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{full_title}</title>
<meta name="description" content="{description}">
<meta name="author" content="Nura Brimo">
<link rel="canonical" href="{canonical}">
<meta property="og:type" content="website">
<meta property="og:title" content="{full_title}">
<meta property="og:description" content="{description}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{site}/assets/img/nura-brimo.jpg">
<meta name="twitter:card" content="summary">
<link rel="icon" href="assets/img/favicon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Source+Serif+4:opsz,wght@8..60,500;8..60,600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/style.css">
<script>try{{var t=localStorage.getItem('theme');if(t)document.documentElement.dataset.theme=t;}}catch(e){{}}</script>
{jsonld}
</head>
<body>
<header class="site-header">
  <nav class="nav" aria-label="Main">
    <a class="brand" href="index.html">Nura Brimo</a>
    <button class="nav-toggle" aria-label="Menu" aria-expanded="false"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M3 6h18M3 12h18M3 18h18"/></svg></button>
    <ul>
{nav}
    </ul>
    <button class="theme-toggle" aria-label="Toggle dark mode" title="Toggle dark mode"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/></svg></button>
  </nav>
</header>
<main id="main">
{content}
</main>
<footer class="site-footer">
  <div class="inner">
    <span>&copy; {year} Nura Brimo</span>
    <span class="social">
{social}
    </span>
  </div>
</footer>
<script>
(function(){{
  var nav=document.querySelector('.nav'),btn=document.querySelector('.nav-toggle');
  btn.addEventListener('click',function(){{var o=nav.classList.toggle('open');btn.setAttribute('aria-expanded',o);}});
  document.querySelector('.theme-toggle').addEventListener('click',function(){{
    var r=document.documentElement,cur=r.dataset.theme||(matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light');
    var next=cur==='dark'?'light':'dark';r.dataset.theme=next;try{{localStorage.setItem('theme',next);}}catch(e){{}}
  }});
}})();
</script>
{extra_js}
</body>
</html>
"""

JSONLD = """<script type="application/ld+json">
{"@context":"https://schema.org","@type":"Person","name":"Nura Brimo","url":"https://nurabrimo.github.io/",
"image":"https://nurabrimo.github.io/assets/img/nura-brimo.jpg","jobTitle":"Ph.D. Candidate in Biomedical Engineering",
"affiliation":{"@type":"CollegeOrUniversity","name":"Duke University"},"email":"mailto:nura.brimo@duke.edu",
"sameAs":["https://scholar.google.com/citations?user=Id3-XR8AAAAJ","https://www.linkedin.com/in/nura-brimo-24298217b/","https://github.com/nurabrimo"]}
</script>"""

PUB_FILTER_JS = """<script>
(function(){
  var btns=document.querySelectorAll('.pub-filter button'),items=document.querySelectorAll('.pub');
  btns.forEach(function(b){b.addEventListener('click',function(){
    btns.forEach(function(x){x.setAttribute('aria-pressed',x===b);});
    var f=b.dataset.f;
    items.forEach(function(it){it.hidden=!(f==='all'||it.dataset.type.split(' ').indexOf(f)>-1);});
    document.querySelectorAll('h2.group').forEach(function(h){
      var list=h.nextElementSibling;h.hidden=list&&![].some.call(list.children,function(c){return !c.hidden;});
      if(list)list.hidden=h.hidden;
    });
  });});
})();
</script>"""


def ext(href):
    return ' target="_blank" rel="noopener"' if href.startswith("http") else ""


def cur(href, page):
    return ' aria-current="page"' if href == page else ""


def icon_link(href, label, key, cls="btn"):
    return f'<a class="{cls}" href="{href}"{ext(href)}>{ICONS[key]}<span>{label}</span></a>'


def build():
    year = datetime.date.today().year
    for src in sorted((ROOT / "src").glob("*.html")):
        text = src.read_text(encoding="utf-8")
        m = re.match(r"<!--\s*title:\s*(.*?)\s*\|\s*description:\s*(.*?)\s*-->\s*", text, re.S)
        title, desc = m.group(1), m.group(2)
        body = text[m.end():]
        page = src.name
        nav = "\n".join(
            f'      <li><a href="{href}"{cur(href, page)}>{label}</a></li>'
            for href, label in NAV
        )
        social = "\n".join(
            f'      <a href="{h}" aria-label="{l}" title="{l}"{ext(h)}>{ICONS[k]}</a>'
            for h, l, k in SOCIAL
        )
        # simple placeholders inside fragments
        body = body.replace("{{LINKS}}", "\n".join([
            icon_link("mailto:nura.brimo@duke.edu", "Email", "mail"),
            icon_link(SOCIAL[1][0], "Google Scholar", "scholar"),
            icon_link(SOCIAL[2][0], "LinkedIn", "linkedin"),
            icon_link(SOCIAL[3][0], "GitHub", "github"),
        ]))
        if "{{NEURIPS2026}}" in body:
            body = body.replace("{{NEURIPS2026}}", (ROOT / "src" / "partials" / "neurips2026.html").read_text(encoding="utf-8").rstrip())
        if "{{RECENT_NEWS}}" in body:
            news = (ROOT / "src" / "news.html").read_text(encoding="utf-8")
            items = re.findall(r"  <li><time>.*?</li>\n", news)
            body = body.replace("{{RECENT_NEWS}}", "".join(items[:8]).rstrip())
        full_title = "Nura Brimo" if page == "index.html" else f"{title} | Nura Brimo"
        canonical = f"{SITE_URL}/" if page == "index.html" else f"{SITE_URL}/{page}"
        html = LAYOUT.format(
            full_title=full_title, description=desc, canonical=canonical, site=SITE_URL,
            jsonld=JSONLD if page == "index.html" else "", nav=nav, content=body.strip(),
            year=year, social=social, extra_js="",
        )
        (ROOT / page).write_text(html, encoding="utf-8")
        print("built", page)


if __name__ == "__main__":
    build()
