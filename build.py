#!/usr/bin/env python3
"""Builds the KushalGrid Press static site.

Articles live in files named src-article-<name>.html in the same folder as this script. Each starts with a small header
(title, description, date, book), a line containing only '---', then the
article body in HTML. An article is published once its date is today or
earlier, so future-dated articles go live automatically when the daily
GitHub Actions job runs this script.
"""
import datetime
import glob
import html
import json
import os

ROOT = os.path.dirname(os.path.abspath(__file__))
os.chdir(ROOT)
BASE = "https://kushalgridpress.github.io"
_today = os.environ.get("TODAY")
TODAY = (datetime.date.fromisoformat(_today) if _today
         else datetime.datetime.now(datetime.timezone.utc).date())

# ---------- books ----------
BOOKS = {
    "v1": ("Volume 1", "Identity & Access Management Architecture Fundamentals",
           "Digital identity, authentication, authorization, access control and identity lifecycle management, with real-world cases, a 60-question mock exam, labs and interview questions.", "B0H7VXG6XL"),
    "v2": ("Volume 2", "Authentication Architecture",
           "Passwords, passkeys and FIDO2, MFA, biometrics, tokens, sessions and risk-based authentication, with threat modelling and practical design checklists.", "B0HN7CW1JC"),
    "v3": ("Volume 3", "Authorization & Access Control Architecture",
           "Designing RBAC, ABAC, ReBAC and fine-grained authorization with policy as code, including PEP/PDP/PIP/PAP design, testing and governance.", "B0HP6WG78S"),
    "v4": ("Volume 4", "Identity Lifecycle Management",
           "Provisioning, joiner-mover-leaver, access reviews and deprovisioning, with proof that access was actually removed and 16 ready-to-use appendices.", "B0HQ6G58R2"),
    "v5": ("Volume 5", "Privileged Access Management",
           "Design, operate and evidence a PAM programme: vaulting, session control, just-in-time access and machine identity, with 370 practice questions.", "B0HS193SLK"),
    "v6": ("Volume 6", "Federation & Single Sign-On Architecture",
           "Trust relationships, SAML 2.0, OpenID Connect, assurance and step-up, token federation and operating federation, built around five architect-level questions.", "B0HSL3SZZ9"),
    "v7": ("Volume 7", "Directory Services & Enterprise Identity",
           "Directory design, LDAP, Active Directory, replication, PKI, Tier 0 hardening, and hybrid and cloud identity, with hands-on labs and a mock exam.", "B0HFR8B345"),
}
COMPANIONS = [
    ("Companion to Volume 3", "Authorization & Access Control Architecture: Practitioner's Companion",
     "180 exam-style questions, case drills, checkpoints and a full answer key. Use alongside Volume 3.", "B0HSL36WDM"),
    ("Companion to Volume 6", "Federation & Single Sign-On Architecture: Practitioner's Companion",
     "290 MCQs with rationales, a full workbook and extended appendices. Requires Volume 6.", "B0HS8875ZV"),
]
TOOLS = [
    ("tool-access-control-model-picker.html", "Which Access Control Model Fits You? RBAC, ABAC or ReBAC",
     "Free six-question tool that suggests whether RBAC, ABAC or ReBAC fits your organisation, with notes on what to plan for.", "src-tool-1.html", True),
    ("tool-iam-maturity-self-assessment.html", "IAM Maturity Self-Assessment",
     "Free 14-question self-check across authentication, authorization, lifecycle, privileged access, federation, directory and governance.", "src-tool-2.html", True),
    ("tool-leaver-access-removal-checklist.html", "Employee Leaver Access Removal Checklist",
     "Free printable checklist for removing a leaver's access completely, with progress tracking and a follow-up check.", "src-tool-3.html", False),
]

# ---------- styling and layout ----------
CSS = """
:root{--bg:#f7f8fa;--fg:#1b1f24;--muted:#5b6570;--card:#fff;--accent:#0b5fff;--line:#e3e7ec}
@media (prefers-color-scheme:dark){:root{--bg:#12151a;--fg:#e8ebef;--muted:#9aa5b1;--card:#1b2027;--accent:#6ea0ff;--line:#2a313a}}
*{box-sizing:border-box}
body{margin:0;font:17px/1.7 system-ui,-apple-system,Segoe UI,Roboto,sans-serif;background:var(--bg);color:var(--fg)}
.wrap{max-width:820px;margin:0 auto;padding:0 16px}
nav{border-bottom:1px solid var(--line);padding:14px 0}
nav .wrap{display:flex;gap:20px;align-items:center;flex-wrap:wrap}
nav a{color:var(--fg);text-decoration:none;font-weight:600}
nav a.brand{margin-right:auto}
h1{font-size:2rem;line-height:1.2;margin:36px 0 8px}
h2{margin-top:36px;line-height:1.3}
a{color:var(--accent)}
.lead,.meta{color:var(--muted)}
table{border-collapse:collapse;width:100%;margin:16px 0;font-size:.95rem}
th,td{border:1px solid var(--line);padding:8px 10px;text-align:left;vertical-align:top}
th{background:var(--card)}
.cta{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:20px;margin:40px 0}
.btn{display:inline-block;background:var(--accent);color:#fff!important;text-decoration:none;padding:10px 16px;border-radius:8px;font-weight:600}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:16px;margin:20px 0}
.card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:18px;display:flex;flex-direction:column}
.card h3{margin:0 0 6px;font-size:1.05rem}.card p{color:var(--muted);flex:1;margin:0 0 12px;font-size:.95rem}
.vol{font-size:.78rem;text-transform:uppercase;letter-spacing:.06em;color:var(--muted)}
footer{border-top:1px solid var(--line);margin-top:48px;padding:24px 0 48px;color:var(--muted);font-size:.85rem}
fieldset{border:1px solid var(--line);border-radius:12px;padding:14px 16px;margin:14px 0;background:var(--card)}
legend{font-weight:600;padding:0 6px}
label{display:block;padding:6px 0;cursor:pointer}
input[type=radio],input[type=checkbox]{margin-right:8px}
.bar{height:12px;background:var(--line);border-radius:6px;overflow:hidden}
.bar>span{display:block;height:100%;background:var(--accent)}
button.btn{border:0;cursor:pointer;font:inherit;font-weight:600}
.result{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:20px;margin:24px 0}
.row{display:grid;grid-template-columns:1fr 3fr auto;gap:10px;align-items:center;margin:8px 0}
@media(max-width:560px){.row{grid-template-columns:1fr}}
.note{color:var(--muted);font-size:.9rem}
@media print{nav,footer,.noprint{display:none!important}}
"""
NAV = ('<nav><div class="wrap"><a class="brand" href="/">KushalGrid Press</a>'
       '<a href="/tools.html">Free Tools</a><a href="/articles.html">Articles</a>'
       '<a href="/#books">Books</a></div></nav>')
FOOT = ('<footer><div class="wrap">&copy; 2026 KushalGrid Press. Our ebooks are available exclusively on Amazon Kindle; '
        'buttons link to Amazon product pages. Articles and tools on this site are original educational content and are '
        'not excerpts from the books. Amazon and Kindle are trademarks of Amazon.com, Inc. or its affiliates.</div></footer>')
CTA = ('<div class="cta"><strong>Go deeper with the full series</strong><p>The Identity &amp; Access Management '
       'Architecture Series covers these topics in depth, with architecture patterns and exam-focused review.</p>'
       '<a class="btn" href="/#books">Buy the books on Amazon</a></div>')


def esc(s):
    return html.escape(s, quote=True)


def amazon(asin):
    return "https://www.amazon.com/dp/" + asin


def book_cta(key):
    vol, title, _d, asin = BOOKS[key]
    return ('<div class="cta"><strong>Go deeper</strong><p>This topic is covered in depth in '
            '<a href="%s" rel="noopener" target="_blank">%s</a> (%s of the Identity &amp; Access Management '
            'Architecture Series), available on Amazon Kindle.</p>'
            '<a class="btn" href="%s" rel="noopener" target="_blank">Buy on Amazon</a> '
            '<a href="/#books">See the whole series</a></div>' % (amazon(asin), esc(title), vol, amazon(asin)))


def page(path, title, desc, body, extra=""):
    url = BASE + ("/" if path == "index.html" else "/" + path)
    with open(path, "w", encoding="utf-8") as f:
        f.write(f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:url" content="{url}">
<link rel="stylesheet" href="/style.css">{extra}</head>
<body>{NAV}<main class="wrap">{body}</main>{FOOT}</body></html>""")
    return url


def card(vol, title, desc, asin):
    return (f'<article class="card"><span class="vol">{esc(vol)}</span><h3>{esc(title)}</h3><p>{esc(desc)}</p>'
            f'<a class="btn" href="{amazon(asin)}" rel="noopener" target="_blank" '
            f'aria-label="Buy {esc(title)} on Amazon">Buy on Amazon</a></article>')


def link_card(fn, title, desc, label):
    return (f'<article class="card"><h3><a href="/{fn}">{esc(title)}</a></h3><p>{esc(desc)}</p>'
            f'<a href="/{fn}">{label} &rarr;</a></article>')


# ---------- articles ----------
def load_article(path):
    text = open(path, encoding="utf-8").read()
    head, _, body = text.partition("\n---\n")
    meta = {}
    for line in head.splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip()
    meta["slug"] = os.path.splitext(os.path.basename(path))[0][len("src-article-"):]
    meta["body"] = body.strip()
    meta["date_obj"] = datetime.date.fromisoformat(meta["date"])
    return meta


articles = [load_article(p) for p in glob.glob("src-article-*.html")]
published = sorted([a for a in articles if a["date_obj"] <= TODAY],
                   key=lambda a: a["date_obj"], reverse=True)
queued = sorted([a for a in articles if a["date_obj"] > TODAY], key=lambda a: a["date_obj"])

open("style.css", "w").write(CSS)
urls = []  # (url, lastmod)

for a in published:
    fn = a["slug"] + ".html"
    ld = '<script type="application/ld+json">' + json.dumps({
        "@context": "https://schema.org", "@type": "Article", "headline": a["title"],
        "description": a["description"],
        "author": {"@type": "Organization", "name": "KushalGrid Press"},
        "datePublished": a["date"], "dateModified": a["date"],
        "mainEntityOfPage": BASE + "/" + fn}) + "</script>"
    body = (f"<h1>{esc(a['title'])}</h1><p class='meta'>By KushalGrid Prep Team &middot; {a['date']}</p>"
            f"{a['body']}{book_cta(a.get('book', 'v1'))}")
    urls.append((page(fn, a["title"] + " | KushalGrid Press", a["description"], body, ld), a["date"]))

latest = published[0]["date"] if published else TODAY.isoformat()
article_cards = "".join(link_card(a["slug"] + ".html", a["title"], a["description"], "Read article") for a in published)
tool_cards = "".join(link_card(fn, t, d, "Open tool") for fn, t, d, _f, _c in TOOLS)

urls.append((page("articles.html", "IAM Articles and Guides | KushalGrid Press",
                  "Free guides on identity and access management architecture: OAuth, OIDC, SAML, RBAC, ABAC, PAM, lifecycle, directory services and Zero Trust.",
                  f"<h1>IAM Articles and Guides</h1><p class='lead'>Free, practical explanations of identity and access management concepts.</p><div class='grid'>{article_cards}</div>{CTA}"),
             latest))

# ---------- tools ----------
for fn, t, d, frag, with_cta in TOOLS:
    body = open(frag, encoding="utf-8").read()
    ld = '<script type="application/ld+json">' + json.dumps({
        "@context": "https://schema.org", "@type": "WebApplication", "name": t, "description": d,
        "applicationCategory": "BusinessApplication", "operatingSystem": "Any", "url": BASE + "/" + fn,
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
        "publisher": {"@id": BASE + "/#org"}}) + "</script>"
    urls.append((page(fn, t + " | KushalGrid Press", d, body + (CTA if with_cta else ""), ld), "2026-12-02"))
urls.append((page("tools.html", "Free IAM Tools | KushalGrid Press",
                  "Free identity and access management tools: access control model picker, IAM maturity self-assessment and leaver access checklist.",
                  f"<h1>Free IAM Tools</h1><p class='lead'>Interactive tools that run in your browser. Nothing you enter is stored or sent anywhere.</p><div class='grid'>{tool_cards}</div>{CTA}"),
             "2026-12-02"))

# ---------- home ----------
books = "".join(card(v, t, d, a) for v, t, d, a in BOOKS.values())
comps = "".join(card(*c) for c in COMPANIONS)
latest_cards = "".join(link_card(a["slug"] + ".html", a["title"], a["description"], "Read article") for a in published[:6])
home_ld = '<script type="application/ld+json">' + json.dumps({
    "@context": "https://schema.org",
    "@graph": [{"@type": "Organization", "@id": BASE + "/#org", "name": "KushalGrid Press", "url": BASE + "/"},
               {"@type": "WebSite", "url": BASE + "/", "name": "KushalGrid Press", "publisher": {"@id": BASE + "/#org"}}]}) + "</script>"
home = f"""<h1>Identity &amp; Access Management, Explained</h1>
<p class="lead">Practical IAM architecture guides and certification-prep ebooks by the KushalGrid Prep Team.</p>
<h2 id="books">The IAM Architecture Series (Kindle)</h2>
<p>Seven Kindle ebooks, sold exclusively on Amazon.</p>
<div class="grid">{books}</div>
<h2>Practitioner's Companions</h2><p>Workbooks with exam-style questions and answer keys, designed to be used alongside the main volumes.</p><div class="grid">{comps}</div>
<h2>Free tools</h2><div class="grid">{tool_cards}</div>
<h2>Free articles</h2><div class="grid">{latest_cards}</div>
<p><a href="/articles.html">All articles &rarr;</a></p>"""
urls.append((page("index.html", "KushalGrid Press | IAM Architecture Guides and Ebooks",
                  "Free identity and access management guides and tools plus the IAM Architecture Series on Amazon Kindle by KushalGrid Prep Team.",
                  home, home_ld), latest))

# ---------- misc ----------
page("404.html", "Page not found | KushalGrid Press", "Page not found.",
     '<h1>Page not found</h1><p><a href="/">Back to KushalGrid Press</a></p>')
open("robots.txt", "w").write(f"User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n")
with open("sitemap.xml", "w") as f:
    f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
    for u, d in urls:
        if u.endswith("404.html"):
            continue
        f.write(f"<url><loc>{u}</loc><lastmod>{d}</lastmod></url>\n")
    f.write("</urlset>\n")

print(f"Built for {TODAY}: {len(published)} published, {len(queued)} queued.")
for a in queued:
    print("  queued:", a["date"], a["slug"])
