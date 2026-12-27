#!/usr/bin/env python3
"""Generates the 2027 Elevate Ops 360 pages. Run from repo root: python3 site-src/build.py
Writes static HTML (served as is by GitHub Pages). Excluded from Jekyll via _config.yml."""
import os, re, sys, json
sys.path.insert(0, os.path.dirname(__file__))
from content import *
SOLUTIONS_ALL = SOLUTIONS
SOLUTIONS = PUBLIC

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SPRITE = open(os.path.join(ROOT, "site-src", "sprite.svg")).read()
FOOT_LINE = "Business Problems. Smarter Solutions. Real Results."
WRITTEN = []

def w(path, text):
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, "w").write(text)
    WRITTEN.append(path)

def ic(n): return f'<svg class="icon" aria-hidden="true"><use href="#{n}"/></svg>'
def badge(st): return f'<span class="eo-badge {st}">{STATUS_LABEL[st]}</span>'
def plain(s): return re.sub(r"&amp;", "&", s)

# ---------------- shared chrome (no <use> icons, so it can be dropped into legacy pages) ----------------
CHEV = '<svg viewBox="0 0 12 12" width="12" height="12" aria-hidden="true" focusable="false"><path d="m2 4 4 4 4-4" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>'

def header(current=""):
    def cur(href): return ' aria-current="page"' if current == href else ""
    def drop(i, label, items):
        lis = "".join(f'<li><a href="{h}"{cur(h)}>{t}{("<small>"+d+"</small>") if d else ""}</a></li>' for h, t, d in items)
        return f'<li><button class="eo-drop-btn" type="button" aria-expanded="false" aria-controls="eo-drop-{i}">{label} {CHEV}</button><ul class="eo-drop" id="eo-drop-{i}">{lis}</ul></li>'
    def link(href, label): return f'<li><a href="{href}"{cur(href)}>{label}</a></li>'
    sol_items = [("/solutions/", "All solutions", "The full Elevate Ops 360 portfolio")] + [(surl(x), x["name"], "") for x in SOLUTIONS if x["slug"] != "nexus"]
    acad_items = [("/academy/", "Elevate Academy", "Learning resources and events"), ("/live/", "Elevate Live", "Live training sessions"), ("/training-support/", "Training &amp; Support", "Training for you and your team")]
    co_items = [("/how-it-works/", "How It Works", ""), ("/who-we-work-with/", "Who We Work With", ""), ("/about/", "About", ""), ("/faq/", "FAQ", ""), ("/contact/", "Contact", "")]
    return f'''<header class="eo-chrome eo-header"><div class="eo-wrap"><nav class="eo-nav" aria-label="Primary">
<a class="eo-brand" href="/" aria-label="Elevate Ops 360 home"><img src="/assets/brand/eo360-mark.svg" alt="" width="46" height="48"><span>Elevate <span>Ops 360</span></span></a>
<button class="eo-menu-btn" id="eo-menu-btn" type="button" aria-expanded="false" aria-controls="eo-links">Menu</button>
<ul class="eo-links" id="eo-links">
{drop(3, "Company", co_items)}{drop(1, "Solutions", sol_items)}{link("/marblism/", "Marblism")}{link("/nexus/", "Nexus")}{drop(2, "Academy", acad_items)}{link("/blog/", "Blog")}{link("/pricing/", "Pricing")}
<li class="eo-cta-m"><a class="eo-btn" href="{CAL}" data-track="nav-book-mobile">Book a Strategy Call</a></li>
</ul>
<a class="eo-btn eo-btn-sm" href="{CAL}" data-track="nav-book">Book a Strategy Call</a>
</nav></div></header>'''

def footer():
    sol = "".join(f'<li><a href="{surl(s)}">{s["name"]}</a></li>' for s in SOLUTIONS if s["slug"] != "nexus")
    return f'''<footer class="eo-chrome eo-footer"><div class="eo-wrap"><div class="eo-foot-grid">
<div><a class="eo-brand" href="/" aria-label="Elevate Ops 360 home"><img src="/assets/brand/eo360-mark.svg" alt="" width="46" height="48"><span>Elevate <span>Ops 360</span></span></a><p>{FOOT_LINE}</p></div>
<div><h3>Solutions</h3><ul>{sol}</ul></div>
<div><h3>Company</h3><ul><li><a href="/how-it-works/">How It Works</a></li><li><a href="/training-support/">Training &amp; Support</a></li><li><a href="/who-we-work-with/">Who We Work With</a></li><li><a href="/about/">About</a></li><li><a href="/faq/">FAQ</a></li><li><a href="/pricing/">Pricing</a></li><li><a href="/contact/">Contact</a></li><li><a href="/blog/">Blog</a></li></ul></div>
<div><h3>Resources</h3><ul><li><a href="/academy/">Elevate Academy</a></li><li><a href="/live/">Elevate Live</a></li><li><a href="/nexus/">Technology: Nexus</a></li><li><a href="mailto:{EMAIL}">{EMAIL}</a></li><li><a href="{CAL}">Book a Strategy Call</a></li></ul></div>
</div>
<div class="eo-legal"><span>&copy; 2027 Elevate Ops 360. All rights reserved.</span><span><a href="/privacy.html">Privacy</a></span></div>
<p class="eo-fine">Marblism, CRM platforms and other third-party names and logos belong to their owners. Elevate Ops 360 is an approved Marblism implementation and training agency. Nexus is Elevate Ops 360's own integration technology.</p>
</div></footer>'''

CHROME_CSS = '<link rel="stylesheet" href="/assets/css/eo2027.css">'
CHROME_JS = '<script src="/assets/js/eo2027.js" defer></script>'

LEGACY_CSS = ''.join(f'<link rel="stylesheet" href="{h}">' for h in ['/styles.css','/qa-fixes.css','/hybrid.css','/round2.css','/marblism/marblism.css','/solutions.css','/services.css'])
TRAIN_BAR_CSS = re.search(r'<style>(.*?)</style>', open(os.path.join(ROOT,'site-src','legacy-index.html')).read(), re.S).group(0)

def head(title, desc, path, noindex=False, schema=None, legacy_css=False):
    url = SITE + path
    robots = '<meta name="robots" content="noindex, follow">' if noindex else ""
    ld = f'<script type="application/ld+json">{json.dumps(schema)}</script>' if schema else ""
    t = plain(title)
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} | Elevate Ops 360</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
{robots}
<meta property="og:type" content="website">
<meta property="og:site_name" content="Elevate Ops 360">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/logo-web.png">
<meta name="twitter:card" content="summary">
<link rel="preload" href="/fonts/manrope-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/fonts/inter-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="icon" type="image/png" href="/assets/favicon-eo360-64.png">
{LEGACY_CSS if legacy_css else ''}{TRAIN_BAR_CSS if legacy_css else ''}
{CHROME_CSS}
{ld}
</head>'''

def page(path, title, desc, body, current=None, noindex=False, schema=None, extra_js="", legacy_css=False, body_class="eo-page"):
    cur = path if current is None else current
    out = head(title, desc, path, noindex, schema, legacy_css) + f'''
<body class="{body_class}">
{SPRITE}
<a class="eo-skip" href="#main">Skip to main content</a>
{header(cur)}
<main id="main">
{body}
</main>
{footer()}
{CHROME_JS}
{extra_js}
</body>
</html>
'''
    d = path.strip("/")
    w((d + "/" if d else "") + "index.html", out)

# ---------------- components ----------------
def hero(h1, lede, kicker, visual="", crumbs="", ctas=True, banner=""):
    c = ""
    if ctas:
        c = f'<div class="eo-cta-row"><a class="btn btn-teal" href="{CAL}" data-track="hero-book">Book a Strategy Call</a><a class="btn btn-ghost-light" href="/solutions/" data-track="hero-explore">Explore Solutions</a></div>'
    grid = "" if visual else " single"
    return f'''<section class="eo-hero{grid}"><div class="eo-wrap"><div>{crumbs}<span class="eo-kicker">{kicker}</span><h1>{h1}</h1><p class="eo-lede">{lede}</p>{banner}{c}</div>{visual}</div></section>'''

def head_sec(kicker, h2, p="", left=False):
    return f'<div class="eo-head{" left" if left else ""}"><span class="eo-kicker">{kicker}</span><h2>{h2}</h2>{"<p>"+p+"</p>" if p else ""}</div>'

def sec(inner, cls=""):
    return f'<section class="eo-sec {cls}"><div class="eo-wrap">{inner}</div></section>'

def cards(items, cls=""):
    return f'<div class="eo-grid {cls}">' + "".join(items) + "</div>"

def sol_card(s):
    return f'''<a class="eo-card" href="{surl(s)}" data-track="card-{s["slug"]}"><div class="eo-row"><span class="eo-ico">{ic(s["icon"])}</span></div><span class="eo-prob">{s["problem"]}</span><h3>{s["name"]}</h3><p>{s["short"]}</p><span class="eo-more">Learn more {ic("i-arrow")}</span></a>'''

def info_card(icon, title, text):
    return f'<div class="eo-card"><span class="eo-ico">{ic(icon)}</span><h3>{title}</h3><p>{text}</p></div>'

def steps(items):
    return '<ol class="eo-steps">' + "".join(f"<li><h3>{t}</h3><p>{d}</p></li>" for t, d in items) + "</ol>"

def ticks(items, cls=""):
    return f'<ul class="eo-ticks {cls}">' + "".join(f"<li>{ic('i-check')}<span>{i}</span></li>" for i in items) + "</ul>"

def faq(items):
    return '<div class="eo-faq">' + "".join(f'<details><summary>{q}</summary><div class="a">{a}</div></details>' for q, a in items) + "</div>"

def cta_band(h="Ready to talk it through?", p="Book a strategy call. We will listen, ask good questions and tell you honestly what we can do and what we cannot."):
    return f'''<section class="eo-cta"><div class="eo-wrap"><h2>{h}</h2><p>{p}</p><div class="eo-cta-row"><a class="btn btn-teal" href="{CAL}" data-track="cta-book">Book a Strategy Call</a><a class="btn btn-ghost-light" href="/contact/" data-track="cta-contact">Contact Us</a></div><p class="eo-small">Prefer email? <a href="mailto:{EMAIL}">{EMAIL}</a></p></div></section>'''

def eo_label(): return '<p class="eo-cap">Illustrative example with sample data</p>'

# ---------------- illustrative visuals ----------------
DK = {
 "custom": dict(brand="YOUR BRAND", title="Overview", menu=[("i-grid","Overview"),("i-people","Clients"),("i-funnel","Pipeline"),("i-doc","Documents"),("i-chart","Reports")],
   tiles=[("New requests","24"),("In progress","11"),("Approvals","6"),("Completed","138")], p1="Workflow status", bars=[92,68,44,26], p2="Client portal", lines=["Documents shared","Messages","Approvals waiting"]),
 "crm": dict(brand="CRM REVIEW", title="CRM scorecard", menu=[("i-grid","Overview"),("i-people","Duplicates"),("i-clock","Activity"),("i-funnel","Lead sources"),("i-check","Action plan")],
   tiles=[("Contacts","2,400"),("Likely duplicates","310"),("No activity, 12 mo","1,150"),("Sources reviewed","8")], p1="Lead source scorecard", bars=[88,61,34,15], p2="Action plan", lines=["Merge duplicates","Re-engage dormant contacts","Fix tags and fields"]),
 "leads": dict(brand="LEAD GEN", title="Prospects", menu=[("i-grid","Overview"),("i-search","Research"),("i-funnel","Segments"),("i-plug","Enrichment"),("i-send","Delivery")],
   tiles=[("Prospects","1,200"),("Segments","4"),("Enriched","860"),("Sent to CRM","640")], p1="Prospect segments", bars=[90,64,41,22], p2="Delivered to your CRM", lines=["Tags applied","Fields filled","Ready to work"]),
 "tcp": dict(brand="TRANSACTIONS", title="Active deals", menu=[("i-grid","Overview"),("i-home","Deals"),("i-doc","Documents"),("i-shield","Review flags"),("i-cal","Dates and tasks")],
   tiles=[("Active deals","9"),("Docs to review","5"),("Awaiting approval","3"),("Closing soon","2")], p1="Critical dates", bars=[85,70,52,30], p2="Needs your review", lines=["Missing signature","Date mismatch","Document to confirm"]),
 "agentlink": dict(brand="MARKETING", title="Your workspace", menu=[("i-grid","Overview"),("i-user","Website"),("i-doc","Flyers"),("i-link","Campaigns"),("i-mail","Newsletters")],
   tiles=[("Websites","3"),("Flyers","12"),("Campaigns","5"),("Guides","8")], p1="Campaign activity", bars=[88,72,50,33], p2="Leads inbox", lines=["New inquiry","Home value request","Open house sign-in"]),
 "email": dict(brand="EMAIL", title="Newsletters", menu=[("i-grid","Overview"),("i-mail","Campaigns"),("i-pen","Templates"),("i-people","Audiences"),("i-cal","Schedule")],
   tiles=[("Subscribers","3,200"),("Scheduled","4"),("Delivered","12k"),("Segments","6")], p1="Upcoming sends", bars=[90,60,45,28], p2="Audience segments", lines=["Past clients","Prospects","Referral partners"]),
 "nexus": dict(brand="NEXUS", title="Your AI, connected", menu=[("i-grid","Overview"),("i-people","CRM"),("i-mail","Email"),("i-cal","Calendar"),("i-home","Property data")],
   tiles=[("Tools connected","6"),("Requests today","18"),("Drafts to review","4"),("Tasks created","9")], p1="Workflow progress", bars=[92,74,52,30], p2="Drafted for your review", lines=["Follow-up text","Outreach email","Next task"]),
 "training": dict(brand="TRAINING", title="Your training hub", menu=[("i-grid","Overview"),("i-play","Live sessions"),("i-cap","Recordings"),("i-doc","Guides"),("i-chat","Support")],
   tiles=[("Upcoming","6"),("Team sessions","2"),("Guides","12"),("Questions","Open")], p1="Learning path", bars=[90,70,48,28], p2="Next sessions", lines=["Live training, Thursday","Team walkthrough","CRM question time"]),
 "crmservices": dict(brand="CRM SETUP", title="Your CRM", menu=[("i-grid","Overview"),("i-funnel","Pipelines"),("i-people","Contacts"),("i-gear","Automations"),("i-cap","Training")],
   tiles=[("Leads","180"),("Follow-ups due","14"),("Open tasks","27"),("Active deals","19")], p1="Pipeline stages", bars=[95,70,48,30], p2="Automations running", lines=["Lead routing","Follow-up plan","Onboarding"]),
}

def dk_laptop(c):
    menu = "".join(f'<li{" class=on" if i==0 else ""}>{ic(ico)}{t}</li>' for i,(ico,t) in enumerate(c["menu"]))
    tiles = "".join(f"<div><small>{k}</small><b>{v}</b></div>" for k,v in c["tiles"])
    bars = "".join(f'<i style="width:{w}%"></i>' for w in c["bars"])
    lines = "".join(f"<p>{l}</p>" for l in c["lines"])
    return f'''<figure class="dk-fig"><div class="dk-laptop" role="img" aria-label="Illustration of a {plain(c["title"]).lower()} screen on a laptop, sample view"><div class="dk-screen"><aside class="dk-side"><b>{c["brand"]}</b><ul>{menu}</ul></aside><div class="dk-main"><div class="dk-top"><h4>{c["title"]}</h4><span>Sample view</span></div><div class="dk-tiles">{tiles}</div><div class="dk-panels"><div><h5>{c["p1"]}</h5>{bars}</div><div><h5>{c["p2"]}</h5>{lines}</div></div></div></div><div class="dk-base"></div></div></figure>'''

def vis(kind, s=None):
    if kind == "home":
        rows = [("i-search","Discover","your goals, tools and gaps"),("i-layers","Design and build","custom pieces or configured tools"),("i-plug","Connect","your CRM, email and calendar"),("i-cap","Train and support","your team, on your tools")]
        return f'''<div class="eo-vis" role="img" aria-label="Illustration: Elevate Ops 360 connects your tools, implements workflows and trains your team"><div class="eo-vis-top">How we work with you <span>Illustration</span></div>{"".join(f'<div class="eo-vrow">{ic(i)}<b>{a}</b> <span>{b}</span></div>' for i,a,b in rows)}<div class="eo-vrow">{ic("i-check")}<b>Result</b> <span>tools your team actually uses</span></div>{eo_label()}</div>'''
    if kind in DK:
        return dk_laptop(DK[kind])
    if kind == "crm":
        return f'''<div class="eo-vis" role="img" aria-label="Illustrative CRM scorecard with sample data"><div class="eo-vis-top">CRM scorecard <span>Sample data</span></div><div class="eo-vis-grid"><div class="eo-stat"><b>2,400</b><small>Contacts</small></div><div class="eo-stat"><b>310</b><small>Likely duplicates</small></div><div class="eo-stat"><b>1,150</b><small>No activity in 12 months</small></div></div><div class="eo-vrow">Source A<div class="eo-bar"><i style="width:72%"></i></div><em>Strong</em></div><div class="eo-vrow">Source B<div class="eo-bar"><i style="width:38%"></i></div><em>Mixed</em></div><div class="eo-vrow">Source C<div class="eo-bar"><i style="width:14%"></i></div><em>Weak</em></div>{eo_label()}</div>'''
    if kind == "leads":
        return f'''<div class="eo-vis" role="img" aria-label="Illustrative prospect segments with sample data"><div class="eo-vis-top">Prospect segments <span>Sample data</span></div><div class="eo-pipe"><div><b>Segment 1</b><span>Highest priority</span></div><div><b>Segment 2</b><span>Nurture</span></div><div><b>Segment 3</b><span>Research further</span></div></div><p class="eo-cap" style="text-align:left">Delivered to your CRM with tags and fields set.</p>{eo_label()}</div>'''
    if kind == "tcp":
        st = ["Select contact or deal","Prepare documents","Review flags","Your approval","Dates and tasks","Sync to CRM"]
        return f'''<div class="eo-vis" role="img" aria-label="Transaction coordination workflow"><div class="eo-vis-top">The workflow <span>Six steps</span></div><div class="eo-pipe">{"".join(f"<div><b>{i+1}. {t}</b></div>" for i,t in enumerate(st))}</div><p class="eo-cap">You approve before anything is sent.</p></div>'''
    if kind == "agentlink":
        return f'''<div class="eo-vis" role="img" aria-label="Illustrative agent page on a phone, sample content"><div class="eo-phone"><div class="eo-ava">{ic("i-user")}</div><p style="text-align:center;font:800 .95rem var(--eo-head)">Your Name</p><p style="text-align:center;font-size:.8rem;color:var(--eo-slate)">Your brokerage</p><span class="eo-pill gold">Book a call</span><span class="eo-pill">Home value</span><span class="eo-pill">Buyer guide</span><span class="eo-pill">Open house</span></div>{eo_label()}</div>'''
    if kind == "workforce":
        emps = [("eva","Eva","Executive Assistant"),("rachel","Rachel","Receptionist"),("sonny","Sonny","Social Media"),("penny","Penny","Blog and SEO")]
        return f'''<div class="eo-vis"><div class="eo-vis-top">Marblism AI employees <span>Marblism artwork</span></div><ul class="eo-team">{"".join(f'<li><img src="/assets/marblism/team/{k}-320.webp" alt="{n}, Marblism AI employee, in Marblism comic-style illustration" width="320" height="320" loading="lazy">{n}<span>{r}</span></li>' for k,n,r in emps)}</ul><p class="eo-cap">Marblism is a third-party product. We set up, train and optimize it for you.</p></div>'''
    if kind == "email":
        return f'''<div class="eo-vis" role="img" aria-label="Illustrative newsletter layout, sample content"><div class="eo-vis-top">Newsletter layout <span>Sample</span></div><div class="eo-mail"><div class="hd">Your Brand | Monthly update</div><div>Headline and short intro for your audience.</div><div>Helpful content, market notes or news.</div><span class="bt">Call to action</span></div>{eo_label()}</div>'''
    if kind == "crmservices":
        items = ["Pipelines and stages","Custom fields and tags","Lead routing","Follow-up plans","Migration with checks","Team training"]
        return f'<div class="eo-vis"><div class="eo-vis-top">Typical setup scope <span>Examples</span></div>{"".join(f"<div class=\"eo-vrow\">{ic("i-check")}{i}</div>" for i in items)}<p class="eo-cap">Confirmed for your platform during scoping.</p></div>'
    return ""

# ---------------- pages ----------------
def marketing_mockups():
    import random
    rnd = random.Random(7)
    def _on(i):
        r, c = divmod(i, 9)
        if (r < 3 and c < 3) or (r < 3 and c > 5) or (r > 5 and c < 3): return (r in (0,2) or c in (0,2) or (r==1 and c==1)) if (r<3 and c<3) or (r<3 and c>5) or (r>5 and c<3) else False
        return rnd.random() > .5
    qr = "".join('<i class="on"></i>' if _on(i) else '<i></i>' for i in range(81))
    laptop = f'''<figure class="mk-fig"><div class="mk-laptop" role="img" aria-label="Illustration of an agent website on a laptop, sample content"><div class="mk-screen"><div class="mk-nav"><b>Your Name</b><span>Buy</span><span>Sell</span><span>Contact</span></div><div class="mk-hero"><h4>Find your next home</h4><p>Your brokerage | Your market</p><span class="mk-btn">Book a call</span></div><div class="mk-cards"><div><i class="p1"></i><b>Featured listing</b></div><div><i class="p2"></i><b>Featured listing</b></div><div><i class="p3"></i><b>Featured listing</b></div></div></div><div class="mk-base"></div></div><figcaption>Agent and property websites</figcaption></figure>'''
    flyer = f'''<figure class="mk-fig"><div class="mk-flyer" role="img" aria-label="Illustration of an open house flyer with a QR code, sample content"><div class="mk-band">OPEN HOUSE</div><div class="mk-photo"></div><h4>Sample listing address</h4><p>Saturday, 1 to 3 PM</p><ul><li>Bedrooms and baths</li><li>Neighborhood highlights</li><li>Your brokerage logo</li></ul><div class="mk-foot"><div class="mk-qr">{qr}</div><span><b>Your Name</b>Scan for details</span></div></div><figcaption>Listing flyers with QR codes</figcaption></figure>'''
    phone = '''<figure class="mk-fig"><div class="mk-phone" role="img" aria-label="Illustration of a campaign page on a phone, sample content"><div class="mk-notch"></div><div class="mk-pscreen"><span class="mk-tag">Just sold</span><div class="mk-photo sm"></div><h4>What is your home worth?</h4><p>Get a free home value from Your Name.</p><div class="mk-field">Name</div><div class="mk-field">Email</div><span class="mk-btn full">Get my home value</span></div></div><figcaption>Campaign pages and forms</figcaption></figure>'''
    return sec(head_sec("See it", "Your marketing, looking like one brand", "A few examples of what you can put in front of clients.") + f'<div class="mk-grid">{laptop}{flyer}{phone}</div>' + eo_label(), "deep")

PHOTOS = {
 "custom-solutions": ("card-business.jpg","A team gathered around a table in a modern conference room"),
 "crm-analysis-cleanup": ("card-legal.jpg","Bright office desk with a notebook, ready for focused work"),
 "lead-generation": ("card-real-estate.jpg","Modern home exterior at sunset"),
 "transaction-coordination-pro": ("card-real-estate.jpg","Modern home exterior at sunset"),
 "elevate-marketing": ("card-real-estate.jpg","Modern home exterior at sunset"),
 "email-newsletter": ("card-legal.jpg","Bright office desk with a notebook, ready for focused work"),
 "crm-services": ("card-academy.jpg","Conference room set up for a training session"),
}
def photo_split(s, who_html):
    ph = PHOTOS.get(s["slug"])
    if not ph: return who_html
    img = f'<img class="eo-photo" src="/assets/{ph[0]}" alt="{ph[1]}" width="640" height="397" loading="lazy" decoding="async">'
    return sec(f'<div class="eo-split eo-photo-split">{img}<div>{head_sec("Who it is for", "Built for people like you", left=True)}{ticks(s["audience"])}</div></div>', "white")

def industries_section():
    cols = ""
    for sid, title, icon, who_, items in INDUSTRIES:
        note = f'<p class="eo-note" style="margin-top:14px">{LEGAL_NOTE}</p>' if sid == "legal" else ""
        cols += f'<div class="eo-panel" id="{sid}"><span class="eo-ico">{ic(icon)}</span><h3>{title}</h3><p style="color:var(--eo-slate);margin:6px 0 12px">{who_}</p>{ticks(items)}{note}</div>'
    return sec(head_sec("Examples by industry", "What we can build for your business", "Every project is designed with you around your tools, team and goals. These are examples of what we build.") + f'<div class="eo-grid eo-ind">{cols}</div>', "deep")

def crm_industries_section():
    data = [
     ("i-home", "Real estate", ["Lead routing, stages and follow-up campaigns so new inquiries get an owner and a next step","Cleanup, tags and smart lists so past clients and sphere do not go quiet","Pipeline views that show who is following up and what is overdue","Transaction workflows and client onboarding that do not depend on memory"]),
     ("i-brief", "Business", ["Capture inquiries, route them and follow up on a schedule","A sales pipeline with stages that match how you actually sell","Nurture campaigns and workflows that keep prospects and customers warm","Customer onboarding and team training, with less retyping between tools"]),
     ("i-scale", "Law firms and professional practices", ["Client intake and follow-up in one place","Deadline and task reminders your team will actually use","Training so the whole staff uses the system","Confidentiality and review built into how it is set up"]),
    ]
    cols = "".join(f'<div class="eo-panel"><span class="eo-ico">{ic(i)}</span><h3>{t}</h3>{ticks(items)}</div>' for i, t, items in data)
    return sec(head_sec("For your type of business", "CRM services for real estate, business and law firms", "The same careful setup, tuned to how your team works.") + f'<div class="eo-grid eo-ind">{cols}</div><p class="eo-note" style="margin:22px auto 0;max-width:760px">Need something beyond a CRM? See the <a href="/solutions/custom-solutions/#business">custom solutions we build for real estate, business and law firms</a>.</p>', "deep")

STREAMLINED = {"custom-solutions", "crm-analysis-cleanup", "lead-generation", "transaction-coordination-pro", "elevate-marketing", "email-newsletter", "crm-services"}

def solution_page(s):
    if s["slug"] in URL_OVERRIDE: return
    path = f"/solutions/{s['slug']}/"
    crumbs = f'<p class="eo-crumbs"><a href="/solutions/">Solutions</a> / {s["name"]}</p>'
    banner = ""
    h = hero(s["h1"], s["lede"], s["name"], vis(s["visual"], s), crumbs, banner=banner)
    who = photo_split(s, sec(head_sec("Who it is for", "Built for people like you", left=True) + ticks(s["audience"]), "white"))
    gets = sec(head_sec("What you get", "What we can build for you" if s["slug"] == "custom-solutions" else "What this includes") + cards([info_card("i-check", t, d) for t, d in s["gets"]]))
    how = sec(head_sec("How it works", "A clear path from first call to results") + steps(s["steps"]), "white")
    plan = ""
    conf = sec(head_sec("Good to know", "What we confirm up front", left=True) + ticks(s["confirm"]), "deep")
    f = sec(head_sec("Questions", "Frequently asked questions") + faq(s["faq"]), "white")
    rel = sec(head_sec("Related", "Often paired with") + cards([sol_card(BY_SLUG[r]) for r in s["related"]]))
    extra = ""
    mb = ""
    if s["slug"] == "ai-workforce":
        mb = ai_extra()
        extra = '<script src="/marblism/marblism.js" defer></script>'
    schema = {"@context": "https://schema.org", "@type": "Service", "name": plain(s["name"]), "description": s["desc"], "provider": {"@type": "Organization", "name": "Elevate Ops 360", "url": SITE}, "url": SITE + path}
    showcase = marketing_mockups() if s["slug"] == "elevate-marketing" else ""
    if s["slug"] == "crm-services":
        showcase = sec('<div class="eo-head"><h2>Technology should support your people, not become another job.</h2><p>We choose the approach around the problem. Depending on the work, that may involve CRM improvements, automation, reporting, training or AI-assisted tools with appropriate human review. We will discuss what fits your systems and permissions before proposing a solution.</p></div>', "")
    ind = industries_section() if s["slug"] == "custom-solutions" else (crm_industries_section() if s["slug"] == "crm-services" else "")
    if s["slug"] in STREAMLINED:
        note = '<section class="eo-sec white tight"><div class="eo-wrap"><p class="eo-note" style="margin:0 auto;max-width:820px">Results depend on your market, your offer and your follow-up, and we do not guarantee leads. Outreach goes only to people you have permission to contact.</p></div></section>' if s["slug"] == "lead-generation" else ('<section class="eo-sec white tight"><div class="eo-wrap"><p class="eo-note" style="margin:0 auto;max-width:820px">We bring these capabilities to the CRMs we serve, including Follow Up Boss, BoldTrail, Lofty, GoHighLevel, BoomTown and SureSend, wherever your CRM and plan support them.</p></div></section>' if s["slug"] == "crm-services" else "")
        audit = f'<section class="eo-sec deep"><div class="eo-wrap"><div class="eo-panel" style="max-width:860px;margin:0 auto;text-align:center"><span class="eo-kicker">Start here</span><h2 style="font-size:clamp(1.7rem,3vw,2.3rem);margin:6px 0 10px">Start with a free CRM audit.</h2><p style="color:var(--eo-slate);margin:0 auto 18px;max-width:60ch">We review your CRM through secure, read-only access and show you what we find. Nothing changes until you approve it.</p><div class="eo-cta-row" style="justify-content:center"><a class="btn btn-teal" href="{CAL}" data-track="audit-book">Book your free audit</a></div></div></div></section>' if s["slug"] == "crm-analysis-cleanup" else ""
        body = h + showcase + who + gets + audit + note + ind + rel + f + cta_band()
    else:
        body = h + showcase + (f'<div class="promo" data-promo="webinar"></div>' if s["slug"] == "ai-workforce" else "") + who + gets + ind + mb + how + plan + conf + f + rel + cta_band()
    page(path, s["title"], s["desc"], body, noindex=not s["index"], schema=schema, extra_js=extra)

EMPS = [("eva","Eva","Executive Assistant","Emails answered, meetings booked, notes taken."),
        ("sonny","Sonny","Social Media Manager","Spots what is trending and creates posts and videos for your business."),
        ("stan","Stan","Lead Generation","Finds ideal customers and follows up until they reply."),
        ("walter","Walter","Website Builder","Builds your website and keeps improving it after launch."),
        ("penny","Penny","Blog Writer and SEO Expert","Writes blog content and helps your business get found on Google and in AI search."),
        ("rachel","Rachel","Receptionist","Answers calls day and night and books jobs into your calendar."),
        ("linda","Linda","Legal Assistant","Handles legal research and contract review. Not legal advice; a licensed professional stays in charge."),
        ("allison","Allison","Account Executive (beta)","Answers and makes customer calls and follows up with leads.")]

def ai_extra():
    team = '<ul class="eo-emps">' + "".join(f'<li class="eo-emp"><img src="/assets/marblism/team/{k}-320.webp" alt="{n}, Marblism AI employee, shown in Marblism comic-style illustration" width="320" height="320" loading="lazy"><h3>{n}</h3><p class="role">{r}</p><p>{d}</p></li>' for k, n, r, d in EMPS) + "</ul>"
    team_sec = sec(head_sec("The Marblism team", "Meet the AI employees we implement", "Each AI employee has a defined role. Start with one, or build a team that covers the work you want off your plate.") + team + '<p class="eo-note" style="margin-inline:auto">Marblism is a third-party product, not owned by Elevate Ops 360. Roles and availability are set by Marblism and can change. Illustrations are Marblism artwork. Logos and product names belong to their owners.</p>', "deep")
    vids = '''<section class="eo-sec white" id="videos" data-video-showcase hidden><div class="eo-wrap"><div class="eo-head"><span class="eo-kicker">In action</span><h2>See AI employees at work</h2><p>Short demonstrations of AI employees and connected workflows.</p></div><ul class="vs-filters" aria-label="Filter videos"></ul><ul class="vs-grid"></ul></div></section>'''
    native = sec(head_sec("Who does what", "We are clear about what is native and what we add", left=True) + cards([
        info_card("i-bot","Marblism native","What Marblism's AI employees and integrations do on their own, including its Follow Up Boss integration. Set by Marblism."),
        info_card("i-cap","Elevate Ops 360 implementation","Our setup, training, workflow design and optimization that put your AI employees to work in your business."),
        info_card("i-plug","Nexus-powered, where it fits","Our own integration technology can extend approved workflows when configuration is not enough. Optional, and confirmed per project.")]), "white")
    return team_sec + vids + native

LEGACY_HOME = open(os.path.join(ROOT, "site-src", "legacy-index.html")).read()
def legacy_sec(sid):
    m = re.search(r'<section class="[^"]*" id="%s".*?</section>' % sid, LEGACY_HOME, re.S)
    out = m.group(0)
    if sid == "nexus":
        strip = '<div class="eo-nx-strip"><div><b>More than 4,900 business apps</b><span>Nexus connects your AI to your CRM, email, calendar, documents, marketing tools and more.</span></div><div><b>Need just the MCP?</b><span>That works too. Agencies and builders can use Nexus as a standalone MCP server.</span></div><a class="btn btn-gold" href="/nexus/#mcp-option">See the options</a></div>'
        i = out.rfind("</section>")
        j = out.rfind("</div>", 0, i)
        out = out[:j] + strip + out[j:]
    if sid == "works-with":
        out = out.replace('Nexus, our integration technology, connects them.', 'Nexus, our integration technology, connects them, and reaches more than 4,900 business apps.')
        out = out.replace('<span class="chip">and more</span></div></div>', '<span class="chip">and more</span></div><h3 style="margin-top:26px">Business apps</h3><p style="font-size:1.05rem;line-height:1.5;margin:6px 0 0"><b>More than 4,900.</b> Email, calendars, documents, marketing tools and the other business apps you already use.</p></div>', 1)
    return out.replace('AgentLink','Elevate Marketing').replace('scoped to your needs','built around your needs').replace('href="#solutions"', 'href="/solutions/"').replace('href="#top"','href="/"').replace('href="#consult"','href="'+CAL+'"')

def academy_section(page=False):
    form = f'''<form class="eo-acad-form" action="{FORM}" method="POST"><input type="hidden" name="_subject" value="Elevate Academy updates signup"><input type="hidden" name="source" value="{"academy-page" if page else "home"}-academy-signup"><p class="hp" aria-hidden="true"><label>Leave this field empty<input type="text" name="_gotcha" tabindex="-1" autocomplete="off"></label></p><label for="acad-email{"-p" if page else ""}">Get training dates and Academy news</label><div class="row"><input id="acad-email{"-p" if page else ""}" type="email" name="email" required autocomplete="email" placeholder="Your email"><button class="btn btn-gold" type="submit">Join the list</button></div><small>We email training dates and Academy news. Reply to any email to unsubscribe.</small></form>'''
    h = "h1" if page else "h2"
    past_li = f'<li>{ic("i-cap")}<span><b>Past trainings</b> Log in to the Training Academy to watch past trainings, videos and walkthroughs.</span></li>' if page else ""
    btn1 = '<a class="btn btn-teal" href="#events" data-track="academy-events">See upcoming events</a><a class="btn btn-ghost-light" href="https://academy.elevateops360.com/" target="_blank" rel="noopener" data-track="academy-open">Open the Training Academy</a>' if page else '<a class="btn btn-teal" href="/academy/" data-track="home-academy">Explore Elevate Academy</a><a class="btn btn-ghost-light" href="/live/" data-track="home-academy-live">See upcoming training</a>'
    out = f'''<section class="eo-acad" id="{"top" if page else "academy"}"><div class="eo-wrap eo-acad-grid"><div>
<span class="eo-kicker">Elevate Academy</span><{h}>Learn to put AI to work in your business.</{h}>
<p class="eo-lede">Live training, recordings and hands-on learning to help you and your team adopt, optimize and get results. Join the Elevate Ops 360 learning community.</p>
<ul class="eo-acad-list"><li>{ic("i-play")}<span><b>Live training</b> Elevate Live, Thursdays at 7:30 PM Eastern, starting January 7, 2027.</span></li><li>{ic("i-cal")}<span><b>Events calendar</b> See what is coming up and save your spot.</span></li>{past_li}</ul>
<div class="eo-cta-row">{btn1}</div>
{form}</div>
<img class="eo-photo" src="/assets/card-academy.jpg" alt="Conference room set up for a training session" width="640" height="397" {"" if page else 'loading="lazy" '}decoding="async"></div></section>'''
    return '<div class="eo-page">' + out + '</div>' if page else out

def home():
    hero_m = re.search(r'<section class="hero" id="top">.*?</section>\s*<a class="training-bar".*?</a>', LEGACY_HOME, re.S)
    hero_h = hero_m.group(0)
    hero_h = hero_h.replace("Practical solutions for your business", "Elevate Ops 360")
    hero_h = re.sub(r'<h1>.*?</h1>', '<h1>Business Technology <em>Built Around You.</em></h1>', hero_h, flags=re.S)
    hero_h = re.sub(r'<p class="lede">.*?</p>', '<p class="lede">Elevate Ops 360 builds custom applications, improves CRM performance, develops lead generation systems and helps teams put AI employees to work. We connect your tools, implement workflows and train your team to use them.</p>', hero_h, flags=re.S)
    hero_h = hero_h.replace('href="#solutions"', 'href="/solutions/"').replace('https://www.elevateops360.com/live/', '/live/')
    sols = sec(head_sec("Solutions", "Nine ways we help", "We build it. We connect it. We implement it. We maintain it. Find the problem you are solving, and each solution links to a page with what you get and how it works.") + cards([sol_card(x) for x in SOLUTIONS]))
    how = sec(head_sec("How we work", "Discover. Design. Build. Test. Train. Support.", "The same careful path on every project, so there are no surprises.") + steps(HOW_STEPS) + '<div class="eo-cta-row" style="justify-content:center"><a class="btn btn-ghost" href="/how-it-works/">See how it works</a></div>', "white")
    tr = sec(head_sec("Training and support", "We do not hand over tools and disappear", "Training for you and your team, written guides, and the support terms we agree on up front.") + cards([
        info_card("i-cap","Training","Individual and team sessions on your CRM, your new tools and connected AI workflows."),
        info_card("i-people","Elevate Academy and Elevate Live","Free learning resources and live sessions from the Elevate Ops 360 team."),
        info_card("i-shield","Agreed support","Support and maintenance terms are written into your agreement.")]) + '<div class="eo-cta-row" style="justify-content:center"><a class="btn btn-ghost" href="/training-support/">Training and support</a></div>', "white")
    schema = {"@context": "https://schema.org", "@type": "Organization", "name": "Elevate Ops 360", "url": SITE, "logo": SITE + "/logo-web.png", "email": EMAIL}
    body = (hero_h + '<div class="eo-page">' + sols + '</div>' + legacy_sec("crm-services") + legacy_sec("nexus") + legacy_sec("works-with") + legacy_sec("more-how") + legacy_sec("marblism")
            + '<div class="eo-page">' + academy_section() + tr + cta_band("Let's talk about your business.") + '</div>')
    page("/", "Business Technology Built Around You", "Elevate Ops 360 builds custom applications, improves CRM performance, develops lead generation systems and helps teams put AI employees to work.", body, schema=schema, legacy_css=True, body_class="")

def solutions_index():
    h = hero("The complete Elevate Ops 360 portfolio.", "Nine solutions that work together. Start with the problem you want solved, and we will recommend the right place to begin.", "Solutions", ctas=True)
    body = h + sec(head_sec("All solutions", "Find the right starting point") + cards([sol_card(s) for s in SOLUTIONS])) + sec(head_sec("Not sure?", "Tell us the problem. We will point you.", "Most clients start with a CRM review, a custom tool, or AI employees, and add more over time.", ) + f'<div class="eo-cta-row" style="justify-content:center"><a class="btn btn-gold" href="{CAL}">Book a Strategy Call</a></div>', "white") + cta_band()
    page("/solutions/", "Solutions", "Custom solutions, CRM analysis and cleanup, lead generation, Elevate Marketing, AI workforce, email and newsletters, and CRM services from Elevate Ops 360.", body)

def duo(a, b):
    def im(x): return f'<img src="/assets/{x[0]}" alt="{x[1]}" width="640" height="420" loading="lazy" decoding="async">'
    return f'<section class="eo-sec eo-duo-sec"><div class="eo-wrap"><div class="eo-duo">{im(a)}{im(b)}</div></div></section>'
P_TEAM=("card-business.jpg","A team gathered around a table in a modern conference room")
P_DESK=("card-legal.jpg","Bright office desk with a notebook, ready for focused work")
P_TRAIN=("card-academy.jpg","Conference room set up for a training session")
P_HOME=("card-real-estate.jpg","Modern home exterior at sunset")
P_LIVING=("stock/home-living.jpg","Bright, comfortable living room")
P_EXT=("stock/home-exterior.jpg","Front of a welcoming home")

def how_it_works():
    h = hero("A clear process, from first call to ongoing support.", "Every project follows the same careful path. You always know what happens next, who is doing it and what it will take.", "How it works")
    det = [("Discover","We start by listening. We learn your goals, your team, the tools you use and where time is lost. You leave the call knowing whether we are the right fit."),
           ("Design","We define requirements, integrations and security needs, then agree on scope, timeline and responsibilities in writing."),
           ("Build or configure","We build custom pieces or configure existing tools such as Marblism and your CRM. We favor proven tools over custom work wherever that serves you."),
           ("Test","We test with real scenarios and fix issues before your team depends on the result."),
           ("Train","We train the people who will use it, and leave clear guides they can come back to."),
           ("Support","We provide the support terms we agreed on, review how things are working and help you improve.")]
    body = h + sec(head_sec("Six steps", "What to expect") + steps(det), "white") + duo(P_TEAM, P_DESK) + sec(head_sec("Our principles", "How we make decisions") + cards([
        info_card("i-shield","Read first, change with approval","We analyze before we change anything, and we get your approval for the specific changes."),
        info_card("i-check","Clear scope","You know what is included, what it takes and who does what before work begins."),
        info_card("i-plug","Use what exists","We favor existing tools and supported integrations, and build custom only where there is a real gap."),
        info_card("i-people","You stay in control","Important steps have a person's approval, and you own the decisions.")])) + cta_band()
    page("/how-it-works/", "How It Works", "Discover, design, build or configure, test, train and support: the Elevate Ops 360 process for every project.", body)

def photo_row(img, alt, inner, cls="white", flip=False):
    pic = f'<img class="eo-photo" src="/assets/{img}" alt="{alt}" width="640" height="397" loading="lazy" decoding="async">'
    cols = (f'<div>{inner}</div>{pic}') if flip else (f'{pic}<div>{inner}</div>')
    return sec(f'<div class="eo-split eo-photo-split">{cols}</div>', cls)

def training():
    h = hero("Training and support that keeps your tools working.", "A tool only helps when people use it well. We train you and your team, give you resources to keep learning and stay available as your needs change.", "Training &amp; Support", dk_laptop(DK["training"]))
    intro = photo_row("card-academy.jpg", "Conference room set up for a training session", head_sec("Training", "Learn it, then use it", left=True) + ticks(["One-on-one sessions on your CRM, Elevate Marketing or your AI employees","Team sessions built around your process","Training on your CRM and connected Marblism AI employees","Clear written guides for the things you will want to look up later"]), "white")
    keep = sec(head_sec("Keep learning", "Free resources from the team") + cards([
        f'<a class="eo-card" href="/academy/"><span class="eo-ico">{ic("i-cap")}</span><h3>Elevate Academy</h3><p>Learning resources, events and videos from Elevate Ops 360.</p><span class="eo-more">Visit the Academy {ic("i-arrow")}</span></a>',
        f'<a class="eo-card" href="/live/"><span class="eo-ico">{ic("i-play")}</span><h3>Elevate Live</h3><p>Our weekly live session, held Thursdays at 7:30 PM Eastern, starting January 7, 2027.</p><span class="eo-more">Register {ic("i-arrow")}</span></a>',
        f'<a class="eo-card" href="/blog/"><span class="eo-ico">{ic("i-doc")}</span><h3>Blog</h3><p>Practical articles on CRM, AI and running a modern real estate business.</p><span class="eo-more">Read the blog {ic("i-arrow")}</span></a>']))
    support = photo_row("card-business.jpg", "A team gathered around a table in a modern conference room", head_sec("Support", "After launch, we are still here", "Support and maintenance terms are agreed in writing before work begins, so you know what is included.", left=True) + ticks(["Questions answered as your team learns","Check-ins to see what is working","Adjustments as your business changes","Clear terms for ongoing maintenance, where applicable"]), "deep", flip=True)
    body = h + intro + keep + support + cta_band("Want training for your team?")
    page("/training-support/", "Training and Support", "Individual and team training, Elevate Academy, Elevate Live and agreed support from Elevate Ops 360.", body)

def who():
    h = hero("Real estate first. Built for many kinds of business.", "Real estate is our flagship market, and our custom solutions serve businesses across industries. Find yourself below, or tell us what you do.", "Who we work with")
    blocks = ""
    for t, i, d, rel in AUDIENCES:
        blocks += f'<div class="eo-card"><span class="eo-ico">{ic(i)}</span><h3>{t}</h3><p>{d}</p><p><b>Often starts with:</b> ' + ", ".join(f'<a href="{surl(BY_SLUG[r])}">{plain(BY_SLUG[r]["name"])}</a>' for r in rel) + "</p></div>"
    body = h + sec(head_sec("Our clients", "Find yourself", "We are honest about fit. If we are not the right team, we will say so.") + cards([blocks]), "white").replace('<div class="eo-grid ">', '<div class="eo-grid eo-who">') + duo(P_HOME, P_TEAM) + sec('<div class="eo-panel" style="max-width:820px;margin:0 auto"><h3>Law firms and professional services</h3><p>Law firms, medical-legal teams, consultants and other professional practices can use Custom Solutions, CRM Services and AI Workforce Solutions. We tailor the approach to your confidentiality and oversight needs. See the <a href="/solutions/custom-solutions/#legal">legal examples</a> and the <a href="/solutions/custom-solutions/#business">business examples</a>.</p></div>') + cta_band()
    page("/who-we-work-with/", "Who We Work With", "Elevate Ops 360 works with real estate teams, brokerages, investors, developers and other businesses.", body)

def about():
    h = hero("Technology built by people who understand the work.", "Elevate Ops 360 designs, builds and implements business technology that helps organizations manage relationships, generate opportunities, communicate and streamline operations.", "About")
    story = f'''<div class="eo-split"><div><img src="/assets/sherri-headshot.jpg" alt="Portrait of Sherri Parsons, Founder of Elevate Ops 360" width="520" height="520" loading="lazy" style="border-radius:18px;box-shadow:0 18px 50px rgba(5,20,38,.14)"></div><div><span class="eo-kicker">Founder</span><h2 style="font-size:clamp(1.8rem,3vw,2.4rem);margin-bottom:14px">Sherri Parsons</h2><p style="color:var(--eo-slate);margin-bottom:14px">Sherri is the founder of Elevate Ops 360, a licensed real estate agent since 2017, a HUD-certified housing counselor and the leader of a real estate team in Hampton Roads, Virginia.</p><p style="color:var(--eo-slate)">She built Elevate Ops 360 because she kept running into the same problem: powerful technology that nobody had time to set up properly. Our work is making technology fit the way real people work.</p></div></div>'''
    body = h + sec(story, "white") + duo(P_TRAIN, P_LIVING) + sec(head_sec("What we believe", "Our approach") + cards([
        info_card("i-people","People first","Technology should make your day easier, not add another login."),
        info_card("i-check","Honest by default","We say what is ready and what is not. We do not overpromise."),
        info_card("i-plug","One team, connected tools","We connect what you already use rather than start over."),
        info_card("i-cap","Teach, do not just deliver","We train your team so the work keeps paying off.")])) + cta_band("Let's see if we are a fit.")
    page("/about/", "About", "Elevate Ops 360 is a business technology company founded by Sherri Parsons, with deep experience in real estate.", body)

def mcp_cards_section():
    return '<span id="mcp-option"></span>' + sec(head_sec("For agencies and builders", "Need just the MCP? That works too.", "Nexus is also available as a standalone MCP server. Agencies and technical teams use it to connect AI tools to a CRM and to build solutions for their own clients.") + cards([
        info_card("i-plug","MCP only","Use Nexus's CRM tools with the AI assistant you already use, without any of our packaged solutions."),
        info_card("i-people","Build for your clients","Agencies use Nexus behind the solutions they build and run for other businesses."),
        info_card("i-gear","Choose your tools","Turn tools on or off per account, so each setup has only the access it needs.")]) + f'<div class="eo-cta-row" style="justify-content:center;margin-top:24px"><a class="btn btn-teal" href="/contact/" data-track="nexus-mcp-contact">Contact us for pricing</a></div>', "deep")
    onboard = sec(head_sec("Onboarding", "Up and running in one session", "You do not set it up alone. We connect everything with you, live.") + steps([("Book your working session","30 minutes with the Elevate Ops 360 team. We set everything up with you, live."),("Connect your tools","Authorize your CRM, email and calendar. No code, no IT department."),("Connect your AI","One link. Works with Claude, ChatGPT, Perplexity, Gemini and other AI assistants."),("Start working differently","Give your AI instructions that actually execute.")]), "white")

def nexus_page():
    vis_chat = dk_laptop(DK["nexus"])
    h = hero("Nexus powers the solutions we build for you.", "Elevate Ops 360 builds the solutions. Nexus is the integration technology that powers them, connecting the AI you already use to your CRM and business systems through permissioned access.", "The technology behind our solutions", vis_chat, ctas=False).replace('</div></div></section>', f'<div class="eo-cta-row"><a class="btn btn-teal" href="{CAL}" data-track="nexus-book">Book a Strategy Call</a><a class="btn btn-ghost-light" href="#how" data-track="nexus-how">See how it works</a></div></div></div></section>', 1) if False else hero("Nexus powers the solutions we build for you.", "Elevate Ops 360 builds the solutions. Nexus is the integration technology that powers them, connecting the AI you already use to your CRM and business systems through permissioned access.", "The technology behind our solutions", vis_chat)
    stats = sec('<div class="eo-nx-strip" style="margin-top:0"><div><b>More than 4,900 business apps</b><span>Nexus connects your AI to your CRM, email, calendar, documents, marketing tools and more.</span></div><div><b>Need just the MCP?</b><span>That works too. Agencies and builders can use Nexus as a standalone MCP server.</span></div><a class="btn btn-gold" href="#mcp-option" data-track="nexus-mcp-strip">See the options</a></div>', "nxd")
    problem = sec(head_sec("The problem", "Your tools do not talk to each other. So you became the messenger.", "You have a CRM, email, a calendar, property data, marketing tools and an AI that is smart enough to help with all of it, except it cannot touch any of it. So every workflow runs through you.") + '''<div class="eo-grid" style="grid-template-columns:repeat(auto-fit,minmax(min(100%,340px),1fr))"><div class="eo-card"><h3>Without Nexus</h3><ol style="margin:8px 0 0 18px;color:var(--eo-slate)"><li>Ask AI to write a follow-up</li><li>Open your CRM and find the contact</li><li>Copy the history</li><li>Paste it into the AI</li><li>Send it yourself</li><li>Update the CRM yourself</li></ol></div><div class="eo-card"><h3>With Nexus</h3><p style="font-style:italic">"Pull this lead, review our history, research the property, draft a follow-up and create my next task."</p><p>One connection, and your AI can read your CRM, research the property, draft the follow-up and set the next task, while you stay focused on clients.</p></div></div>''')
    how = f'<span id="how"></span>' + sec(head_sec("The solution", "One connection between your AI and your CRM", "Nexus removes you as the middleman, through the official authorizations on your own accounts.") + cards([
        info_card("i-bot","Your AI","Claude, ChatGPT, Perplexity, Gemini and other AI assistants."),
        info_card("i-plug","Nexus connection layer","Permissioned access between your AI and your tools."),
        info_card("i-people","Your CRM and tools","Contacts, history, tasks, email, calendar and property data.")]) + '<div style="margin-top:22px">' + ticks(["Your data stays in your tools. Nexus is the bridge, not a new database your clients live in.","The AI you already use. Nothing new to learn.","You stay in control. Drafts are for your review, and features vary by CRM and account permissions."]) + '</div>')
    featured = sec(head_sec("Featured workflow", "Start with the one that pays for itself: Dead Database Revival", "Your database is the cheapest source of listings you own, and the most neglected. Nexus checks current ownership and equity, ranks the opportunities and drafts personalized outreach for each one, for your review.") + f'<div class="eo-cta-row" style="justify-content:center"><a class="btn btn-teal" href="{CAL}" data-track="nexus-revival">Book a Strategy Call</a></div><p class="eo-cap">We can run this on your database during the working session. Results depend on your database.</p>', "white")
    wf = [("Direct Mail Campaigns","Send a postcard to everyone in my farm who has owned 7+ years, then remind me to follow up.","Build a mailing list from your CRM or property data, prepare physical mail and track the follow-up from the same conversation. Mail is prepared for your review before it goes out."),
          ("Speed-to-Lead in Seconds","New lead just came in. Pull their history, draft an intro text and create tomorrow's follow-up task.","The 15 to 20 minute intake, done in seconds: lead history pulled from your CRM, intro drafted for your review, follow-up task set."),
          ("Daily Operations Briefing","Give me my morning briefing: open deals, tasks due today, new leads overnight and contacts I have not touched in 30+ days.","Open deals, tasks due, overnight leads and untouched contacts, in your hands before coffee."),
          ("Past Client Equity Outreach","Pull past clients who bought between 2019 and 2022, run a current valuation on their home and draft a personalized equity email.","Past buyers, current valuation and a personalized equity email, drafted for your review."),
          ("Geographic Farming","Build a list of absentee owners within 15 minutes of my last listing. Skip trace them, run DNC checks and sort by equity.","Absentee owners near your last listing, skip-traced, DNC-checked and sorted by equity."),
          ("Pre-Foreclosure Lead Research","Search distressed homeowners in my county, skip trace the owners, run DNC checks and log the ones who clear to my CRM with a pre-foreclosure tag.","Distressed homeowner search, skip trace, DNC check and CRM logging in one request.")]
    wcards = "".join(f'<div class="eo-card"><h3>{t}</h3><p style="font-style:italic">"{q}"</p><p>{d}</p></div>' for t, q, d in wf)
    flows = sec(head_sec("Product capabilities", "What you can ask Nexus to do", "These are workflows the Parsons Real Estate Team runs. Capabilities vary by CRM, data sources and account permissions, and we confirm what works with your setup.") + f'<div class="eo-grid">{wcards}</div>')
    agency = mcp_cards_section()
    faqs = faq([("I barely use AI. Is this over my head?","If you can type a sentence, you can use Nexus. And you do not set it up alone. We connect everything with you and run your first workflow."),
        ("I'm not techy. Who connects everything?","We do, with you, live on your onboarding call. You authorize your tools; we handle the rest. No code, no IT department."),
        ("What AI do I need?","Claude, ChatGPT, Perplexity, Gemini or another AI assistant you already use. If you are not using one yet, we will help you pick."),
        ("Is my client data safe?","Nexus connects through your own accounts' official authorizations. Your data stays in your CRM and your tools. Nexus is the bridge, not a new database your clients live in."),
        ("What CRM do I need?","Nexus supports Follow Up Boss, BoldTrail, Lofty, GoHighLevel, BoomTown, SureSend, Monday, Salesforce, HubSpot, Zoho, Pipedrive, Close, Attio, Capsule, Keap, ActiveCampaign, Apollo and Affinity. Bring yours to the working session. If it cannot connect, we will tell you."),
        ("How much does it cost?","Pricing depends on how you want to use Nexus. <a href=\"/contact/\">Contact us for pricing</a> or book a strategy call.")])
    faqs_sec = sec(head_sec("Questions", "The honest answers") + faqs, "white")
    cta = cta_band("Your next listing is probably already in your database.", "Bring your CRM and your AI to a 30-minute Strategy Call. We will walk through your workflow and show how Nexus connects live.")
    pre = '<div class="eo-page">'
    body = pre + h + stats + agency + flows + '</div>' + legacy_sec("works-with") + pre + faqs_sec + cta + '</div>'
    schema = {"@context": "https://schema.org", "@type": "Service", "name": "Nexus", "description": "Integration technology connecting your AI assistant to your CRM and business apps.", "provider": {"@type": "Organization", "name": "Elevate Ops 360", "url": SITE}, "url": SITE + "/nexus/"}
    page("/nexus/", "Nexus: Connect Your AI to Your CRM", "Nexus is the integration technology behind Elevate Ops 360 solutions. It connects the AI you already use to your CRM and business systems through permissioned access.", body, schema=schema, legacy_css=True, body_class="")

def faq_page():
    from faq_items import FAQ_ITEMS
    items = [(q, "<p>" + a + "</p>") for q, a in FAQ_ITEMS]
    items += [("What does Elevate Ops 360 offer?", "<p>Eight solutions: Custom Solutions, CRM Analysis and Cleanup, Lead Generation, Transaction Coordination Pro, Elevate Marketing, AI Workforce Solutions, Email and Newsletter Solutions, and CRM Services. See the <a href=\"/solutions/\">solutions overview</a>.</p>"),
              ("Do you provide training?", "<p>Yes. We offer individual and team training, plus Elevate Academy and Elevate Live. See <a href=\"/training-support/\">Training and Support</a>.</p>")]
    h = hero("Common questions, answered.", "Straight answers about how we work, what we do and what to expect. Do not see yours? Book a strategy call or send us a note.", "FAQ", ctas=False)
    body = h + sec(head_sec("Questions", "What people ask us most") + faq(items), "white") + cta_band("Still have a question?")
    page("/faq/", "Frequently Asked Questions", "Answers to common questions about Elevate Ops 360: who we work with, Nexus, CRMs, permissions, strategy calls and Marblism.", body)

def pricing():
    h = hero("Pricing built around your business.", "Every business is different, so we do not post one price for everyone. Tell us what you need and we will give you a clear answer.", "Pricing", ctas=False)
    cards_ = cards([
        info_card("i-layers","Custom builds","Websites, apps, portals and dashboards are quoted after a discovery conversation, so the price matches what you actually need."),
        info_card("i-gear","Setup, implementation and training","CRM, Marblism and other setup work is priced to your team and your tools, with the terms agreed up front."),
        info_card("i-shield","Ongoing support","Support and maintenance terms are written into your agreement, so you know what is included."),
        info_card("i-plug","Nexus",'Pricing depends on how you use Nexus, including the MCP-only option for agencies. Contact us and we will walk you through it.')])
    body = h + sec(head_sec("How it works", "Contact us for pricing", "Book a strategy call or send a message. We will ask a few questions and follow up with pricing.") + cards_ + f'<div class="eo-cta-row" style="justify-content:center;margin-top:28px"><a class="btn btn-teal" href="{CAL}" data-track="pricing-book">Book a Strategy Call</a><a class="btn btn-ghost" href="/contact/" data-track="pricing-contact">Contact us for pricing</a></div>', "white") + cta_band("Ready for a clear answer?")
    page("/pricing/", "Pricing", "Contact Elevate Ops 360 for pricing. Every project is quoted around your business, tools and goals.", body)

def contact():
    opts = "".join(f'<option>{plain(s["name"])}</option>' for s in SOLUTIONS)
    form = f'''<form class="eo-form" action="{FORM}" method="POST"><input type="hidden" name="_subject" value="New website inquiry (Contact page)"><input type="hidden" name="source" value="contact-page"><p class="hp" aria-hidden="true"><label>Leave this field empty<input type="text" name="_gotcha" tabindex="-1" autocomplete="off"></label></p>
<div class="two"><label>Name<input name="name" required autocomplete="name"></label><label>Email<input type="email" name="email" required autocomplete="email"></label></div>
<div class="two"><label>Phone <small>(optional)</small><input type="tel" name="phone" autocomplete="tel"></label><label>Business or team<input name="company" autocomplete="organization"></label></div>
<label>What are you interested in?<select name="interest"><option value="">Not sure yet</option>{opts}</select></label>
<label>How can we help?<textarea name="message" required></textarea></label>
<button class="btn btn-teal" type="submit">Send message</button><small>We reply by email. Please do not include passwords or sensitive account details.</small></form>'''
    h = hero("Book a strategy call, or send us a note.", "Tell us what you are working on. We will listen, ask good questions and tell you honestly how we can help.", "Contact", ctas=False)
    body = h + sec(f'''<div class="eo-split"><div class="eo-panel"><h3>Book a Strategy Call</h3><p style="color:var(--eo-slate);margin-bottom:16px">The fastest way to get started. Pick a time that works for you.</p><a class="btn btn-teal" href="{CAL}" data-track="contact-book">Book a Strategy Call</a><h3 style="margin-top:28px">Email</h3><p><a href="mailto:{EMAIL}">{EMAIL}</a></p></div><div class="eo-panel"><h3>Send a message</h3>{form}</div></div>''', "white")
    page("/contact/", "Contact", "Book a strategy call or send a message to Elevate Ops 360.", body)

# ---------------- redirects ----------------
REDIRECTS = {
 "/solutions/custom-software-development/": "/solutions/custom-solutions/",
 "/solutions/crm/": "/solutions/crm-services/",
 "/solutions/real-estate/": "/solutions/crm-analysis-cleanup/",
 "/solutions/real-estate/agentlink/": "/solutions/elevate-marketing/",
 "/solutions/agentlink/": "/solutions/elevate-marketing/",
 "/solutions/real-estate/agentlink-nexus/": "/solutions/elevate-marketing/",
 "/solutions/business/": "/solutions/custom-solutions/",
 "/solutions/legal/": "/who-we-work-with/",
 "/solutions/ai-workforce/": "/marblism/",
 "/trainyourbrain/": "/training-support/",
}
def redirect(old, new):
    url = SITE + new
    w(old.strip("/") + "/index.html", f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>Page moved | Elevate Ops 360</title>
<meta name="robots" content="noindex, follow"><link rel="canonical" href="{url}">
<meta http-equiv="refresh" content="0; url={new}"><meta name="viewport" content="width=device-width, initial-scale=1">
<script>location.replace("{new}"+location.search+location.hash)</script></head>
<body style="font-family:system-ui,sans-serif;padding:40px"><p>This page has moved to <a href="{new}">{url}</a>.</p></body></html>
''')

def sitemap():
    pages = ["/", "/solutions/"] + [surl(s) for s in SOLUTIONS if s["index"]] + ["/how-it-works/", "/training-support/", "/who-we-work-with/", "/about/", "/faq/", "/pricing/", "/contact/", "/nexus/", "/academy/", "/live/", "/blog/"]
    urls = "".join(f"  <url><loc>{SITE}{p}</loc></url>\n" for p in pages)
    post = '{% for post in site.posts %}  <url><loc>https://www.elevateops360.com{{ post.url }}</loc><lastmod>{{ post.date | date: "%Y-%m-%d" }}</lastmod></url>\n{% endfor %}'
    w("sitemap.xml", f'---\nlayout: null\n---\n<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}{post}</urlset>\n')

LEGACY = ["marblism/index.html","academy/index.html","live/index.html","affiliates/index.html","affiliates/sales-kit.html","academy/admin/index.html"]
CUSTOM_AGENTS = '''<section class="sec mb-ivory" id="custom-agents"><div class="wrap">
  <div class="sec-head"><span class="kicker">Custom AI agents</span><h2>Need something Marblism does not do? <span>We build it.</span></h2><p>We start with the Marblism AI employees that already do the job. When your business has a real gap, we build a custom AI agent for it, connect it to your tools and keep it running.</p></div>
  <ul class="mb-cards">
    <li class="mb-card"><h3>Custom agents for your gaps</h3><p>A task, a workflow or a role that off-the-shelf AI employees do not cover. We design and build an agent around how your business actually works.</p></li>
    <li class="mb-card"><h3>Tied into your implementation</h3><p>Your custom agents work alongside your Marblism AI employees, your CRM and your other tools, set up and tested as one system.</p></li>
    <li class="mb-card"><h3>Maintained and improved</h3><p>We keep your agents running, review how they perform and make adjustments as your business changes.</p></li>
  </ul>
</div></section>

'''
def what_includes():
    items = "".join(f'<li class="mb-card"><h3>{t}</h3><p>{d}</p></li>' for t, d in BY_SLUG["ai-workforce"]["gets"])
    return f'''<section class="sec mb-ivory" id="what-includes"><div class="wrap">
  <div class="sec-head"><span class="kicker">What you get</span><h2>What this <span>includes</span></h2></div>
  <ul class="mb-cards">{items}</ul>
</div></section>

'''

def add_chrome_plain(f):
    full = os.path.join(ROOT, f)
    t = open(full).read()
    if "eo-chrome" in t:
        t = re.sub(r"<header class=\"eo-chrome.*?</header>", lambda m: header(), t, flags=re.S); t = re.sub(r"<footer class=\"eo-chrome.*?</footer>", lambda m: footer(), t, flags=re.S)
    else:
        t = t.replace("</head>", CHROME_CSS + "\n</head>", 1)
        t = re.sub(r"(<body[^>]*>)", lambda m: m.group(1) + "\n" + header(), t, count=1)
        t = t.replace("</body>", footer() + "\n" + CHROME_JS + "\n</body>", 1)
    open(full, "w").write(t); WRITTEN.append(f)

MCP_SECTION = '''<section class="sec ivory" id="mcp-option">
  <div class="wrap">
    <div class="sec-head"><span class="kicker">For agencies and builders</span><h2>Need just the <span>MCP?</span> That works too.</h2><p>Nexus is also available as a standalone MCP server. Agencies and technical teams use it to connect AI tools to a CRM and to build solutions for their own clients.</p></div>
    <div class="eo-page"><div class="eo-grid">
      <div class="eo-card"><h3>MCP only</h3><p>Use Nexus's CRM tools with the AI assistant you already use, without any of our packaged solutions.</p></div>
      <div class="eo-card"><h3>Build for your clients</h3><p>Agencies use Nexus behind the solutions they build and run for other businesses.</p></div>
      <div class="eo-card"><h3>Choose your tools</h3><p>Turn tools on or off per account, so each setup has only the access it needs.</p></div>
    </div></div>
    <div class="cta-row" style="justify-content:center;margin-top:24px"><a class="btn btn-gold" href="https://nexus.elevateops360.com/">See plans on the Nexus site</a><a class="btn btn-outline" href="https://calendly.com/sherri-elevateops360/discovery-call" target="_blank" rel="noopener">Talk to us</a></div>
  </div>
</section>

'''

def legacy():
    add_chrome_plain("privacy.html")
    """Swap the old header/footer on retained legacy pages for the shared chrome. Idempotent."""
    for f in LEGACY:
        full = os.path.join(ROOT, f)
        if not os.path.exists(full): continue
        t = open(full).read()
        if "eo-chrome" in t: t = re.sub(r"<header class=\"eo-chrome.*?</header>", lambda m: header(), t, flags=re.S); t = re.sub(r"<footer class=\"eo-chrome.*?</footer>", lambda m: footer(), t, flags=re.S)
        else:
            t, n1 = re.subn(r"<header\b.*?</header>", lambda m: header(), t, count=1, flags=re.S)
            t, n2 = re.subn(r"<footer class=\"foot\".*?</footer>", lambda m: footer(), t, count=1, flags=re.S)
            if not (n1 and n2): print("WARN legacy swap incomplete:", f, n1, n2)
            t = t.replace("</head>", CHROME_CSS + "\n</head>", 1)
            t = t.replace("</body>", CHROME_JS + "\n</body>", 1)
        if f == "academy/index.html":
            if 'class="eo-acad"' in t:
                t = re.sub(r'<div class="eo-page"><section class="eo-acad".*?</section></div>', lambda m: academy_section(True), t, count=1, flags=re.S)
            else:
                t = re.sub(r'<section class="sec ac-hero">.*?</section>', lambda m: academy_section(True), t, count=1, flags=re.S)
        if f == "academy/index.html":
            t = re.sub(r'<section class="sec alt" id="videos">.*?</section>\n?', '', t, count=1, flags=re.S)
            t = t.replace('var root=document.getElementById("vid-sections");', 'var root=document.getElementById("vid-sections");if(!root)return;', 1)
            t = t.replace('document.getElementById("vid-sections").innerHTML=\'<p class="fine">Videos are coming soon.</p>\';', '', 1)
            t = re.sub(r'<section class="sec"><div class="wrap"><div class="academy-cta">.*?</section>\n?', '', t, count=1, flags=re.S)
            t = t.replace('Events calendar, training videos, and a link to the Training Academy from Elevate Ops 360.', 'Events calendar, upcoming live trainings, and access to past trainings in the Training Academy from Elevate Ops 360.', 1)
        if f == "nexus/index.html":
            t = re.sub(r'<section class="sec ivory" id="mcp-option">.*?</section>\n*', '', t, count=1, flags=re.S)
            t = t.replace('<section class="sec" id="pricing">', MCP_SECTION + '<section class="sec" id="pricing">', 1)
        if f == "marblism/index.html" and 'id="custom-agents"' not in t:
            t = t.replace("<!-- CRM FEATURE -->", CUSTOM_AGENTS + "<!-- CRM FEATURE -->", 1)
        if f == "marblism/index.html" and "eo-announce" not in t:
            t = re.sub(r'<p class="sub" style="margin-top:22px"><b>New: Nexus now integrates with Marblism\.</b></p><p>.*?</p>', '', t, count=1, flags=re.S)
            ann = '<div class="eo-announce" role="note"><span class="pill">New</span><div><b>Nexus now integrates with Marblism.</b><p>Marblism now supports custom MCPs, so we can run Nexus directly inside your Marblism AI employees, connecting them to your CRM and business apps.</p></div></div>'
            t = t.replace('<span class="kicker">For real estate professionals</span>', ann + '<span class="kicker">For real estate professionals</span>', 1)
        if f == "marblism/index.html" and t.find('id="start"') > t.find('id="solutions-intro"'):
            ms = re.search(r'<section[^>]*id="start".*?</section>\n*', t, re.S)
            if ms:
                block = ms.group(0)
                t = t.replace(block, "", 1)
                mi = re.search(r'<section[^>]*id="solutions-intro"[^>]*>', t)
                t = t[:mi.start()] + block + t[mi.start():]
        if f == "marblism/index.html":
            t = re.sub(r'<section class="sec mb-ivory" id="what-includes">.*?</section>\n*', '', t, count=1, flags=re.S)
        if f.startswith("affiliates/") and 'name="robots"' not in t:
            t = t.replace("</head>", '<meta name="robots" content="noindex,nofollow">\n</head>', 1)
        open(full, "w").write(t); WRITTEN.append(f)

def includes():
    w("_includes/header.html", header())
    w("_includes/footer.html", footer() + "\n" + CHROME_JS + "\n")

if __name__ == "__main__":
    home(); solutions_index()
    for s in SOLUTIONS: solution_page(s)
    how_it_works(); training(); who(); about(); faq_page(); pricing(); nexus_page(); contact()
    for o, n in REDIRECTS.items(): redirect(o, n)
    includes(); sitemap(); legacy()
    print("\n".join(WRITTEN))
