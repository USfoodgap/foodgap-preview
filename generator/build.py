#!/usr/bin/env python3
"""Static site generator for the The Food Gap preview.

Usage:
  python3 generator/build.py              # preview build (noindex, preview origin)
  python3 generator/build.py --production # switchover build (index, www.foodgapusa.com)
Output: ./site  (repo root of the deploy)
"""
import json, re, os, sys, math, shutil, html, csv, io, datetime
sys.path.insert(0, os.path.dirname(__file__))
import content as C

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROD = "--production" in sys.argv
INCLUDE_DRAFTS = not PROD  # draft stories stay off the live site until Brian approves
OUT = os.path.join(ROOT, "site")
if PROD:
    ORIGIN, BASE, ROBOTS = "https://www.foodgapusa.com", "", "index,follow"
else:
    ORIGIN = os.environ.get("FG_ORIGIN", "https://usfoodgap.github.io")
    BASE = os.environ.get("FG_BASE", "/foodgap-preview")
    ROBOTS = "noindex,nofollow"
SITE = ORIGIN + BASE
TODAY = datetime.date.today().isoformat()  # box clock is America/Chicago
LIVE_MAP = BASE + "/"
BRAND = "The Food Gap"
FOUNDER = "Chris H"
CONTACT = "foodgap-feedback@agentmail.to"
REPO_URL = "https://github.com/USfoodgap/foodgapusa"
GOATCOUNTER_CODE = os.environ.get("FG_GOATCOUNTER_CODE", "foodgapusa").strip() or "foodgapusa"

esc = lambda s: html.escape(str(s), quote=True)
def slug(x): return re.sub(r"[^a-z0-9]+", "-", x.lower().replace("&", "and").replace("'", "")).strip("-")
def fmt(n): return "{:,}".format(int(round(n)))
def pct(v): return "n/a" if v is None else ("%.1f%%" % v)
def money(v): return "n/a" if v is None else "$" + fmt(v)

# ---------- data ----------
src = open(os.path.join(ROOT, "data-source", "data.js")).read()
dec = json.JSONDecoder()
def grab(name):
    i = src.index("window.%s = " % name) + len("window.%s = " % name)
    return dec.raw_decode(src, i)[0]
US = grab("US_DATA"); NAT_SEV = grab("US_NATIONAL"); SPEND = grab("US_SPEND"); MEDINC = grab("US_MEDINC")
USX = grab("USA_EXTRA"); META = grab("META")

TIER_LABEL = {"critical": "Very high", "severe": "High", "moderate": "Moderate", "minor": "Low"}
TIER_ORDER = ["critical", "severe", "moderate", "minor"]
def rate_to_tier(r):
    if r is None: return "moderate"
    return "critical" if r >= 59 else "severe" if r >= 48 else "moderate" if r >= 39 else "minor"

def centroid(geom):
    pts = []
    polys = geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]
    best = max(polys, key=lambda p: len(p[0]))
    pts = best[0]
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    return (sum(xs) / len(xs), sum(ys) / len(ys))

counties = []
for f in US["features"]:
    p = dict(f["properties"])
    p["slug"] = slug(p["name"]); p["st"] = p["state"].lower()
    p["url"] = "%s/counties/%s/%s/" % (BASE, p["st"], p["slug"])
    p["path"] = "counties/%s/%s/" % (p["st"], p["slug"])
    p["c"] = centroid(f["geometry"])
    counties.append(p)
assert len({c["path"] for c in counties}) == len(counties), "slug collision"

states = {}
for p in counties:
    S = states.setdefault(p["province"], dict(name=p["province"], abbr=p["state"], counties=[], people_affected=0,
            population=0, stores=0, num_deserts=0, rw=0, rp=0, rs=0, rn=0, iw=0, ip=0, gw=0, gp=0))
    S["counties"].append(p)
    S["people_affected"] += p["people_affected"] or 0; S["population"] += p["population"] or 0
    S["stores"] += p["stores"] or 0; S["num_deserts"] += p["num_deserts"] or 0
    if p["rate"] is not None:
        S["rs"] += p["rate"]; S["rn"] += 1
        if p["population"]: S["rw"] += p["rate"] * p["population"]; S["rp"] += p["population"]
    if p["median_income"] is not None and p["population"]: S["iw"] += p["median_income"] * p["population"]; S["ip"] += p["population"]
    if p["grocery_weekly"] is not None and p["population"]: S["gw"] += p["grocery_weekly"] * p["population"]; S["gp"] += p["population"]
for S in states.values():
    S["rate"] = round(S["rw"] / S["rp"]) if S["rp"] else (round(S["rs"] / S["rn"]) if S["rn"] else None)
    S["tier"] = rate_to_tier(S["rate"])
    S["median_income"] = round(S["iw"] / S["ip"]) if S["ip"] else None
    S["grocery_weekly"] = round(S["gw"] / S["gp"]) if S["gp"] else None
    S["slug"] = slug(S["name"]); S["url"] = "%s/states/%s/" % (BASE, S["slug"])
    S["counties"].sort(key=lambda c: (-(c["rate"] or 0), c["name"]))
    S["county_count"] = len(S["counties"])
    S["tiers"] = {t: sum(1 for c in S["counties"] if c["tier"] == t) for t in TIER_ORDER}
STATES = sorted(states.values(), key=lambda s: s["name"])
for i, S in enumerate(sorted(STATES, key=lambda s: -s["people_affected"])): S["rank_people"] = i + 1
for i, S in enumerate(sorted(STATES, key=lambda s: -s["county_count"])): S["rank_counties"] = i + 1

by_rate = sorted(counties, key=lambda c: (-(c["rate"] or 0), -(c["people_affected"] or 0)))
for i, c in enumerate(by_rate): c["rank_rate"] = i + 1
by_people = sorted(counties, key=lambda c: -(c["people_affected"] or 0))
for i, c in enumerate(by_people): c["rank_people"] = i + 1
for S in STATES:
    for i, c in enumerate(S["counties"]): c["state_rank"] = i + 1

def nearest(c, k=6):
    lat = math.radians(c["c"][1])
    d = []
    for o in counties:
        if o is c: continue
        dx = (o["c"][0] - c["c"][0]) * math.cos(lat); dy = o["c"][1] - c["c"][1]
        d.append((dx * dx + dy * dy, o))
    d.sort(key=lambda t: t[0])
    return [o for _, o in d[:k]]

TOTAL_PEOPLE = META["people_affected"]; TRACTS = META["tract_count"]
assert sum(c["people_affected"] or 0 for c in counties) == TOTAL_PEOPLE
assert sum(c["num_deserts"] or 0 for c in counties) == TRACTS, sum(c["num_deserts"] or 0 for c in counties)
N_COUNTIES = len(counties); N_STATES = len(STATES)

# ---------- templates ----------
CSS = open(os.path.join(ROOT, "generator", "style.css")).read()


def analytics_tags():
    """Cookie-free GoatCounter snippet plus outbound and download click events.

    Counts only on www.foodgapusa.com. Preview, GitHub Pages project URLs, and
    localhost set no_onload/no_events before count.js runs so visits are not sent.
    """
    endpoint = "https://%s.goatcounter.com/count" % html.escape(GOATCOUNTER_CODE, quote=True)
    js = open(os.path.join(os.path.dirname(__file__), "analytics.js")).read()
    # Config script is not async so it runs before count.js (which is async).
    cfg = (
        '<script>window.goatcounter=window.goatcounter||{};'
        'window.goatcounter.no_onload=location.hostname!=="www.foodgapusa.com";'
        'window.goatcounter.no_events=location.hostname!=="www.foodgapusa.com";'
        '</script>\n'
    )
    return (
        cfg +
        '<script data-goatcounter="%s" async src="https://gc.zgo.at/count.js"></script>\n'
        '<script>%s</script>\n' % (endpoint, js)
    )

def jsonld(obj): return '<script type="application/ld+json">%s</script>' % json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")

def breadcrumb_ld(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": ORIGIN + u} for i, (n, u) in enumerate(items)]}

def crumbs_html(items):
    parts = []
    for i, (n, u) in enumerate(items):
        parts.append('<a href="%s">%s</a>' % (u, esc(n)) if i < len(items) - 1 else '<span aria-current="page">%s</span>' % esc(n))
    return '<nav class="crumbs" aria-label="Breadcrumb">%s</nav>' % " <span aria-hidden=\"true\">›</span> ".join(parts)

NAV = [("Map", "/"), ("States", "/states/"), ("Stories", "/stories/"), ("FAQ", "/faq/"), ("Data", "/data/"), ("About", "/about/")]

def page(path, title, desc, body, ld=None, og_type="website", crumbs=None, extra_head=""):
    url = SITE + "/" + path
    lds = "".join(jsonld(x) for x in (ld or []))
    if crumbs: lds += jsonld(breadcrumb_ld(crumbs))
    nav = "".join('<a href="%s%s">%s</a>' % (BASE, u, n) for n, u in NAV)
    banner = "" if PROD else '<div class="preview-banner" role="note">Preview for review only. Not public, not indexed. The live site is <a href="https://www.foodgapusa.com/">foodgapusa.com</a>.</div>'
    doc = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="robots" content="{ROBOTS}">
<link rel="canonical" href="{url}">
<meta property="og:site_name" content="{BRAND}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:type" content="{og_type}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/og-image.png">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta property="og:image:alt" content="The Food Gap: food-desert data for every U.S. county with food-desert tracts">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0b0f14">
<link rel="icon" href="{BASE}/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{BASE}/apple-touch-icon.png">
<style>{CSS}</style>
{extra_head}{lds}
{analytics_tags()}</head>
<body>
<a class="skip" href="#main">Skip to content</a>
{banner}
<header class="site"><div class="wrap hdr">
<a class="brand" href="{BASE}/"><img src="{BASE}/favicon.svg" alt="" width="28" height="28"> <span>The Food Gap<b>.</b></span></a>
<nav class="top" aria-label="Main">{nav}</nav>
</div></header>
<main id="main" class="wrap">
{crumbs_html(crumbs) if crumbs else ""}
{body}
</main>
<footer class="site"><div class="wrap">
<p><b>{BRAND}</b> maps food-desert severity in {N_COUNTIES:,} U.S. counties using USDA, CDC, Census and BLS public data. Independent project by {FOUNDER}; not an official government product.</p>
<p class="fl"><a href="{BASE}/about/">About</a> · <a href="{BASE}/data/">Data &amp; methodology</a> · <a href="{BASE}/faq/">FAQ</a> · <a href="{BASE}/stories/">Stories</a> · <a href="{BASE}/privacy/">Privacy</a> · <a href="{BASE}/">Interactive map</a></p>
</div></footer>
</body>
</html>
"""
    dest = os.path.join(OUT, path, "index.html") if not path.endswith(".html") else os.path.join(OUT, path)
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    with open(dest, "w") as fh: fh.write(doc)
    PAGES.append(path)

PAGES = []

def tier_badge(t, rate=None):
    lab = TIER_LABEL[t]
    r = "" if rate is None else " · %d/100" % rate
    return '<span class="tier t-%s">%s%s</span>' % (t, lab, r)

def bar(v, lo, hi, nat=None, cls=""):
    if v is None: return ""
    w = max(0, min(100, (v - lo) / (hi - lo) * 100))
    m = "" if nat is None else '<i style="left:%.1f%%" title="U.S."></i>' % max(0, min(100, (nat - lo) / (hi - lo) * 100))
    return '<span class="bar %s" aria-hidden="true"><b style="width:%.1f%%"></b>%s</span>' % (cls, w, m)

def county_table(rows, show_state=False, caption=""):
    h = ['<div class="tblwrap"><table class="data"><caption>%s</caption><thead><tr><th scope="col">#</th><th scope="col">County</th>%s<th scope="col">Severity</th><th scope="col" class="n">Food-desert tracts</th><th scope="col" class="n">People with low food access</th></tr></thead><tbody>' % (esc(caption), '<th scope="col">State</th>' if show_state else "")]
    for i, c in enumerate(rows):
        h.append('<tr><td>%d</td><th scope="row"><a href="%s">%s</a></th>%s<td>%s</td><td class="n">%s</td><td class="n">%s</td></tr>' % (
            i + 1, c["url"], esc(c["name"]), ('<td>%s</td>' % c["state"]) if show_state else "", tier_badge(c["tier"], c["rate"]),
            fmt(c["num_deserts"]), fmt(c["people_affected"])))
    h.append("</tbody></table></div>")
    return "".join(h)

# Tile grid for states (col,row)
GRID = {"AK":(0,0),"ME":(10,0),"VT":(9,1),"NH":(10,1),"WA":(0,2),"ID":(1,2),"MT":(2,2),"ND":(3,2),"MN":(4,2),"IL":(5,2),"WI":(6,2),"MI":(7,2),"NY":(8,2),"RI":(9,2),"MA":(10,2),
"OR":(0,3),"NV":(1,3),"WY":(2,3),"SD":(3,3),"IA":(4,3),"IN":(5,3),"OH":(6,3),"PA":(7,3),"NJ":(8,3),"CT":(9,3),
"CA":(0,4),"UT":(1,4),"CO":(2,4),"NE":(3,4),"MO":(4,4),"KY":(5,4),"WV":(6,4),"VA":(7,4),"MD":(8,4),"DE":(9,4),
"AZ":(1,5),"NM":(2,5),"KS":(3,5),"AR":(4,5),"TN":(5,5),"NC":(6,5),"SC":(7,5),"DC":(8,5),
"OK":(3,6),"LA":(4,6),"MS":(5,6),"AL":(6,6),"GA":(7,6),"HI":(0,7),"TX":(3,7),"FL":(8,7)}
def tile_map(highlight=None):
    by = {S["abbr"]: S for S in STATES}
    cells = []
    for ab, (x, y) in GRID.items():
        S = by.get(ab)
        if not S: continue
        cls = "t-" + S["tier"] + (" hl" if ab == highlight else "")
        cells.append('<a href="%s" class="%s" style="grid-column:%d;grid-row:%d" title="%s: %s severity (%s/100), %s counties"><span>%s</span></a>' % (
            S["url"], cls, x + 1, y + 1, esc(S["name"]), TIER_LABEL[S["tier"]], S["rate"], S["county_count"], ab))
    legend = "".join('<span><i class="t-%s"></i>%s</span>' % (t, TIER_LABEL[t]) for t in TIER_ORDER)
    return '<figure class="tiles"><div class="tilegrid" role="list">%s</div><figcaption>States shaded by population-weighted average severity of their counties with food-desert tracts. <span class="legend">%s</span></figcaption></figure>' % ("".join(cells), legend)

# ---------- pages ----------
def build_home():
    """Home = the live site's interactive map (v2.8 build), plus server-rendered content below it."""
    M = os.path.join(ROOT, "map-src")
    t = open(os.path.join(M, "index.html")).read()
    def sub(old, new, count=1):
        nonlocal t
        n = t.count(old)
        assert n == count, (old[:60], n)
        t = t.replace(old, new)
    # --- head ---
    i0 = t.index("<title>"); i1 = t.index("\n", t.index('<meta name="twitter:image"'))
    title = "Food deserts in the United States · The Food Gap"
    desc = "A county map of food-desert severity for %s U.S. counties, with a full page for every state and county. About %s people with low food access, from the USDA Food Access Research Atlas (2019) and related public data." % (fmt(N_COUNTIES), fmt(TOTAL_PEOPLE))
    head = f'''<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}" />
<meta name="robots" content="{ROBOTS}" />
<link rel="canonical" href="{SITE}/" />
<meta property="og:site_name" content="{BRAND}" />
<meta property="og:title" content="{esc(title)}" />
<meta property="og:description" content="{esc(desc)}" />
<meta property="og:type" content="website" />
<meta property="og:url" content="{SITE}/" />
<meta property="og:image" content="{SITE}/og-image.png" />
<meta property="og:image:alt" content="The Food Gap: food-desert severity across the United States" />
<meta property="og:image:width" content="1200" />
<meta property="og:image:height" content="630" />
<meta name="twitter:card" content="summary_large_image" />
<meta name="twitter:image" content="{SITE}/og-image.png" />'''
    t = t[:i0] + head + t[i1:]
    ld = [{"@context": "https://schema.org", "@type": "WebSite", "name": BRAND, "url": SITE + "/",
           "description": "Interactive food-desert severity map and data for %d U.S. counties, built on USDA Food Access Research Atlas and related public data." % N_COUNTIES},
          {"@context": "https://schema.org", "@type": "Organization", "name": BRAND, "url": SITE + "/", "logo": SITE + "/apple-touch-icon.png",
           "founder": {"@type": "Person", "name": FOUNDER}, "email": CONTACT},
          {"@context": "https://schema.org", "@type": "Dataset", "name": "The Food Gap: food-desert indicators for %d U.S. counties" % N_COUNTIES,
           "description": "County-level food-desert severity index, tract counts and people with low food access for U.S. counties that contain USDA low-income, low-access census tracts.",
           "url": SITE + "/", "isAccessibleForFree": True, "license": "https://creativecommons.org/publicdomain/zero/1.0/",
           "creator": {"@type": "Organization", "name": BRAND, "url": SITE + "/"}, "temporalCoverage": "2019/2024",
           "spatialCoverage": {"@type": "Place", "name": "United States"},
           "isBasedOn": "https://www.ers.usda.gov/data-products/food-access-research-atlas/",
           "distribution": [{"@type": "DataDownload", "encodingFormat": "text/csv", "contentUrl": SITE + "/data/the-food-gap-counties.csv"}]}]
    sub("html,body{margin:0;height:100%;overflow:hidden;", "html,body{margin:0;")
    bnr = "0px" if PROD else "30px"
    extra_css = """
  :root{--bnr:%s}
  .fg-banner{height:30px;line-height:30px;overflow:hidden;white-space:nowrap;text-overflow:ellipsis;background:#3a2a05;color:#ffe2a3;font-size:13px;text-align:center;padding:0 10px}
  .fg-banner a{color:#ffd27a}
  .fg-app{position:relative;height:calc(100vh - var(--bnr));height:calc(100dvh - var(--bnr));overflow:hidden;transform:translateZ(0)}
  header .fg-nav,.header-actions .fg-nav,.right-col .fg-nav{text-decoration:none;display:inline-flex;align-items:center}
  .fg-more{position:absolute;z-index:5;left:50%%;bottom:24px;transform:translateX(-50%%);background:rgba(18,24,31,.92);border:1px solid var(--line);color:var(--text);border-radius:99px;padding:8px 14px;font-size:13px;text-decoration:none}
  .fg-full{display:block;margin:12px 0 4px;padding:10px 12px;border:1px solid var(--accent);border-radius:9px;color:#ffb59c;text-decoration:none;font-weight:600}
  .fg-full:hover{background:rgba(240,86,46,.12)}
  @media (max-width:640px){
    header .fg-nav,.header-actions .fg-nav,.right-col .fg-nav{display:none}
    .fg-more{display:none}
    .fg-app{height:calc(100vh - var(--bnr) - 56px);height:calc(100dvh - var(--bnr) - 56px)}
  }
  .fg-below{background:#0b0f14;color:#e7edf3;font:16px/1.6 var(--sans)}
  .fg-below .w{max-width:1040px;margin:0 auto;padding:22px 18px 30px}
  .fg-below a{color:#ffb59c}
  .fg-peek{display:block;text-align:center;padding:16px;background:#12181f;border-bottom:1px solid var(--line);color:#e7edf3!important;text-decoration:none;font-weight:600}
  .fg-below h1{font-size:clamp(26px,4.5vw,38px);line-height:1.15;margin:8px 0 10px}
  .fg-below h2{font-size:21px;margin:30px 0 10px}
  .fg-below .lede{font-size:18px;color:#c9d3dd;max-width:780px}
  .fg-stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin:16px 0}
  .fg-stats div,.fg-card,.fg-feature{background:#12181f;border:1px solid var(--line);border-radius:12px;padding:12px 14px}
  .fg-stats b{display:block;font-size:26px;line-height:1.1}.fg-stats span{font-size:13px;color:var(--muted)}
  .fg-feature{display:grid;grid-template-columns:1fr auto;gap:18px;align-items:center;margin:22px 0;padding:18px 20px}
  .fg-feature .big{font-size:60px;line-height:1;color:var(--accent);font-weight:700;text-align:center}.fg-feature .big span{display:block;font-size:12px;color:var(--muted);font-weight:400}
  .fg-eyebrow{text-transform:uppercase;letter-spacing:.07em;font-size:12px;font-weight:700;color:#ff8a65;margin:0}
  .fg-links{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:10px}
  .fg-links a,.fg-card{display:block;text-decoration:none;color:#e7edf3!important}
  .fg-links a{background:#12181f;border:1px solid var(--line);border-radius:10px;padding:12px 14px}.fg-links a b{display:block}.fg-links a span{font-size:13px;color:var(--muted)}
  .fg-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:10px}
  .fg-card b{display:block;font-size:17px;line-height:1.25;margin:4px 0}.fg-card span.d{font-size:14px;color:var(--muted)}
  .fg-two{display:grid;grid-template-columns:1fr 1fr;gap:24px}
  .fg-below table{width:100%%;border-collapse:collapse;font-size:14.5px}.fg-below th,.fg-below td{padding:7px 8px;border-top:1px solid var(--line);text-align:left}
  .fg-below thead th{color:var(--muted);font-size:12.5px;font-weight:600;border-top:0}.fg-below td.n{text-align:right;font-variant-numeric:tabular-nums}
  .fg-states{columns:4 160px;font-size:14.5px;padding:0;list-style:none}.fg-states li{margin:2px 0}
  .fg-foot{border-top:1px solid var(--line);margin-top:30px;padding-top:14px;font-size:14px;color:var(--muted)}
  @media (max-width:700px){.fg-two{grid-template-columns:1fr}.fg-feature{grid-template-columns:1fr}}
""" % bnr
    sub("</style>\n</head>", extra_css + "</style>\n" + "".join(jsonld(x) for x in ld) + "\n" + analytics_tags() + "</head>")
    banner = "" if PROD else '<div class="fg-banner" role="note">Preview for review only. Not public, not indexed. Live site: <a href="https://www.foodgapusa.com/">foodgapusa.com</a></div>\n'
    sub("<body>\n", "<body>\n" + banner + '<div class="fg-app" id="fg-app">\n')
    sub("The briefing, privacy, licence, and launch documents remain available in this release package.",
        'Every state and county also has its own page: <a href="states/">browse by state</a>, or read the <a href="stories/">stories</a>, <a href="faq/">FAQ</a> and <a href="data/">data notes</a>.')
    nav = ''.join('  <a class="btn-ghost fg-nav" href="%s">%s</a>\n' % (u, n) for n, u in [("States", "states/"), ("Stories", "stories/"), ("FAQ", "faq/")])
    sub('  <button class="btn-ghost" id="us-csv-btn" aria-label="Download US CSV">Download CSV</button>\n  </div>',
        '  <button class="btn-ghost" id="us-csv-btn" aria-label="Download US CSV">Download CSV</button>\n' + nav + '  </div>')
    sub('href="PRIVACY.md"', 'href="privacy/"', 2)
    assert t.count(' · ' + FOUNDER + '</span>') >= 2  # map-src credit line pre-set to the founder short name
    # map panel -> static pages
    sub('window.addEventListener("DOMContentLoaded",function(){\n',
        'function fgSlug(x){return String(x).toLowerCase().replace(/&/g,"and").replace(/\'/g,"").replace(/[^a-z0-9]+/g,"-").replace(/^-+|-+$/g,"");}\n'
        'window.addEventListener("DOMContentLoaded",function(){\n')
    sub("""'<div class="narrative">'+narr+'</div><div class="section-t">'+tr("numbers")""",
        """'<div class="narrative">'+narr+'</div><a class="fg-full" id="fg-full-link" href="states/'+fgSlug(S.name)+'/">Full '+esc(S.name)+' page: every county ranked →</a><div class="section-t">'+tr("numbers")""")
    sub("""'<div class="narrative">'+narr+spendLine+'</div><div class="section-t">'+tr("numbers")""",
        """'<div class="narrative">'+narr+spendLine+'</div><a class="fg-full" id="fg-full-link" href="counties/'+String(p.state).toLowerCase()+'/'+fgSlug(p.name)+'/">Full county page for '+esc(displayName)+' →</a><div class="section-t">'+tr("numbers")""")
    # close app, add server-rendered content
    def tbl(rows, cap):
        h = ''.join('<tr><td><a href="%s">%s</a>, %s</td><td class="n">%d</td><td class="n">%s</td></tr>' % (
            c["url"][len(BASE) + 1:], esc(c["name"]), c["state"], c["rate"], fmt(c["people_affected"])) for c in rows)
        return '<table><caption class="sr-only">%s</caption><thead><tr><th>County</th><th class="n">Severity</th><th class="n">People with low food access</th></tr></thead><tbody>%s</tbody></table>' % (cap, h)
    rel = lambda u: u[len(BASE) + 1:]
    cards = ''.join('<a class="fg-card" href="stories/%s/"><p class="fg-eyebrow">%s</p><b>%s</b><span class="d">%s</span></a>' % (s["slug"], esc(s["kicker"]), esc(s["title"]), esc(s["dek"])) for s in C.STORIES)
    stl = ''.join('<li><a href="%s">%s</a></li>' % (rel(S["url"]), esc(S["name"])) for S in STATES)
    below = f'''</div>
<section class="fg-below" id="explore" aria-label="About this map">
<a class="fg-peek" href="#explore">Explore states, stories and data ↓</a>
<div class="w">
<h1>Food deserts in America, county by county</h1>
<p class="lede">The map above shades the <strong>{N_COUNTIES:,}</strong> U.S. counties that contain at least one food-desert census tract in the USDA Food Access Research Atlas (2019). Together they hold <strong>{fmt(TOTAL_PEOPLE)}</strong> people with low food access across <strong>{TRACTS:,}</strong> low-income, low-access tracts in 50 states and DC. Click any county or state on the map, or open its full page below.</p>
<div class="fg-stats">
<div><b>{N_COUNTIES:,}</b><span>counties with food-desert tracts</span></div>
<div><b>{fmt(TOTAL_PEOPLE)}</b><span>people with low food access</span></div>
<div><b>{TRACTS:,}</b><span>food-desert census tracts</span></div>
<div><b>{NAT_SEV}/100</b><span>average county severity</span></div>
</div>
<div class="fg-feature"><div><p class="fg-eyebrow">Story · Dallas County</p><h2 style="margin:4px 0 6px"><a href="stories/75210/">17.2 years apart: ZIP 75210 and ZIP 75205</a></h2>
<p>Life expectancy in South Dallas's 75210 is <strong>67.8 years</strong>. In Highland Park's 75205 it is <strong>85.0</strong>, according to the Dallas County 2025 Community Health Needs Assessment. <a href="stories/75210/">Read the story</a> · <a href="counties/tx/dallas-county/">Dallas County data</a></p></div>
<div class="big">17.2<span>years between two Dallas ZIP codes</span></div></div>
<h2>Explore</h2>
<div class="fg-links">
<a href="states/"><b>States</b><span>All 50 states and DC, every county ranked</span></a>
<a href="stories/"><b>Stories</b><span>The people and places behind the numbers</span></a>
<a href="faq/"><b>FAQ</b><span>What a food desert is, and how this data works</span></a>
<a href="data/"><b>Data &amp; methodology</b><span>Sources, limits and a free CSV</span></a>
<a href="about/"><b>About</b><span>Who makes The Food Gap</span></a>
</div>
<h2>Stories</h2>
<div class="fg-cards">{cards}</div>
<div class="fg-two">
<section><h2>Most people with low food access</h2>{tbl(by_people[:10], "Top 10 counties by people with low food access")}</section>
<section><h2>Highest severity scores</h2>{tbl(by_rate[:10], "Top 10 counties by severity index")}</section>
</div>
<h2>Browse by state</h2>
<ul class="fg-states">{stl}</ul>
<div class="fg-foot"><p><b style="color:#e7edf3">{BRAND}</b> is an independent project by {FOUNDER}, built on USDA ERS Food Access Research Atlas (2019), USDA Food Environment Atlas, CDC USALEEP, U.S. Census and BLS public data. Not an official government product. Severity is a custom 0–100 index, not a published USDA county rate. Basemap © OpenFreeMap · OpenStreetMap contributors.</p>
<p><a href="about/">About</a> · <a href="data/">Data &amp; methodology</a> · <a href="faq/">FAQ</a> · <a href="privacy/">Privacy</a> · <a href="mailto:{CONTACT}">{CONTACT}</a></p></div>
</div>
</section>
<script src="data.js?v=5" defer></script>'''
    sub('<div class="fb-toast" id="fb-toast" role="status" aria-live="polite"></div>\n<script src="data.js?v=5" defer></script>',
        '<div class="fb-toast" id="fb-toast" role="status" aria-live="polite"></div>\n<a class="fg-more" href="#explore">States, stories &amp; data ↓</a>\n' + below)
    assert "Householder" not in t
    open(os.path.join(OUT, "index.html"), "w").write(t)
    for f in ["data.js", "maplibre-gl.js", "maplibre-gl.css", "zips.js", "places.js", "county-names.js"]:
        shutil.copy(os.path.join(M, f), os.path.join(OUT, f))
    PAGES.append("")


def build_states_index():
    rows = "".join('<tr><th scope="row"><a href="%s">%s</a></th><td>%s</td><td class="n">%d</td><td class="n">%s</td><td class="n">%s</td></tr>' % (
        S["url"], esc(S["name"]), tier_badge(S["tier"], S["rate"]), S["county_count"], fmt(S["num_deserts"]), fmt(S["people_affected"])) for S in STATES)
    body = f"""<h1>Food deserts by state</h1>
<p class="lede">Pick a state to see every county with food-desert tracts, ranked by severity.</p>
{tile_map()}
<div class="tblwrap"><table class="data"><caption>{N_STATES} states and DC</caption><thead><tr><th scope="col">State</th><th scope="col">Average severity</th><th scope="col" class="n">Counties</th><th scope="col" class="n">Food-desert tracts</th><th scope="col" class="n">People with low food access</th></tr></thead><tbody>{rows}</tbody></table></div>
<div class="two">
<section><h2>Most people with low food access</h2>{county_table(by_people[:10], True, "Top 10 counties by people with low food access")}</section>
<section><h2>Highest severity scores</h2>{county_table(by_rate[:10], True, "Top 10 counties by severity index")}</section>
</div>"""
    page("states/", "Food deserts by state · The Food Gap",
         "Food-desert severity, counties, tracts and people with low food access for all 50 states and DC, from the USDA Food Access Research Atlas (2019).",
         body, crumbs=[("Home", BASE + "/"), ("States", BASE + "/states/")])

def state_sentence(S):
    top = S["counties"][0]
    most = max(S["counties"], key=lambda c: c["people_affected"] or 0)
    s = (f"{S['name']} has {S['county_count']:,} {'county' if S['county_count']==1 else 'counties'} with food-desert census tracts in the USDA Food Access Research Atlas (2019), "
         f"containing {S['num_deserts']:,} low-income, low-access tracts and about {fmt(S['people_affected'])} people with low food access. ")
    if S["county_count"] > 1:
        s += (f"Its highest severity score is in {top['name']} ({top['rate']}/100), and the most people with low food access live in {most['name']} ({fmt(most['people_affected'])}). ")
    s += f"It ranks {ordinal(S['rank_people'])} of {N_STATES} for people with low food access and {ordinal(S['rank_counties'])} for number of affected counties."
    return s

def ordinal(n): return "%d%s" % (n, "th" if 10 <= n % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th"))

def faq_html(qa, heading="Frequently asked questions"):
    items = "".join('<section class="qa"><h3>%s</h3><p>%s</p></section>' % (esc(q), esc(a)) for q, a in qa)
    return '<div class="page-faq"><h2>%s</h2>%s</div>' % (esc(heading), items)

def faq_ld(qa):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qa]}

def county_faqs(c, S):
    qa = [(
        "How many food deserts are in %s, %s?" % (c["name"], c["state"]),
        "%s, %s has %s food-desert census %s in the USDA Food Access Research Atlas (2019), with about %s people with low food access."
        % (c["name"], c["state"], fmt(c["num_deserts"]), "tract" if c["num_deserts"] == 1 else "tracts", fmt(c["people_affected"])),
    )]
    if c["rate"] is not None:
        qa.append((
            "What is the food-desert severity score for %s, %s?" % (c["name"], c["state"]),
            "The custom severity index is %d out of 100 (%s). That ranks %s of %s affected counties in %s and %s of %s nationally. The average among U.S. counties with food-desert tracts is %d/100. This is a custom index from USDA Atlas tract indicators, not a published USDA county rate."
            % (c["rate"], TIER_LABEL[c["tier"]], ordinal(c["state_rank"]), fmt(S["county_count"]), S["name"],
               ordinal(c["rank_rate"]), fmt(N_COUNTIES), NAT_SEV),
        ))
    bits = []
    if c["poverty_rate"] is not None:
        bits.append("the poverty rate is %s (U.S. %s)" % (pct(c["poverty_rate"]), pct(USX["poverty"])))
    if c["median_income"] is not None:
        bits.append("median family income is %s (U.S. %s)" % (money(c["median_income"]), money(MEDINC)))
    if c["no_vehicle_share"] is not None:
        bits.append("the share of households with no vehicle is %s (U.S. %s)" % (pct(c["no_vehicle_share"]), pct(USX["no_vehicle"])))
    if bits:
        qa.append((
            "How does %s compare with the United States on income, poverty and vehicle access?" % c["name"],
            "In %s, %s." % (c["name"], "; ".join(bits)),
        ))
    year = c["pop_year"] or "year varies"
    qa.append((
        "Where does the data for %s come from?" % c["name"],
        "Food-desert tracts and the severity index come from the USDA ERS Food Access Research Atlas (2019). Population is a U.S. Census Bureau estimate (%s). Grocery store counts come from the USDA Food Environment Atlas. Life expectancy, where available, is from CDC USALEEP. Weekly grocery spend is a modeled estimate from the BLS Consumer Expenditure Survey (2024). See the data and methodology page for sources and limitations." % year,
    ))
    return qa

def state_faqs(S):
    top = S["counties"][0]
    most = max(S["counties"], key=lambda c: c["people_affected"] or 0)
    qa = [(
        "How many counties in %s have food deserts?" % S["name"],
        "%s has %s %s with food-desert census tracts in the USDA Food Access Research Atlas (2019), containing %s low-income, low-access tracts and about %s people with low food access."
        % (S["name"], fmt(S["county_count"]), "county" if S["county_count"] == 1 else "counties",
           fmt(S["num_deserts"]), fmt(S["people_affected"])),
    )]
    if S["county_count"] > 1 and top["rate"] is not None:
        qa.append((
            "Which %s county has the highest food-desert severity?" % S["name"],
            "%s has the highest custom severity index in %s, at %d out of 100 (%s). The most people with low food access live in %s (%s people)."
            % (top["name"], S["name"], top["rate"], TIER_LABEL[top["tier"]], most["name"], fmt(most["people_affected"])),
        ))
    qa.append((
        "How does %s rank nationally for food deserts?" % S["name"],
        "%s ranks %s of %s states and DC for people with low food access and %s for the number of counties with food-desert tracts. The population-weighted average severity of its affected counties is %s/100 (%s); the U.S. average among affected counties is %d/100."
        % (S["name"], ordinal(S["rank_people"]), N_STATES, ordinal(S["rank_counties"]),
           S["rate"], TIER_LABEL[S["tier"]], NAT_SEV),
    ))
    qa.append((
        "Where does the %s food-desert data come from?" % S["name"],
        "County tract counts and the custom severity index come from the USDA ERS Food Access Research Atlas (2019). State averages are weighted by county population. Grocery, income and spend figures are rolled up from the county sources listed on the data and methodology page. This is not an official USDA state ranking.",
    ))
    return qa


def build_state(S):
    tiers = "".join('<li>%s <b>%d</b></li>' % (tier_badge(t), S["tiers"][t]) for t in TIER_ORDER)
    top_people = sorted(S["counties"], key=lambda c: -(c["people_affected"] or 0))[:5]
    tp = "".join('<li><a href="%s">%s</a>: %s people</li>' % (c["url"], esc(c["name"]), fmt(c["people_affected"])) for c in top_people)
    tx = '<p class="note">Read the <a href="%s/stories/75210/">75210 story</a> and <a href="%s/stories/dfw-third-in-the-nation/">hunger in Dallas–Fort Worth</a>.</p>' % (BASE, BASE) if S["abbr"] == "TX" else ""
    body = f"""<h1>Food deserts in {esc(S['name'])}</h1>
<p class="lede">{esc(state_sentence(S))}</p>
<div class="stats">
<div><b>{S['county_count']:,}</b><span>counties with food-desert tracts</span></div>
<div><b>{fmt(S['people_affected'])}</b><span>people with low food access</span></div>
<div><b>{S['num_deserts']:,}</b><span>food-desert tracts</span></div>
<div><b>{S['rate']}/100</b><span>average severity ({TIER_LABEL[S['tier']]}) · U.S. {NAT_SEV}</span></div>
</div>
<div class="two">
<section><h2>Counties by severity band</h2><ul class="tierlist">{tiers}</ul></section>
<section><h2>Most people with low food access</h2><ol>{tp}</ol></section>
</div>
<div class="kv"><div><span>Population of these counties</span><b>{fmt(S['population'])}</b></div><div><span>Grocery stores in these counties</span><b>{fmt(S['stores'])}</b></div><div><span>Median family income (pop-weighted)</span><b>{money(S['median_income'])}</b></div><div><span>Modeled weekly grocery spend</span><b>{money(S['grocery_weekly'])}</b></div></div>
{tx}
<h2>All {S['county_count']:,} counties, ranked by severity</h2>
{county_table(S['counties'], False, "Counties in %s with food-desert tracts" % S['name'])}
{faq_html(state_faqs(S))}
<p class="small">Severity is a custom 0–100 index from USDA Food Access Research Atlas (2019) tract indicators, not a published USDA county rate. State average is weighted by county population. <a href="{BASE}/data/">Methodology</a> · <a href="{LIVE_MAP}?state={esc(S['name'])}">See {esc(S['name'])} on the interactive map</a></p>
"""
    qa = state_faqs(S)
    ld = [{"@context": "https://schema.org", "@type": "Dataset", "name": "Food deserts in %s by county" % S["name"],
           "description": state_sentence(S), "url": SITE + "/states/%s/" % S["slug"], "isAccessibleForFree": True,
           "creator": {"@type": "Organization", "name": BRAND}, "temporalCoverage": "2019/2024",
           "spatialCoverage": {"@type": "AdministrativeArea", "name": "%s, United States" % S["name"]},
           "variableMeasured": ["Food-desert severity index (0-100)", "Food-desert census tracts", "People with low food access"],
           "isBasedOn": "https://www.ers.usda.gov/data-products/food-access-research-atlas/",
           "license": "https://creativecommons.org/publicdomain/zero/1.0/"},
          faq_ld(qa)]
    page("states/%s/" % S["slug"], "Food deserts in %s · The Food Gap" % S["name"],
         "%s has %s counties with food-desert tracts and about %s people with low food access. Every county is ranked by a custom severity index from the USDA Food Access Research Atlas (2019)." % (S["name"], fmt(S["county_count"]), fmt(S["people_affected"])),
         body, ld=ld, crumbs=[("Home", BASE + "/"), ("States", BASE + "/states/"), (S["name"], S["url"])])

def county_sentence(c, S):
    s = (f"{c['name']}, {S['name']} has {c['num_deserts']:,} food-desert census {'tract' if c['num_deserts']==1 else 'tracts'} in the USDA Food Access Research Atlas (2019), "
         f"with about {fmt(c['people_affected'])} people with low food access. Its severity score is {c['rate']} out of 100 ({TIER_LABEL[c['tier']]}), "
         f"ranking {ordinal(c['state_rank'])} of {S['county_count']} affected counties in {S['name']} and {ordinal(c['rank_rate'])} of {N_COUNTIES:,} nationally.")
    return s

def build_county(c):
    S = states[c["province"]]
    rows = [
        ("Severity index (0–100)", "%d · %s" % (c["rate"], TIER_LABEL[c["tier"]]), bar(c["rate"], 0, 100, NAT_SEV, "t-" + c["tier"]), "U.S. average %d · %s average %d" % (NAT_SEV, S["name"], S["rate"])),
        ("Food-desert census tracts", fmt(c["num_deserts"]), "", "%s total in %s" % (fmt(S["num_deserts"]), S["name"])),
        ("People with low food access", fmt(c["people_affected"]), "", "rank %s of %s nationally" % (fmt(c["rank_people"]), fmt(N_COUNTIES))),
        ("Population (%s)" % c["pop_year"], fmt(c["population"]) if c["population"] else "n/a", "", "Census estimate"),
        ("Poverty rate", pct(c["poverty_rate"]), bar(c["poverty_rate"], 0, 50, USX["poverty"]), "U.S. %s" % pct(USX["poverty"])),
        ("Median family income", money(c["median_income"]), "", "U.S. %s" % money(MEDINC)),
        ("Households with no vehicle", pct(c["no_vehicle_share"]), bar(c["no_vehicle_share"], 0, 30, USX["no_vehicle"]), "U.S. %s" % pct(USX["no_vehicle"])),
        ("SNAP participation", pct(c["snap_rate"]), bar(c["snap_rate"], 0, 50, USX["snap"]), "U.S. %s" % pct(USX["snap"])),
        ("Low-access population share", pct(c["low_access_pop_share"]), bar(c["low_access_pop_share"], 0, 100, USX["low_access"]), "U.S. %s" % pct(USX["low_access"])),
        ("Life expectancy", ("%.1f years" % c["life_expectancy"]) if c["life_expectancy"] is not None else "n/a", bar(c["life_expectancy"], 65, 85, USX["life"]) if c["life_expectancy"] else "", "U.S. %.1f years (CDC USALEEP)" % USX["life"]),
        ("Grocery stores (%s)" % (c["stores_year"] or "n/a"), fmt(c["stores"]) if c["stores"] is not None else "n/a", "", ("%.2f per 1,000 residents" % c["stores_per_1k"]) if c["stores_per_1k"] is not None else ""),
        ("Modeled weekly grocery spend", money(c["grocery_weekly"]), "", "U.S. %s · modeled, BLS CE 2024" % money(SPEND["weekly"])),
    ]
    trs = "".join('<tr><th scope="row">%s</th><td class="v">%s%s</td><td class="ctx">%s</td></tr>' % (esc(a), esc(b), cbar, esc(d)) for a, b, cbar, d in rows)
    worst = "".join('<li>%s: %s (%d/100)</li>' % (esc(w["n"]), TIER_LABEL.get(w["t"], w["t"]), w["s"]) for w in (c["worst"] or []))
    near = nearest(c)
    nh = "".join('<li><a href="%s">%s, %s</a> %s</li>' % (o["url"], esc(o["name"]), o["state"], tier_badge(o["tier"], o["rate"])) for o in near)
    idx = S["counties"].index(c)
    sib = S["counties"][max(0, idx - 3): idx] + S["counties"][idx + 1: idx + 4]
    sh = "".join('<li><a href="%s">%s</a> %s</li>' % (o["url"], esc(o["name"]), tier_badge(o["tier"], o["rate"])) for o in sib)
    notes = []
    if c["population"] and c["people_affected"] > c["population"]:
        notes.append("People with low food access exceeds this county's %s population estimate. The source fields mix data years (2019 tracts, %s population), so treat both as approximate." % (c["pop_year"], c["pop_year"]))
    if c["life_expectancy"] is None: notes.append("CDC USALEEP has no life-expectancy estimate for this county.")
    extra = ""
    if c["code"] == "48113":
        extra = '<aside class="callout"><b>The 75210 story.</b> Inside Dallas County, life expectancy is 67.8 years in ZIP 75210 and 85.0 in ZIP 75205, a 17.2-year gap (Dallas County 2025 CHNA). <a href="%s/stories/75210/">Read the story</a>.</aside>' % BASE
    elif c["code"] == "48439":
        extra = '<aside class="callout"><a href="%s/stories/dfw-third-in-the-nation/">Hunger in Dallas–Fort Worth</a>: Tarrant County counts 337,350 food-insecure residents (Feeding America, 2025).</aside>' % BASE
    nt = "".join('<p class="note">%s</p>' % esc(n) for n in notes)
    body = f"""<h1>Food deserts in {esc(c['name'])}, {esc(S['name'])}</h1>
<p class="lede">{esc(county_sentence(c, S))}</p>
<div class="stats">
<div><b>{c['rate']}/100</b><span>severity · {TIER_LABEL[c['tier']]}</span></div>
<div><b>{fmt(c['people_affected'])}</b><span>people with low food access</span></div>
<div><b>{c['num_deserts']:,}</b><span>food-desert tracts</span></div>
<div><b>{c['setting'].title()}</b><span>setting (density flag)</span></div>
</div>
{extra}
<h2>County profile</h2>
<div class="tblwrap"><table class="profile"><caption>{esc(c['name'])} compared with the U.S.</caption><tbody>{trs}</tbody></table></div>
{nt}
<div class="two">
<section><h2>Highest-severity tracts</h2><ul>{worst or '<li>n/a</li>'}</ul></section>
<section><h2>Neighboring counties with food-desert tracts</h2><ul class="links">{nh}</ul></section>
</div>
<h2>Similar severity in {esc(S['name'])}</h2>
<ul class="links">{sh}</ul>
<p><a href="{S['url']}">All {S['county_count']} {esc(S['name'])} counties</a> · <a href="{LIVE_MAP}?region={c['code']}">See {esc(c['name'])} on the interactive map</a></p>
{faq_html(county_faqs(c, S))}
<p class="small">FIPS {c['code']}. Sources: USDA ERS Food Access Research Atlas (2019) for tracts and severity; Census population estimates; USDA Food Environment Atlas (stores); CDC USALEEP (life expectancy); BLS Consumer Expenditure Survey 2024 (modeled grocery spend). Severity is a custom index, not a published USDA county rate. <a href="{BASE}/data/">Methodology</a></p>
"""
    qa = county_faqs(c, S)
    ld = [{"@context": "https://schema.org", "@type": "Dataset", "name": "Food-desert indicators for %s, %s" % (c["name"], S["name"]),
           "description": county_sentence(c, S), "url": SITE + "/" + c["path"], "isAccessibleForFree": True,
           "creator": {"@type": "Organization", "name": BRAND}, "temporalCoverage": "2019/2024",
           "spatialCoverage": {"@type": "Place", "name": "%s, %s" % (c["name"], S["name"]),
                               "geo": {"@type": "GeoCoordinates", "latitude": round(c["c"][1], 4), "longitude": round(c["c"][0], 4)},
                               "identifier": {"@type": "PropertyValue", "propertyID": "FIPS", "value": c["code"]}},
           "variableMeasured": [{"@type": "PropertyValue", "name": "Food-desert severity index", "value": c["rate"], "minValue": 0, "maxValue": 100},
                                {"@type": "PropertyValue", "name": "Food-desert census tracts", "value": c["num_deserts"]},
                                {"@type": "PropertyValue", "name": "People with low food access", "value": c["people_affected"]}],
           "isBasedOn": "https://www.ers.usda.gov/data-products/food-access-research-atlas/",
           "license": "https://creativecommons.org/publicdomain/zero/1.0/"}]
    ld.append(faq_ld(qa))
    page(c["path"], "Food deserts in %s, %s · The Food Gap" % (c["name"], c["state"]),
         "%s, %s has %s food-desert tracts and about %s people with low food access. Custom severity %d/100 (%s), from the USDA Food Access Research Atlas (2019)." % (c["name"], c["state"], fmt(c["num_deserts"]), fmt(c["people_affected"]), c["rate"] if c["rate"] is not None else 0, TIER_LABEL[c["tier"]]),
         body, ld=ld, crumbs=[("Home", BASE + "/"), ("States", BASE + "/states/"), (S["name"], S["url"]), (c["name"], c["url"])])

def le_chart():
    W, H, pad, bw = 640, 300, 40, 44
    hi, lo = 90, 60
    g = []
    for i, (z, v, k) in enumerate(C.LE_BARS):
        x = pad + i * (bw + 10); h = (v - lo) / (hi - lo) * (H - 80); y = H - 40 - h
        col = {"low": "#e64545", "high": "#4b8bd6", "county": "#8492a1"}[k]
        g.append('<rect x="%d" y="%.1f" width="%d" height="%.1f" fill="%s" rx="3"/><text x="%d" y="%.1f" text-anchor="middle" class="v">%.1f</text><text x="%d" y="%d" text-anchor="middle" class="z">%s</text>' % (
            x, y, bw, h, col, x + bw / 2, y - 6, v, x + bw / 2, H - 22, z))
    svg = '<svg viewBox="0 0 %d %d" role="img" aria-labelledby="lec-t lec-d" class="chart"><title id="lec-t">Dallas County life expectancy by ZIP code</title><desc id="lec-d">Lowest: 75210 67.8, 75215 67.9, 75216 71.3, 75246 71.3, 75141 71.4. Highest: 75230 82.9, 75052 83.2, 75225 83.8, 75080 84.6, 75205 85.0. County 77.2.</desc><line x1="30" x2="%d" y1="%d" y2="%d" stroke="#c9d1da"/>%s<text x="%d" y="%d" class="z">Axis starts at 60 years</text></svg>' % (W, H, W - 10, H - 40, H - 40, "".join(g), pad, H - 4)
    return '<figure class="chartfig">%s<figcaption>Life expectancy at birth (years), five lowest and five highest Dallas County ZIP codes, 2016–2023. Source: %s</figcaption></figure>' % (svg, C.CHNA_CITE)

def src_list(keys):
    items = []
    for k in keys:
        if k == "chna": items.append('<li id="src-6b">%s <a href="%s">PDF</a></li>' % (C.CHNA_CITE, C.CHNA_URL))
        elif k == "oped": items.append('<li id="src-op">[op-ed] Fred Cerise and Joe B. Lockridge (Parkland Health), “ZIP codes shouldn’t determine life expectancy,” <cite>The Dallas Morning News</cite>, May 16, 2026. <a href="%s">PDF</a></li>' % C.OPED_URL)
        else: items.append('<li id="src-%d">[%d] %s</li>' % (k, k, esc(C.WORKS[k])))
    return "<ol class=\"sources\">%s</ol>" % "".join(items)

def build_stories():
    cards = "".join('<a class="card" href="%s/stories/%s/"><span class="kicker">%s</span><b>%s</b><span>%s</span></a>' % (BASE, s["slug"], esc(s["kicker"]), esc(s["title"]), esc(s["dek"])) for s in C.STORIES)
    page("stories/", "Food Desert Stories from Dallas and Beyond · The Food Gap",
         "Stories behind the data: the 17.2-year life-expectancy gap in Dallas, hunger in DFW, transportation, grocery economics and community-built solutions.",
         '<h1>Stories</h1><p class="lede">The people and places behind the numbers, drawn from %s, with every figure sourced.</p><div class="cards">%s</div>' % (C.REPORT, cards),
         crumbs=[("Home", BASE + "/"), ("Stories", BASE + "/stories/")])
    for s in C.STORIES:
        b = s["body"].replace("{base}", BASE).replace("{chart}", le_chart() if s.get("chart") == "le" else "")
        others = "".join('<li><a href="%s/stories/%s/">%s</a></li>' % (BASE, o["slug"], esc(o["title"])) for o in C.STORIES if o is not s)
        body = f"""<article class="story">
<p class="eyebrow">{esc(s['kicker'])}</p>
<h1>{esc(s['title'])}</h1>
<p class="lede">{esc(s['dek'])}</p>
<p class="byline">By {FOUNDER} · The Food Gap · Adapted from <em>Beyond the Food Desert</em> (June 2026)</p>
{b}
<h2>Sources</h2>
<p class="small">Bracketed numbers follow the Works Cited list in {C.REPORT}.</p>
{src_list(s['sources'])}
</article>
<h2>More stories</h2><ul class="links">{others}</ul>"""
        ld = [{"@context": "https://schema.org", "@type": "Article", "headline": s["title"], "description": s["dek"],
               "author": {"@type": "Person", "name": FOUNDER}, "publisher": {"@type": "Organization", "name": BRAND, "logo": {"@type": "ImageObject", "url": SITE + "/apple-touch-icon.png"}},
               "datePublished": s["date"], "dateModified": s["date"], "image": SITE + "/og-image.png", "mainEntityOfPage": SITE + "/stories/%s/" % s["slug"]}]
        page("stories/%s/" % s["slug"], "%s · The Food Gap" % s["title"], s["dek"], body, ld=ld, og_type="article",
             crumbs=[("Home", BASE + "/"), ("Stories", BASE + "/stories/"), (s["title"], BASE + "/stories/%s/" % s["slug"])])

def build_faq():
    st_c = sorted(STATES, key=lambda s: -s["county_count"])[:3]
    st_p = sorted(STATES, key=lambda s: -s["people_affected"])[:3]
    vals = {
        "counties": fmt(N_COUNTIES), "base": BASE,
        "top_state_counties": "Texas has the most, with %d counties containing food-desert tracts, followed by %s (%d) and %s (%d)" % (st_c[0]["county_count"], st_c[1]["name"], st_c[1]["county_count"], st_c[2]["name"], st_c[2]["county_count"]) if st_c[0]["abbr"] == "TX" else "%s has the most" % st_c[0]["name"],
        "top_state_people": ", ".join("%s (%s)" % (s["name"], fmt(s["people_affected"])) for s in st_p),
        "top_counties": ", ".join("%s, %s (%d/100)" % (c["name"], c["state"], c["rate"]) for c in by_rate[:5]),
        "repo_url": REPO_URL,
    }
    qa = [(i, q, a.format(**vals)) for i, q, a in C.FAQ]
    links = {"most-counties": '<p><a href="%s/states/">All states</a></p>' % BASE, "dallas-gap": '<p><a href="%s/stories/75210/">Read the 75210 story</a></p>' % BASE,
             "highest-severity": '<p><a href="%s/states/">Browse by state</a></p>' % BASE,
             "open-source": '<p><a href="%s">View the code on GitHub</a></p>' % REPO_URL}
    items = "".join('<section class="qa" id="%s"><h2>%s</h2><p>%s</p>%s</section>' % (i, esc(q), a, links.get(i, "")) for i, q, a in qa)
    ld = [{"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"<[^>]+>", "", a)}} for _, q, a in qa]}]
    page("faq/", "Food Desert FAQ: Definitions, Data and Dallas · The Food Gap",
         "Direct answers: what a food desert is, how many Americans live in one, food desert vs. food insecurity, how the severity score works, and the Dallas life-expectancy gap.",
         '<h1>Frequently asked questions</h1><p class="lede">The project is open source. Short, sourced answers about food deserts and this data follow.</p>%s<p class="small">Definitions and national figures: USDA ERS Food Access Research Atlas, as summarized in %s. Food swamp study: Cooksey-Stowers, Schwartz and Brownell (2017).</p>' % (items, C.REPORT),
         ld=ld, crumbs=[("Home", BASE + "/"), ("FAQ", BASE + "/faq/")])

def build_data():
    # CSV
    fields = ["fips", "county", "state", "state_name", "setting", "severity_index", "severity_band", "food_desert_tracts", "people_low_food_access",
              "population", "population_year", "poverty_rate", "median_family_income", "no_vehicle_share", "snap_rate", "low_access_pop_share",
              "life_expectancy", "grocery_stores", "stores_year", "stores_per_1k", "modeled_weekly_grocery_usd", "page_url"]
    buf = io.StringIO(); w = csv.writer(buf, lineterminator="\n"); w.writerow(fields)
    for c in sorted(counties, key=lambda c: c["code"]):
        w.writerow([c["code"], c["name"], c["state"], c["province"], c["setting"], c["rate"], TIER_LABEL[c["tier"]], c["num_deserts"], c["people_affected"],
                    c["population"], c["pop_year"], c["poverty_rate"], c["median_income"], c["no_vehicle_share"], c["snap_rate"], c["low_access_pop_share"],
                    c["life_expectancy"], c["stores"], c["stores_year"], c["stores_per_1k"], c["grocery_weekly"], SITE + "/" + c["path"]])
    os.makedirs(os.path.join(OUT, "data"), exist_ok=True)
    open(os.path.join(OUT, "data", "the-food-gap-counties.csv"), "w").write(buf.getvalue())
    body = f"""<h1>Data and methodology</h1>
<p class="lede">How The Food Gap measures food-desert severity, where every number comes from, and what it cannot tell you.</p>
<p><a class="btn" href="{BASE}/data/the-food-gap-counties.csv" download data-goatcounter-click="download:the-food-gap-counties.csv">Download the county table (CSV, {N_COUNTIES:,} rows)</a></p>
<h2>What is covered</h2>
<p>{N_COUNTIES:,} counties in 50 states and DC where the USDA Food Access Research Atlas flags at least one low-income, low-access (“food desert”) census tract: {TRACTS:,} tracts in all. Counties with no flagged tracts are not included.</p>
<h2>Sources</h2>
<ul>
<li><b>USDA Economic Research Service, Food Access Research Atlas (2019 data):</b> food-desert tract indicators used for the severity index, tract counts and people with low food access. <a href="https://www.ers.usda.gov/data-products/food-access-research-atlas/">ers.usda.gov</a></li>
<li><b>USDA ERS Food Environment Atlas:</b> grocery store counts (2020; 2016 where 2020 is missing). <a href="https://www.ers.usda.gov/data-products/food-environment-atlas/">ers.usda.gov</a></li>
<li><b>CDC / NCHS U.S. Small-area Life Expectancy Estimates Project (USALEEP):</b> life expectancy where available.</li>
<li><b>U.S. Census Bureau:</b> county population estimates (mostly 2023, some 2020).</li>
<li><b>U.S. Bureau of Labor Statistics, Consumer Expenditure Survey (2024):</b> national food-at-home baseline used to model weekly grocery spending, scaled by county income. <a href="https://www.bls.gov/cex/">bls.gov</a></li>
</ul>
<h2>Severity index</h2>
<p>Each county's severity is a custom 0–100 index built from Atlas tract indicators. It is <strong>not</strong> a published USDA county low-income, low-access percentage, and it is not people-with-low-access divided by population. Bands: <b>Low</b> 7–38, <b>Moderate</b> 39–48, <b>High</b> 48–59, <b>Very high</b> 59–94. Bands are set from the unrounded score, so a county shown at 48 or 59 can sit in either neighboring band (the same rule the live map uses). The national average in this dataset is {NAT_SEV}. State figures are population-weighted averages of their counties.</p>
<h2>People with low food access</h2>
<p>Aggregated from desert-related population fields in the data pipeline; the national total is {fmt(TOTAL_PEOPLE)}. Treat county totals as approximations. In {sum(1 for c in counties if c['population'] and c['people_affected']>c['population'])} small counties this figure exceeds the latest population estimate because the inputs come from different years; those county pages carry a note.</p>
<h2>Limitations</h2>
<ul>
<li>The Atlas uses 2019 store data and USDA has discontinued updates, so store openings and closings since then are not reflected.</li>
<li>Weekly grocery and produce figures are modeled from national data, not local prices.</li>
<li>“Urban” and “rural” are a density flag from the source package, not Census Urban Area designations.</li>
<li>This is an independent project, not an official USDA, CDC, Census or BLS product.</li>
</ul>
<h2>Using the data</h2>
<p>The underlying federal data are public domain. The CSV is offered under CC0; please credit the original agencies and The Food Gap. Questions or corrections: <a href="mailto:{CONTACT}">{CONTACT}</a>.</p>
"""
    ld = [{"@context": "https://schema.org", "@type": "Dataset", "name": "The Food Gap: food-desert indicators for %d U.S. counties" % N_COUNTIES,
           "description": "County-level food-desert severity index, food-desert tract counts, people with low food access, poverty, income, vehicle access, SNAP, life expectancy, grocery stores and modeled grocery spend for U.S. counties containing USDA low-income, low-access tracts.",
           "url": SITE + "/data/", "isAccessibleForFree": True, "license": "https://creativecommons.org/publicdomain/zero/1.0/",
           "creator": {"@type": "Organization", "name": BRAND, "url": SITE + "/"}, "temporalCoverage": "2019/2024",
           "spatialCoverage": {"@type": "Place", "name": "United States"},
           "keywords": ["food desert", "food access", "USDA Food Access Research Atlas", "county", "low income low access"],
           "isBasedOn": ["https://www.ers.usda.gov/data-products/food-access-research-atlas/", "https://www.ers.usda.gov/data-products/food-environment-atlas/", "https://www.bls.gov/cex/"],
           "distribution": [{"@type": "DataDownload", "encodingFormat": "text/csv", "contentUrl": SITE + "/data/the-food-gap-counties.csv"}]}]
    page("data/", "Food Desert Data and Methodology (CSV download) · The Food Gap",
         "Sources, severity index method, limitations and a free CSV of food-desert indicators for %s U.S. counties." % fmt(N_COUNTIES),
         body, ld=ld, crumbs=[("Home", BASE + "/"), ("Data", BASE + "/data/")])

def build_about():
    body = f"""<h1>About The Food Gap</h1>
<p class="lede">The Food Gap shows where food deserts are in the United States, county by county, and tells the stories behind the numbers.</p>
<p>The project was started by {FOUNDER}, a student in Dallas–Fort Worth. It grew out of his research report <em>Beyond the Food Desert: How Dallas–Fort Worth, the United States, and Canada Can Rebuild Food Access for the Future</em> (June 2026), which began with volunteering at local food pantries and evaluates more than thirty ways to rebuild food access.</p>
<p>The report's central example is in Dallas County, where life expectancy differs by 17.2 years between ZIP codes 75210 and 75205. <a href="{BASE}/stories/75210/">Read the 75210 story</a>.</p>
<h2>What the site does</h2>
<ul>
<li>Profiles every one of the {N_COUNTIES:,} U.S. counties that contain USDA food-desert tracts, plus all 50 states and DC.</li>
<li>Uses only public federal data, with sources and limits stated on every page. <a href="{BASE}/data/">Methodology</a>.</li>
<li>Publishes sourced stories from Dallas–Fort Worth. <a href="{BASE}/stories/">Stories</a>.</li>
</ul>
<h2>Independence</h2>
<p>The Food Gap is independent. It is not an official product of, or endorsed by, the USDA, CDC, Census Bureau or BLS. It has no ads and no tracking.</p>
<h2>Contact</h2>
<p>Corrections, questions and press: <a href="mailto:{CONTACT}">{CONTACT}</a>.</p>
"""
    ld = [{"@context": "https://schema.org", "@type": "AboutPage", "name": "About The Food Gap", "url": SITE + "/about/",
           "about": {"@type": "Organization", "name": BRAND, "founder": {"@type": "Person", "name": FOUNDER}, "email": CONTACT}}]
    page("about/", "About The Food Gap", "Who makes The Food Gap, why, and how the county food-desert data is built.", body, ld=ld,
         crumbs=[("Home", BASE + "/"), ("About", BASE + "/about/")])

def build_privacy():
    body = f"""<h1>Privacy</h1>
<p class="small">Last updated {datetime.date.fromisoformat(TODAY).strftime('%B %-d, %Y')}.</p>
<p>The Food Gap is a static website. This page describes what it actually does.</p>
<h2>What the site does not do</h2>
<ul><li>No accounts or sign-in.</li><li>No cookies.</li><li>No advertising, no tracking pixels, and no personal-data profiles.</li><li>No forms that submit to a server. The site has no backend of its own.</li><li>The current site does not write to local storage or other browser storage. Display preferences are not saved in the browser.</li></ul>
<h2>Anonymous visit counts (GoatCounter)</h2>
<p>The site uses <a href="https://www.goatcounter.com/">GoatCounter</a>, a cookie-free counter, to record anonymous page views, outbound-link clicks, and file downloads (including the county CSV and any other downloadable files). These counts are used only to understand which pages and files people use. GoatCounter does not collect personal information, does not set cookies, and is not used for advertising. See <a href="https://www.goatcounter.com/help/privacy">GoatCounter's privacy documentation</a>.</p>
<h2>Hosting</h2>
<p>The site is hosted on GitHub Pages. GitHub serves the pages and, per its documentation, logs visitor IP addresses for security purposes, under the <a href="https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement">GitHub General Privacy Statement</a>.</p>
<h2>Map tiles (OpenFreeMap)</h2>
<p>The background map on the home page (streets, places, labels) is loaded by your browser directly from OpenFreeMap (tiles.openfreemap.org), which receives routine request information such as browser type and the requested tile. See <a href="https://openfreemap.org/privacy/">OpenFreeMap's privacy note</a>. Basemap data: OpenMapTiles and OpenStreetMap contributors. Adding <code>?basemap=off</code> to the map address skips the remote basemap; the county data layer still works.</p>
<p>Map links such as <code>?region=48113</code> or <code>?state=Texas</code> are part of the page address, so the host receives them with the request.</p>
<h2>Search, ZIP and city lookups</h2>
<p>Map searches run entirely in your browser. The county data and the ZIP, city and county-name lookup files are served from this site and load only when you use the search box. What you type is not sent anywhere. Copy, copy-link and CSV-download buttons create text or files on your device only.</p>
<h2>Feedback and email</h2>
<p>The map's Feedback button does not upload anything. It opens your own email app with a pre-filled draft to <a href="mailto:{CONTACT}">{CONTACT}</a> containing what you typed, the page address and your browser's user-agent string; nothing is sent unless you send it. That inbox is hosted by AgentMail under its <a href="https://www.agentmail.to/legal/privacy">privacy policy</a>.</p>
<h2>Data</h2>
<p>All statistics are public, aggregate figures about places, not individuals.</p>
<h2>Changes</h2>
<p>If analytics, forms, mailing lists or other interactive services are ever added, this page will be updated before they go live.</p>
"""
    page("privacy/", "Privacy · The Food Gap", "The Food Gap has no accounts or cookies. It uses cookie-free, anonymous GoatCounter counts of page views, outbound clicks and downloads; no personal data and no ads.", body,
         crumbs=[("Home", BASE + "/"), ("Privacy", BASE + "/privacy/")])

def build_404():
    page("404.html", "Page not found · The Food Gap", "Page not found.",
         '<h1>Page not found</h1><p>Try the <a href="%s/states/">list of states</a> or the <a href="%s/">home page</a>.</p>' % (BASE, BASE))
    PAGES.remove("404.html")


DRAFT_WIDEST_SLUG = "the-10-counties-where-the-food-gap-is-widest"

def build_draft_widest_story():
    """Draft monthly data story. Built on preview only; not added to production."""
    top_sev = by_rate[:10]
    # Note ties at the cutoff without inventing a different 10th county.
    cutoff = top_sev[-1]["rate"]
    tied = [c for c in by_rate if c["rate"] == cutoff]
    top_people = by_people[:10]

    def row(c, i):
        return '<tr><td>%d</td><th scope="row"><a href="%s">%s, %s</a></th><td>%s</td><td class="n">%s</td><td class="n">%s</td><td class="n">%s</td></tr>' % (
            i, c["url"], esc(c["name"]), c["state"], tier_badge(c["tier"], c["rate"]),
            fmt(c["num_deserts"]), fmt(c["people_affected"]), fmt(c["population"]) if c["population"] else "n/a")

    sev_rows = "".join(row(c, i) for i, c in enumerate(top_sev, 1))
    ppl_rows = "".join(row(c, i) for i, c in enumerate(top_people, 1))
    one_or_two = sum(1 for c in top_sev if (c["num_deserts"] or 0) <= 2)
    tie_note = ""
    if len(tied) > 1:
        names = ", ".join("%s, %s" % (c["name"], c["state"]) for c in tied)
        tie_note = (
            " Three counties share a severity score of %d: %s. This list uses a consistent tie-break — more people with low food access, then county name — so the tenth row is %s, %s. The other tied county is listed in the note, not dropped as if it scored lower."
            % (cutoff, names, top_sev[-1]["name"], top_sev[-1]["state"])
        )
    lead = (
        "Among the %s U.S. counties that contain USDA food-desert tracts, the highest custom severity scores in The Food Gap data are in %s, %s (%d/100) through %s, %s (%d/100)."
        % (fmt(N_COUNTIES), top_sev[0]["name"], top_sev[0]["state"], top_sev[0]["rate"],
           top_sev[-1]["name"], top_sev[-1]["state"], top_sev[-1]["rate"])
    )
    body = f"""<p class="note">Draft for review. This page is on the preview site only and is not published on the live site.</p>
<article class="story">
<p class="kicker">Monthly data story · December 2026</p>
<h1>The 10 counties where the food gap is widest</h1>
<p class="byline">By {FOUNDER}. Numbers are from The Food Gap county file, built on the USDA Food Access Research Atlas (2019) and the sources on the <a href="{BASE}/data/">data and methodology</a> page. Last compiled {datetime.date.fromisoformat(TODAY).strftime('%B %-d, %Y')}.</p>
<p class="lede">{esc(lead)}</p>
<p>“Widest” here means the <b>custom 0–100 severity index</b>, which summarizes USDA low-income, low-access tract indicators in each county. It is not a published USDA county rate, and it is not the same as the number of people with low food access.</p>
<p>{one_or_two} of these 10 counties have only one or two food-desert tracts. A high score can reflect a single severely underserved tract rather than a large population. That is a feature of the index, not a ranking of the biggest cities.{esc(tie_note)}</p>
<div class="tblwrap"><table class="data">
<caption>Ten highest custom severity scores among counties with food-desert tracts</caption>
<thead><tr><th scope="col">#</th><th scope="col">County</th><th scope="col">Severity</th><th scope="col" class="n">Food-desert tracts</th><th scope="col" class="n">People with low food access</th><th scope="col" class="n">County population</th></tr></thead>
<tbody>{sev_rows}</tbody>
</table></div>
<h2>The same gap, measured by people</h2>
<p>If “widest” is taken as the most people with low food access, the list looks different. These are the 10 counties with the largest counts in the same dataset. Several are large urban counties whose severity scores sit near the national average of {NAT_SEV}/100 among affected counties.</p>
<div class="tblwrap"><table class="data">
<caption>Ten counties with the most people with low food access</caption>
<thead><tr><th scope="col">#</th><th scope="col">County</th><th scope="col">Severity</th><th scope="col" class="n">Food-desert tracts</th><th scope="col" class="n">People with low food access</th><th scope="col" class="n">County population</th></tr></thead>
<tbody>{ppl_rows}</tbody>
</table></div>
<p>Population estimates and 2019 tract counts come from different years, so people with low food access and county population should be read as approximate and not as a precise share. Every figure is on the county’s own page, and the full file is in the <a href="{BASE}/data/the-food-gap-counties.csv">county CSV</a>.</p>
<p><a href="{LIVE_MAP}">Open the interactive map</a> · <a href="{BASE}/states/">Browse by state</a></p>
</article>
"""
    desc = (
        "The 10 U.S. counties with the highest custom food-desert severity scores in The Food Gap data, plus the 10 counties with the most people with low food access. USDA Food Access Research Atlas (2019)."
    )
    page("stories/%s/" % DRAFT_WIDEST_SLUG,
         "The 10 counties where the food gap is widest · The Food Gap",
         desc, body, og_type="article",
         crumbs=[("Home", BASE + "/"), ("Stories", BASE + "/stories/"),
                 ("The 10 counties where the food gap is widest", BASE + "/stories/%s/" % DRAFT_WIDEST_SLUG)])

def build_meta():
    # search index
    # sitemap
    urls = "".join("<url><loc>%s/%s</loc><lastmod>%s</lastmod></url>" % (SITE, p, TODAY) for p in PAGES)
    open(os.path.join(OUT, "sitemap.xml"), "w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">%s</urlset>\n' % urls)
    if PROD:
        robots = (
            "User-agent: *\nAllow: /\n\n"
            "User-agent: GPTBot\nAllow: /\n\n"
            "User-agent: OAI-SearchBot\nAllow: /\n\n"
            "User-agent: ChatGPT-User\nAllow: /\n\n"
            "User-agent: PerplexityBot\nAllow: /\n\n"
            "User-agent: ClaudeBot\nAllow: /\n\n"
            "User-agent: anthropic-ai\nAllow: /\n\n"
            "User-agent: Google-Extended\nAllow: /\n\n"
            "Sitemap: %s/sitemap.xml\n" % SITE
        )
    else:
        robots = ("# PREVIEW BUILD. Do not index. At switchover, the production build replaces this file.\n"
                  "# Note: crawlers only read robots.txt at the host root; on a GitHub project page the\n"
                  "# per-page <meta name=\"robots\" content=\"noindex,nofollow\"> is what keeps pages out of search.\n"
                  "User-agent: *\nDisallow: /\n")
    open(os.path.join(OUT, "robots.txt"), "w").write(robots)
    st = "\n".join("- [%s](%s/states/%s/): %d counties, %s people with low food access" % (S["name"], SITE, S["slug"], S["county_count"], fmt(S["people_affected"])) for S in STATES)
    stories = "\n".join("- [%s](%s/stories/%s/): %s" % (s["title"], SITE, s["slug"], s["dek"]) for s in C.STORIES)
    llms = f"""# The Food Gap

> Food-desert data for {N_COUNTIES:,} U.S. counties that contain USDA low-income, low-access census tracts ({TRACTS:,} tracts; about {fmt(TOTAL_PEOPLE)} people with low food access), with a custom 0–100 severity index from the USDA Food Access Research Atlas (2019), plus sourced stories from Dallas–Fort Worth. Independent project by {FOUNDER}; not an official government product.

Every state and county page states its numbers in plain HTML. County URLs follow {SITE}/counties/<state-abbr>/<county-slug>/ (e.g. {SITE}/counties/tx/dallas-county/).

## Key pages
- [Interactive map (home)]({SITE}/): county map with national totals; links to every state and county page
- [States]({SITE}/states/): all 50 states and DC
- [FAQ]({SITE}/faq/): definitions, food desert vs. food insecurity, severity index
- [Data and methodology]({SITE}/data/): sources, limitations, CSV download
- [County CSV]({SITE}/data/the-food-gap-counties.csv)
- [About]({SITE}/about/)

## Stories
{stories}

## States
{st}
"""
    open(os.path.join(OUT, "llms.txt"), "w").write(llms)
    # Compact full index for AI crawlers: every state and county, with live numbers only.
    full = [llms, "", "## All counties",
            "Each line is: county, state abbreviation, custom severity /100, food-desert tract count, people with low food access, URL.", ""]
    for c in sorted(counties, key=lambda x: (x["state"], x["name"])):
        full.append("%s, %s | %s/100 | %s tracts | %s people | %s/%s" % (
            c["name"], c["state"], c["rate"] if c["rate"] is not None else "n/a",
            fmt(c["num_deserts"]), fmt(c["people_affected"]), SITE, c["path"].rstrip("/")))
    open(os.path.join(OUT, "llms-full.txt"), "w").write("\n".join(full) + "\n")
    # IndexNow key file must be reachable at https://<host>/<key>.txt
    key_path = os.path.join(ROOT, "generator", "indexnow.key")
    if os.path.isfile(key_path):
        key = open(key_path).read().strip()
        if key and all(ch in "0123456789abcdefABCDEF-" for ch in key) and 8 <= len(key) <= 128:
            open(os.path.join(OUT, key + ".txt"), "w").write(key + "\n")
    open(os.path.join(OUT, ".nojekyll"), "w").write("")
    shutil.copy(os.path.join(ROOT, "assets", "favicon.svg"), os.path.join(OUT, "favicon.svg"))
    shutil.copy(os.path.join(ROOT, "assets", "apple-touch-icon.png"), os.path.join(OUT, "apple-touch-icon.png"))
    shutil.copy(os.path.join(ROOT, "assets", "og-image.png"), os.path.join(OUT, "og-image.png"))
    # Google Search Console HTML verification file. Must stay at the site root
    # on every build, production or preview. Do not add it to the sitemap or
    # wrap it in the page() template (no robots/noindex meta).
    gsc = "googleca615d53f682e1ff.html"
    gsc_src = os.path.join(ROOT, "generator", gsc)
    if not os.path.isfile(gsc_src):
        raise SystemExit("missing Search Console verification file: " + gsc_src)
    shutil.copyfile(gsc_src, os.path.join(OUT, gsc))
    readme_src = os.path.join(ROOT, "generator", "REPO-README-PROD.md" if PROD else "REPO-README.md")
    open(os.path.join(OUT, "README.md"), "w").write(open(readme_src).read())
    shutil.copyfile(os.path.join(ROOT, "generator", "LICENSE"), os.path.join(OUT, "LICENSE"))
    shutil.copyfile(os.path.join(ROOT, "generator", "LICENCES.md"), os.path.join(OUT, "LICENCES.md"))

if __name__ == "__main__":
    if os.path.isdir(OUT):
        for n in os.listdir(OUT):
            if n == ".git": continue
            p = os.path.join(OUT, n)
            shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
    os.makedirs(OUT, exist_ok=True)
    build_home(); build_states_index()
    for S in STATES: build_state(S)
    for c in counties: build_county(c)
    build_stories(); build_faq(); build_data(); build_about(); build_privacy(); build_404()
    if INCLUDE_DRAFTS:
        build_draft_widest_story()
    build_meta()
    print("mode:", "production" if PROD else "preview", "| drafts:", INCLUDE_DRAFTS, "| site:", SITE, "| pages:", len(PAGES),
          "| states:", N_STATES, "| counties:", N_COUNTIES, "| stories:", len(C.STORIES))
