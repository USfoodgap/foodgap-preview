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
    title = "The Food Gap: Interactive Food Desert Map of the U.S. by County"
    desc = "Interactive map of %s U.S. counties with food deserts, shaded by severity, with a full page for every state and county. USDA, CDC, Census and BLS data." % fmt(N_COUNTIES)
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
           "founder": {"@type": "Person", "name": FOUNDER}, "email": CONTACT}]
    sub("html,body{margin:0;height:100%;overflow:hidden;", "html,body{margin:0;")
    bnr = "0px" if PROD else "30px"
    extra_css = """
  :root{--bnr:%s}
  .fg-banner{height:30px;line-height:30px;overflow:hidden;white-space:nowrap;text-overflow:ellipsis;background:#3a2a05;color:#ffe2a3;font-size:13px;text-align:center;padding:0 10px}
  .fg-banner a{color:#ffd27a}
  .fg-app{position:relative;height:calc(100vh - var(--bnr));height:calc(100dvh - var(--bnr));overflow:hidden;transform:translateZ(0)}
  header .fg-nav{text-decoration:none;display:inline-flex;align-items:center}
  .fg-more{position:absolute;z-index:5;left:50%%;bottom:24px;transform:translateX(-50%%);background:rgba(18,24,31,.92);border:1px solid var(--line);color:var(--text);border-radius:99px;padding:8px 14px;font-size:13px;text-decoration:none}
  .fg-full{display:block;margin:12px 0 4px;padding:10px 12px;border:1px solid var(--accent);border-radius:9px;color:#ffb59c;text-decoration:none;font-weight:600}
  .fg-full:hover{background:rgba(240,86,46,.12)}
  @media (max-width:640px){
    header .fg-nav{display:none}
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
    sub("</style>\n</head>", extra_css + "</style>\n" + "".join(jsonld(x) for x in ld) + "\n</head>")
    banner = "" if PROD else '<div class="fg-banner" role="note">Preview for review only. Not public, not indexed. Live site: <a href="https://www.foodgapusa.com/">foodgapusa.com</a></div>\n'
    sub("<body>\n", "<body>\n" + banner + '<div class="fg-app" id="fg-app">\n')
    sub("The briefing, privacy, licence, and launch documents remain available in this release package.",
        'Every state and county also has its own page: <a href="states/">browse by state</a>, or read the <a href="stories/">stories</a>, <a href="faq/">FAQ</a> and <a href="data/">data notes</a>.')
    nav = ''.join('  <a class="btn-ghost fg-nav" href="%s">%s</a>\n' % (u, n) for n, u in [("States", "states/"), ("Stories", "stories/"), ("FAQ", "faq/")])
    sub('  <button class="btn-ghost" id="us-csv-btn">Download US CSV</button>\n</header>',
        '  <button class="btn-ghost" id="us-csv-btn">Download US CSV</button>\n' + nav + '</header>')
    sub('href="PRIVACY.md"', 'href="privacy/"', 2)
    sub(' · Chris Householder</span>', ' · ' + FOUNDER + '</span>', 2)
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

