#!/usr/bin/env python3
"""Render index.html, sitemap.xml and robots.txt from content/content.json.

Usage: python3 tools/build.py
Everything public on the site lives in content/content.json. Edit that file,
run this script, review the diff, then commit.
"""
import json
import pathlib
from html import escape as e

ROOT = pathlib.Path(__file__).resolve().parent.parent
C = json.loads((ROOT / "content" / "content.json").read_text(encoding="utf-8"))
M = C["meta"]


def review_tag(item):
    """A small marker that only shows when the page is opened with #review."""
    p = item.get("pending")
    return f'<span class="review-tag" data-review="{e(p)}" aria-hidden="true"></span>' if p else ""


# ---------------------------------------------------------------- visuals
def hero_grid():
    """Abstract module grid: stacks of cells on hairlines, like an elevation."""
    cols, rows, cell, ox, oy = 7, 9, 52, 28, 36
    heights = [2, 5, 3, 6, 4, 7, 3]
    outlined = {(0, 3), (2, 4), (4, 5), (6, 4), (1, 6), (3, 7)}
    parts = []
    w, h = ox * 2 + cols * cell, oy * 2 + rows * cell
    for c in range(cols + 1):
        x = ox + c * cell
        parts.append(f'<line x1="{x}" y1="{oy}" x2="{x}" y2="{oy + rows * cell}" class="g-line"/>')
    for r in range(rows + 1):
        y = oy + r * cell
        parts.append(f'<line x1="{ox}" y1="{y}" x2="{ox + cols * cell}" y2="{y}" class="g-line"/>')
    for c, hgt in enumerate(heights):
        for k in range(hgt):
            r = rows - 1 - k
            x, y = ox + c * cell, oy + r * cell
            op = 0.92 - 0.1 * k
            parts.append(f'<rect x="{x + 3}" y="{y + 3}" width="{cell - 6}" height="{cell - 6}" class="g-fill" style="opacity:{op:.2f}"/>')
    for c, r in outlined:
        x, y = ox + c * cell, oy + r * cell
        parts.append(f'<rect x="{x + 3}" y="{y + 3}" width="{cell - 6}" height="{cell - 6}" class="g-out"/>')
    # dimension ticks
    for r in range(rows + 1):
        y = oy + r * cell
        parts.append(f'<line x1="{ox - 14}" y1="{y}" x2="{ox - 6}" y2="{y}" class="g-line"/>')
    for c in range(cols + 1):
        x = ox + c * cell
        parts.append(f'<line x1="{x}" y1="{oy + rows * cell + 6}" x2="{x}" y2="{oy + rows * cell + 14}" class="g-line"/>')
    return (f'<svg class="hero-grid" viewBox="0 0 {w} {h}" role="img" '
            f'aria-label="Abstract grid of stacked modules" focusable="false">{"".join(parts)}</svg>')


def visual_deployments():
    cols, rows, s, gap = 25, 12, 14, 4
    w, h = cols * (s + gap) - gap, rows * (s + gap) - gap
    cells = "".join(
        f'<rect x="{c * (s + gap)}" y="{r * (s + gap)}" width="{s}" height="{s}" class="v-fill"/>'
        for r in range(rows) for c in range(cols))
    return (f'<figure class="visual"><svg viewBox="0 0 {w} {h}" role="img" '
            f'aria-label="300 squares, one for each of 300+ deployments" focusable="false">{cells}</svg>'
            f'<figcaption>One square for each of 300+ deployments across seven states.</figcaption></figure>')


def visual_patents():
    rows = C["credentials"]["patents"]
    tiles = "".join(
        f'<li class="patent-tile"><span class="patent-no">{e(p["no"])}</span>'
        f'<span class="patent-title">{e(p["title"])}</span>'
        f'<span class="patent-meta">Granted {e(p["year"])}, with {e(p["coowner"])}</span></li>'
        for p in rows)
    return f'<ul class="patent-tiles" aria-label="Granted patents">{tiles}</ul>'


def visual_structure():
    return ('<figure class="visual"><svg viewBox="0 0 640 150" role="img" '
            'aria-label="A non-profit structure becomes a for-profit company, supported by Deloitte-led due diligence" focusable="false">'
            '<rect x="2" y="30" width="220" height="90" class="v-out"/>'
            '<text x="112" y="72" text-anchor="middle" class="v-text">Non-profit</text>'
            '<text x="112" y="94" text-anchor="middle" class="v-text">structure</text>'
            '<line x1="236" y1="75" x2="404" y2="75" class="v-arrow"/>'
            '<path d="M396 66 L408 75 L396 84" class="v-arrow" fill="none"/>'
            '<text x="320" y="58" text-anchor="middle" class="v-small">Deloitte-led due diligence</text>'
            '<rect x="418" y="30" width="220" height="90" class="v-fill"/>'
            '<text x="528" y="72" text-anchor="middle" class="v-text v-on-fill">For-profit</text>'
            '<text x="528" y="94" text-anchor="middle" class="v-text v-on-fill">company</text>'
            '</svg></figure>')


def visual_modules():
    leaves = "".join(
        f'<rect x="{i * 42}" y="30" width="34" height="34" class="v-fill"/>' for i in range(11))
    names = ["Kitchen", "Bathroom", "Mid-Rib", "Envelope"]
    boxes = "".join(
        f'<rect x="{i * 118}" y="116" width="110" height="44" class="v-out"/>'
        f'<text x="{i * 118 + 55}" y="143" text-anchor="middle" class="v-text">{n}</text>'
        for i, n in enumerate(names))
    return ('<figure class="visual"><svg viewBox="0 0 464 176" role="img" '
            'aria-label="Eleven Leaves in the Tree.A programme and four module types" focusable="false">'
            '<text x="0" y="16" class="v-small">Tree.A: 11 Leaves</text>' + leaves +
            '<text x="0" y="100" class="v-small">Module types</text>' + boxes + '</svg></figure>')


VISUALS = {"deployments": visual_deployments, "patents": visual_patents,
           "structure": visual_structure, "modules": visual_modules}

# ---------------------------------------------------------------- sections
H = C["hero"]


def section_hero():
    pos = "".join(f"<li>{e(p)}</li>" for p in H["positioning"])
    return f'''
<section class="hero" aria-labelledby="top">
  <div class="wrap hero-inner">
    <div class="hero-copy">
      <h1 id="top">{e(H["name"])}</h1>
      <ul class="positioning" aria-label="Positioning">{pos}</ul>
      <p class="statement">{e(H["statement"])}</p>
      <p class="summary">{e(H["summary"])}</p>
      <p class="works-in">{e(H["worksIn"])}</p>
      <p class="actions">
        <a class="btn btn-primary" href="{e(M["cv"])}" download>{e(H["ctaCv"])}</a>
        <a class="btn" href="{e(M["linkedin"])}" rel="noopener">{e(H["ctaLinkedin"])}</a>
        <a class="btn" href="#contact">{e(H["ctaContact"])}</a>
      </p>
    </div>
    <div class="hero-art" aria-hidden="true">{hero_grid()}</div>
  </div>
</section>'''


def section_impact():
    I = C["impact"]
    rows = ""
    for it in I["items"]:
        tag = f'<span class="tag">{e(it["tag"])}</span>' if it.get("tag") else ""
        rows += (f'<tr data-id="{e(it["id"])}"><th scope="row" class="num">{e(it["number"])}</th>'
                 f'<td>{e(it["label"])}{tag}{review_tag(it)}</td></tr>')
    return f'''
<section id="impact" class="sheet" aria-labelledby="h-impact">
  <div class="wrap split">
    <h2 id="h-impact">{e(I["heading"])}</h2>
    <table class="schedule"><caption class="sr">Six measures of impact</caption><tbody>{rows}</tbody></table>
  </div>
</section>'''


def section_career():
    K = C["career"]
    chapters = ""
    for ch in K["chapters"]:
        lis = ""
        for b in ch["bullets"]:
            target = f' <span class="target">{e(b["target"])}</span>' if b.get("target") else ""
            prog = ' <span class="tag">In progress</span>' if b["status"] == "in-progress" else ""
            lis += (f'<li data-id="{e(b["id"])}"><strong>{e(b["lead"])}</strong> {e(b["text"])}{target}{prog}</li>')
        chapters += f'''
    <article class="chapter" data-id="{e(ch["id"])}">
      <header>
        <h3>{e(ch["org"])}</h3>
        <p class="role">{e(ch["role"])}</p>
        <p class="dates">{e(ch["dates"])}</p>
      </header>
      <div>
        <p class="about">{e(ch["about"])}</p>
        <ul class="bullets">{lis}</ul>
      </div>
    </article>'''
    return f'''
<section id="career" class="sheet" aria-labelledby="h-career">
  <div class="wrap split">
    <h2 id="h-career">{e(K["heading"])}</h2>
    <div class="timeline">{chapters}
    </div>
  </div>
</section>'''


def section_projects():
    P = C["projects"]
    items = ""
    for p in P["items"]:
        items += f'''
      <details class="project" name="projects" data-id="{e(p["id"])}">
        <summary><span class="p-title">{e(p["title"])}</span><span class="p-head">{e(p["headline"])}</span></summary>
        <div class="p-body">
          <dl class="steps">
            <div><dt>Challenge</dt><dd>{e(p["challenge"])}</dd></div>
            <div><dt>Intervention</dt><dd>{e(p["intervention"])}</dd></div>
            <div><dt>Outcome</dt><dd>{e(p["outcome"])}</dd></div>
          </dl>
          {VISUALS[p["visual"]]()}
        </div>
      </details>'''
    return f'''
<section id="projects" class="sheet" aria-labelledby="h-projects">
  <div class="wrap split">
    <h2 id="h-projects">{e(P["heading"])}</h2>
    <div class="projects">{items}
    </div>
  </div>
</section>'''


def section_capabilities():
    K = C["capabilities"]
    rows = "".join(f'<div data-id="{e(i["id"])}"><dt>{e(i["name"])}</dt><dd>{e(i["evidence"])}</dd></div>' for i in K["items"])
    tools = "".join(f"<li>{e(t)}</li>" for t in K["tools"])
    return f'''
<section id="capabilities" class="sheet" aria-labelledby="h-cap">
  <div class="wrap split">
    <h2 id="h-cap">{e(K["heading"])}</h2>
    <div>
      <dl class="caps">{rows}</dl>
      <h3 class="tools-h">{e(K["learning"]["heading"])}{review_tag(K["learning"])}</h3>
      <p class="learning">{e(K["learning"]["text"])}</p>
      <h3 class="tools-h">{e(K["toolsHeading"])}</h3>
      <ul class="tools">{tools}</ul>
    </div>
  </div>
</section>'''


def section_applied():
    A = C["applied"]
    cards = ""
    for i in A["items"]:
        cards += (f'<article class="app" data-id="{e(i["id"])}"><header><h3>{e(i["title"])}</h3>'
                  f'<span class="tag">{e(i["status"])}</span>{review_tag(i)}</header>'
                  f'<dl><div><dt>Problem</dt><dd>{e(i["problem"])}</dd></div>'
                  f'<div><dt>My contribution</dt><dd>{e(i["contribution"])}</dd></div>'
                  f'<div><dt>Tools</dt><dd>{e(i["tools"])}</dd></div>'
                  f'<div><dt>Also applies to</dt><dd>{e(i["applies"])}</dd></div></dl></article>')
    return f'''
<section id="applied" class="sheet" aria-labelledby="h-app">
  <div class="wrap split">
    <h2 id="h-app">{e(A["heading"])}</h2>
    <div><p class="app-intro">{e(A["intro"])}</p><div class="apps">{cards}</div></div>
  </div>
</section>'''


def section_credentials():
    X = C["credentials"]
    edu = "".join(f"<li>{e(t)}</li>" for t in X["education"])
    rec = "".join(f'<li>{e(r["text"])}{review_tag(r)}</li>' for r in X["recognition"])
    pat = "".join(
        f'<tr><th scope="row">{e(p["no"])}</th><td>{e(p["title"])}{review_tag(p)}</td><td>{e(p["year"])}</td><td>{e(p["coowner"])}</td></tr>'
        for p in X["patents"])
    return f'''
<section id="contact" class="closing" aria-labelledby="h-cred">
  <div class="wrap">
    <h2 id="h-cred">{e(X["heading"])}</h2>
    <div class="cred-grid">
      <div><h3>Education</h3><ul class="plain">{edu}</ul></div>
      <div><h3>Recognition</h3><ul class="plain">{rec}</ul></div>
      <div>
        <h3>{e(X["patentsHeading"])}</h3>
        <details class="patents">
          <summary>Three granted patents</summary>
          <table><thead><tr><th scope="col">No.</th><th scope="col">Title</th><th scope="col">Granted</th><th scope="col">Co-owner</th></tr></thead><tbody>{pat}</tbody></table>
        </details>
      </div>
    </div>
    <div class="contact">
      <p class="contact-lead">{e(X["contactLead"])}</p>
      <p class="contact-links"><a href="mailto:{e(M["email"])}">{e(M["email"])}</a> <a href="{e(M["linkedin"])}" rel="noopener">LinkedIn</a> <span>{e(M["location"])}</span></p>
      <p class="closing-line">{e(X["closing"])}</p>
    </div>
  </div>
</section>'''


def json_ld():
    data = {
        "@context": "https://schema.org",
        "@type": "Person",
        "name": H["name"],
        "url": M["site"],
        "email": M["email"],
        "jobTitle": "Project Manager",
        "description": M["description"],
        "sameAs": [M["linkedin"]],
        "alumniOf": [
            {"@type": "CollegeOrUniversity", "name": "Indian Institute of Management Lucknow"},
            {"@type": "CollegeOrUniversity", "name": "Indian Institute of Technology Roorkee"},
        ],
    }
    return json.dumps(data, ensure_ascii=False)


def page():
    font_faces = ""
    for fam, name, weights in (("ibm-plex-serif", "Plex Serif", (500, 600)), ("inter", "Inter", (400, 500, 600))):
        for w in weights:
            font_faces += (
                f'@font-face{{font-family:"{name}";font-weight:{w};font-display:swap;'
                f'src:url(assets/fonts/{fam}-latin-{w}.woff2) format("woff2");'
                f'unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F,U+2074,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD}}\n'
                f'@font-face{{font-family:"{name}";font-weight:{w};font-display:swap;'
                f'src:url(assets/fonts/{fam}-latin-ext-{w}.woff2) format("woff2");'
                f'unicode-range:U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+0304,U+0308,U+0329,U+1D00-1DBF,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF}}\n')
    preload = "".join(
        f'<link rel="preload" href="assets/fonts/{f}.woff2" as="font" type="font/woff2" crossorigin>\n'
        for f in ("ibm-plex-serif-latin-600", "inter-latin-400"))
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(M["title"])}</title>
<meta name="description" content="{e(M["description"])}">
<link rel="canonical" href="{e(M["site"])}">
<meta property="og:type" content="profile">
<meta property="og:title" content="{e(M["title"])}">
<meta property="og:description" content="{e(M["description"])}">
<meta property="og:url" content="{e(M["site"])}">
<meta property="og:image" content="{e(M["site"])}assets/og-image.png">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0d1e33">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns=%27http://www.w3.org/2000/svg%27 viewBox=%270 0 32 32%27%3E%3Crect width=%2732%27 height=%2732%27 fill=%27%230d1e33%27/%3E%3Crect x=%274%27 y=%2718%27 width=%2711%27 height=%2710%27 fill=%27%236cc9ba%27/%3E%3Crect x=%2717%27 y=%2718%27 width=%2711%27 height=%2710%27 fill=%27%236cc9ba%27/%3E%3Crect x=%2717%27 y=%296%27 width=%2711%27 height=%2710%27 fill=%27%236cc9ba%27/%3E%3C/svg%3E">
{preload}<style>{font_faces}</style>
<link rel="stylesheet" href="css/site.css">
<script type="application/ld+json">{json_ld()}</script>
</head>
<body>
<a class="skip" href="#impact">Skip to content</a>
<header class="topbar">
  <nav class="wrap" aria-label="Sections">
    <a href="#impact">Impact</a>
    <a href="#career">Career</a>
    <a href="#projects">Projects</a>
    <a href="#applied">Applied AI</a>
    <a href="#capabilities">Capabilities</a>
    <a href="#contact">Contact</a>
  </nav>
</header>
<main>{section_hero()}{section_impact()}{section_career()}{section_projects()}{section_applied()}{section_capabilities()}{section_credentials()}
</main>
<footer class="foot"><div class="wrap"><p>\u00a9 2026 {e(H["name"])}. Content last verified {e(M["lastVerified"])}.</p></div></footer>
<script src="js/site.js" defer></script>
</body>
</html>
'''


(ROOT / "index.html").write_text(page(), encoding="utf-8")
(ROOT / "sitemap.xml").write_text(
    f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    f'  <url><loc>{M["site"]}</loc><lastmod>{M["lastVerified"]}</lastmod></url>\n</urlset>\n', encoding="utf-8")
(ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {M['site']}sitemap.xml\n", encoding="utf-8")
(ROOT / "CNAME").write_text("anujyadav.studio\n", encoding="utf-8")
(ROOT / ".nojekyll").write_text("", encoding="utf-8")
print("built index.html, sitemap.xml, robots.txt, CNAME")
