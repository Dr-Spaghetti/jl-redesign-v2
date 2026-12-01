import os, math
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"build_v2_head.py")).read())
from collections import Counter, OrderedDict
LOGOS=json.load(open(f"{A}/marquee-logos.json"))
LOGOS={("East Cherokee Veterinary Clinic" if k.startswith("East Chrokee") else k):os.path.splitext(os.path.basename(v))[0] for k,v in LOGOS.items()}
LOGO_MISMATCH={"Interbeing Health Beverly Hills"}  # no official logo: firm site not found; justifylocal.com image is a different brand
TEXT_ONLY={"Interbeing Health Beverly Hills","East Cherokee Veterinary Clinic"}  # no usable official logo file; name shown as plain text, no fake mark
EXTRA={
 "shield":'<path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/><path d="m9 12 2 2 4-4"/>',
 "camera":'<path d="M14.5 4h-5L7 7H4a2 2 0 0 0-2 2v9a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2V9a2 2 0 0 0-2-2h-3l-2.5-3z"/><circle cx="12" cy="13" r="3"/>',
 "star":'<path d="M11.5 2.3a.5.5 0 0 1 .9 0l2.3 4.7a2 2 0 0 0 1.5 1.1l5.2.8a.5.5 0 0 1 .3.9l-3.8 3.7a2 2 0 0 0-.6 1.8l.9 5.2a.5.5 0 0 1-.7.5l-4.6-2.5a2 2 0 0 0-1.9 0l-4.6 2.5a.5.5 0 0 1-.7-.5l.9-5.2a2 2 0 0 0-.6-1.8L2.2 9.8a.5.5 0 0 1 .3-.9l5.2-.8a2 2 0 0 0 1.5-1.1z"/>',
 "x":'<path d="M18 6 6 18"/><path d="m6 6 12 12"/>',
 "grip":'<path d="m9 18-6-6 6-6"/><path d="m15 6 6 6-6 6"/>',
 "spark":'<path d="M3 3v18h18"/><path d="m19 9-5 5-4-4-3 3"/>',
}
def ic2(n):
    if n in EXTRA: return f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{EXTRA[n]}</svg>'
    return ic(n)
ARW=ic("arrow")

# ---------- static map assets ----------
_US=os.path.join(os.path.dirname(os.path.abspath(__file__)),"data","us.json")
data=json.load(open(_US))
os.makedirs(f"{ROOT}/assets/data",exist_ok=True)
open(f"{ROOT}/assets/data/us.json","w").write(open(_US).read())
_og=os.path.join(os.path.dirname(os.path.abspath(__file__)),"data","og-card.jpg")
if os.path.exists(_og):
    os.makedirs(f"{ROOT}/assets/img",exist_ok=True)
    shutil.copy2(_og,f"{ROOT}/assets/img/og-card.jpg")
_gid=[0]
def map_svg(cls="",dots=True,state_attrs=False,r=3.6,title=None,grad=True):
    _gid[0]+=1; gid=f"landg{_gid[0]}"
    circ=""
    if dots:
        for x,y,t in data["cities"]:
            st=t.split(", ")[-1]
            extra=f' data-st="{st}" data-city="{esc(t)}"' if state_attrs else ""
            circ+=f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}"{extra}/>'
    defs=f'<defs><linearGradient id="{gid}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#11414a"/><stop offset="1" stop-color="#0b2a3a"/></linearGradient></defs>' if grad else ""
    t=f'<title>{esc(title)}</title>' if title else ""
    role='role="img"' if title else 'aria-hidden="true"'
    return f'<svg class="{cls}" viewBox="0 0 960 604" {role} focusable="false">{t}{defs}<path class="land" fill="url(#{gid})" d="{data["land"]}"/><g>{circ}</g></svg>'
# decorative fallback / background image file
fb=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 604"><defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#11414a"/><stop offset="1" stop-color="#0a2636"/></linearGradient><radialGradient id="p"><stop offset="0" stop-color="#bff7e2"/><stop offset=".35" stop-color="#18cb96"/><stop offset="1" stop-color="#18cb96" stop-opacity="0"/></radialGradient></defs><path d="{data["land"]}" fill="url(#g)" stroke="#18cb96" stroke-opacity=".5" stroke-width="1"/>'+"".join(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="7" fill="url(#p)"/>' for x,y,_ in data["cities"])+'</svg>'
open(f"{ROOT}/assets/img/us-map-glow.svg","w").write(fb)
NCITY=len(data["cities"])
STATES=Counter(t.split(", ")[-1] for _,_,t in data["cities"])
ST_NAMES={"AL":"Alabama","AZ":"Arizona","CA":"California","CO":"Colorado","CT":"Connecticut","DC":"District of Columbia","FL":"Florida","GA":"Georgia","ID":"Idaho","IL":"Illinois","IN":"Indiana","KS":"Kansas","KY":"Kentucky","LA":"Louisiana","MA":"Massachusetts","MD":"Maryland","MO":"Missouri","MS":"Mississippi","NC":"North Carolina","NH":"New Hampshire","NJ":"New Jersey","NV":"Nevada","NY":"New York","OH":"Ohio","OK":"Oklahoma","OR":"Oregon","PA":"Pennsylvania","RI":"Rhode Island","SC":"South Carolina","TN":"Tennessee","TX":"Texas","UT":"Utah","VA":"Virginia","WA":"Washington"}

# ---------- chrome ----------
NAV=[("Services","/services/"),("Results","/our-results/"),("About","/about/"),("FAQs","/faqs/"),("Blog","/blogs/"),("Contact","/contact/")]
def header(cur):
    links="".join(f'<a href="{u}"{" aria-current=page" if cur==u else ""}>{n}</a>' for n,u in NAV)
    return f'''<a class="skip" href="#main">Skip to content</a>
<div class="progress" aria-hidden="true"><i></i></div>
<header class="hdr"><div class="wrap">
<a class="brand" href="/" aria-label="Justify Local home"><img src="/assets/img/jl-logo.png" width="500" height="219" alt="Justify Local"></a>
<nav class="nav" id="nav" aria-label="Main">{links}<a class="btn btn-primary btn-sm" href="/request-your-free-gbp-audit/">Free GBP audit</a></nav>
<a class="hdr-tel num" href="tel:{TEL}">{PHONE}</a>
<a class="btn btn-primary btn-sm" href="/request-your-free-gbp-audit/">Free GBP audit</a>
<button class="menu-btn" type="button" aria-expanded="false" aria-controls="nav">{ic("menu")}<span>Menu</span></button>
</div></header>'''

def footer():
    svc="".join(f'<li><a href="/services/{s["slug"]}/">{esc(s["name"])}</a></li>' for s in SERVICES)
    soc="".join(f'<a href="{u}" aria-label="Justify Local on {n}" rel="noopener"><svg viewBox="0 0 24 24" aria-hidden="true">{SOC_IC[n]}</svg></a>' for n,u in SOCIAL)
    return f'''<footer class="ftr"><div class="wrap ftr-top">
<div class="ftr-brand"><div class="ftr-logo" id="logo-large"><img src="/assets/img/jl-logo.png" width="500" height="219" alt="Justify Local" loading="lazy"></div>
<p class="p2" style="max-width:38ch">We go beyond management to teach you the strategies that drive your growth. When you win, we win.</p>
<div class="social">{soc}</div></div>
<div><h2>Services</h2><ul>{svc}<li><a href="/services/">All services</a></li></ul></div>
<div><h2>Company</h2><ul><li><a href="/about/">About</a></li><li><a href="/our-results/">Results</a></li><li><a href="/faqs/">FAQs</a></li><li><a href="/blogs/">Blog</a></li><li><a href="{PORTAL}" rel="noopener">Client portal</a></li></ul></div>
<div><h2>Contact</h2><ul><li><a class="num" href="tel:{TEL}">{PHONE}</a></li><li><a href="mailto:{EMAIL}">{EMAIL}</a></li><li>North America and Europe</li><li>Open 24 hours, 7 days a week</li><li><a href="/request-your-free-gbp-audit/">Free GBP audit</a></li></ul></div>
</div>
<div class="wrap ftr-bot"><span>© JustifyLocal LLC, 2026</span><nav aria-label="Legal"><a href="/privacy-policy/">Privacy policy</a><a href="/terms-and-conditions/">Terms and conditions</a><a href="/ada-compliance/">Accessibility</a></nav></div>
</footer>'''

def cta(title="Find out what is holding your profile back",body="Send us your Google Business Profile. We review your listings, citations, website pages, reviews, and local technical SEO, then send a short, prioritized plan you can act on immediately."):
    return f'''<section class="cta bg-aurora dark" aria-labelledby="cta-h"><div class="wrap">
<div><h2 id="cta-h" data-split>{title}</h2><p class="sub" data-rise>{body}</p></div>
<div class="cta-box glass" data-rise><a class="btn btn-primary" href="/request-your-free-gbp-audit/">Get my free GBP audit {ARW}</a>
<a class="btn btn-quiet num" href="tel:{TEL}">{ic("phone")} Call {PHONE}</a>
<div class="cta-meta"><div>{ic("clock")} Reply within 24 hours. Open 24/7</div><div>{ic("pin")} One industry per market, no exceptions</div></div></div>
</div></section>'''

def page(path,title,desc,body,cur=None,schema="",og_img="/assets/img/og-card.jpg"):
    canon=BASE+path
    og_abs=og_img if og_img.startswith("http") else BASE+og_img
    doc=f'''<!doctype html>
<html lang="en-US">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="robots" content="noindex, nofollow">
{"" if path=="/404.html" else f'<link rel="canonical" href="{canon}">'}
<meta property="og:type" content="website"><meta property="og:site_name" content="Justify Local"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:url" content="{canon}"><meta property="og:image" content="{og_abs}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:site" content="@JustifyLocal">
<meta name="theme-color" content="#071827">
<link rel="icon" href="/assets/img/favicon.png" type="image/png">
<link rel="preload" href="/assets/fonts/figtree-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/jbmono-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/css/site.css">
{schema}
</head>
<body>
{header(cur)}
<main id="main">
{body}
</main>
{footer()}
<script src="/assets/js/main.js" defer></script>
</body>
</html>'''
    out=os.path.join(ROOT,path.strip("/"),"index.html") if path!="/404.html" else os.path.join(ROOT,"404.html")
    os.makedirs(os.path.dirname(out),exist_ok=True); open(out,"w").write(doc)

def faq_block(keys,title="Questions we hear every week",intro="Straight answers about working with us.",tone="bg-cream light",hid="faq"):
    card="glass-l" if "light" in tone else "glass"
    items="".join(f'<details class="{card}"><summary>{esc(FAQ_ALL[k][0])}<span class="pm">{ic("plus")}</span></summary><div class="ans"><p>{esc(FAQ_ALL[k][1])}</p></div></details>' for k in keys)
    return f'''<section class="sec {tone}" aria-labelledby="{hid}-h"><div class="wrap faq">
<div><span class="kicker">FAQ</span><h2 class="h2" id="{hid}-h" data-split>{title}</h2><p class="sub" data-rise>{intro}</p></div>
<div class="faq-list" data-rise data-stagger>{items}</div></div></section>'''

def crumbs(items):
    lis="".join((f'<li><a href="{u}">{esc(n)}</a></li>' if i<len(items)-1 else f'<li aria-current="page">{esc(n)}</li>') for i,(n,u) in enumerate(items))
    return f'<nav aria-label="Breadcrumb"><ol class="crumbs">{lis}</ol></nav>'

def phero(cr,h1,sub,actions=False,kicker=None,art=None):
    k=f'<p class="kicker">{esc(kicker)}</p>' if kicker else ""
    act=f'<div class="hero-actions" data-rise><a class="btn btn-primary" href="/request-your-free-gbp-audit/">Get my free GBP audit {ARW}</a><a class="btn btn-quiet num" href="tel:{TEL}">{ic("phone")} {PHONE}</a></div>' if actions else ""
    artH=""
    if art:
        artH=f'<div class="phero-art" aria-hidden="true"><div class="pa-card" data-tilt="9"><img src="/assets/img/{art}.webp" alt="" width="800" height="800"><span class="pa-glow"></span></div><span class="pa-ring"></span></div>'
    return f'''<section class="phero bg-deep dark{" has-art" if art else ""}"><img class="phero-map" data-depth="1.2" src="/assets/img/us-map-glow.svg" alt="" width="960" height="604">
<div class="wrap">{artH}<div class="phero-copy">{crumbs(cr)}{k}<h1 data-split>{h1}</h1>{f'<p class="sub" data-rise>{sub}</p>' if sub else ""}{act}</div></div></section>'''

def stats_band(neg=True):
    def parse(n):
        v=int(n.replace(",","").replace("+","")); return v
    s="".join(f'<div class="stat"><b class="num" data-count="{parse(n)}" data-suffix="+">{n}</b><span>{esc(l)}</span></div>' for n,l in STATS)
    return f'<div class="stats glass">{s}</div>'

def quotes_html(card="glass"):
    out=""
    for q,name,role in QUOTES_FULL:
        who=f"<b>{esc(name)}</b>{esc(role)}" if name else f"<b>{esc(role.split(', ')[1])}</b>{esc(role.split(', ')[0])}"
        out+=f'<figure class="quote {card}" data-tilt="6"><div class="qm" aria-hidden="true">“</div><blockquote><p>{esc(q.rstrip("."))}</p></blockquote><figcaption>{who}</figcaption></figure>'
    return f'<div class="quotes" data-rise data-stagger>{out}</div>'

# Official uncut logo files (filename, width, height) for dark tour tiles.
# Hennessey Studios uses its official seal (logo-footer.svg from hennesseystudios.com); the official HD square mark stays on the light case card.
LOGO_AREA=28*28*(273/38)  # px^2: the widest wordmark (CCK) renders 28px tall
OFFICIAL_TOUR={
 "Bader Law - ATL":("bader-law.svg",267,46),
 "Crisp":("crisp.svg",1452,561),
 "Hennessey Studios":("hennessey-studios-seal.svg",145,145),
 "Jacoby & Meyers":("jacoby-meyers.svg",294,49),
 "John Foy & Associates":("john-foy.svg",300,91),
 "Chisholm Chisholm & Kilpatrick LTD":("cck.svg",273,38),
 "Omega Law Group":("omega-law-group-white.svg",144,88),
 "Superior Carpet Cleaning & Air Ducts":("superior-carpet.png",273,48),
 "Morris Bart":("morris-bart.svg",315,104),
 "New Frontier Immigration Law":("new-frontier.webp",288,184),
 "NextLaw - Olympia":("nextlaw.png",414,81),
 "Schiller & Hamilton":("schiller-hamilton.png",272,84),
 "Siegfried & Jensen":("siegfried-jensen.png",399,63),
 "New York Life":("new-york-life.png",152,152),
 "Sweet James Accident Attorneys":("sweet-james.png",238,74),
 "TrimBody M.D.":("trimbodymd.svg",299,62),
 "Laborde Earles Injury Lawyers":("laborde-earles.svg",285,46),
}
# Official uncut logos for light case cards: (filename, width, height, slot kind)
OFFICIAL_CASE={"ol":("omega-law-group.svg",1877,270,"wide"),"hd":("hennessey-digital-mark.svg",249,249,"mark")}

def tours():
    items=[]  # (li html, wide)
    for n,u in marquee.items():
        official=OFFICIAL_TOUR.get(n)
        logo=LOGOS.get(n)
        extra=""
        if official:
            fn,w,h=official
            # Optical balance: equal ink-box area (CCK lands at 28px tall), height capped at 56px. Scale only, aspect kept.
            # v2.1e: floor at 29px tall so the widest mark clears 28px in the 1440 slot; wide marks span 2 columns on phones (CSS).
            ar=w/h; lw=min(max(math.sqrt(LOGO_AREA*ar),29*ar),56*ar)
            # v2.1f: marks ≥4.5:1 take a full row below 600px (TrimBody 4.82 included so it clears 28px at 320 and the 2-up layout is the same at 320 and 390).
            if ar>=4.5: extra=" tour-wide"
            vis=f'<div class="logo-slot"><img src="/assets/img/logos/{fn}" width="{w}" height="{h}" alt="" loading="lazy" decoding="async" style="--lw:{lw:.1f}px;--ar:{ar:.4f}"></div>'
        elif n in TEXT_ONLY or not logo:
            vis=""  # firm name already in <b>, same type as the tile; no placeholder mark
            extra=" tour-text"
        else:
            vis=f'<div class="logo-slot"><img src="/assets/img/logos/{logo}.webp" width="160" height="160" alt="" loading="lazy" decoding="async"></div>'
        items.append((f'<li class="tour{extra}"><a href="{esc(u)}" rel="noopener" target="_blank">{vis}<b>{esc(n.replace(" - "," · "))}</b><span>{ic2("orbit") if False else ic("orbit")}Open 360° tour<span class="visually-hidden"> on Google Maps (opens in a new tab)</span></span></a></li>', "tour-wide" in extra))
    # v2.1f: no CSS reordering. Order the DOM so 2-up tiles pair before each full-row tile on phones;
    # DOM order == visual order at every width. An unpaired narrow tile at the end takes the full row.
    out=""; pend=None; held=[]
    for li,wide in items:
        if wide:
            if pend is None: out+=li
            else: held.append(li)
        elif pend is None: pend=li
        else:
            out+=pend+li; pend=None
            for h in held: out+=h
            held=[]
    if pend is not None: out+=pend.replace('<li class="tour','<li class="tour tour-full',1)
    for h in held: out+=h
    out+=f'<li class="tour tour-cta"><a href="/request-your-free-gbp-audit/"><span class="noimg" aria-hidden="true">{ARW}</span><b>Your firm next?</b><span>Start with the free audit</span></a></li>'
    return f'<ul class="tours" data-rise data-stagger>{out}</ul>'

def listing(after):
    if after:
        return f'''<div class="listing"><div class="l-photos"><div class="main"><img src="/assets/img/vinny-360-camera-480.webp" alt="A completed Google Business Profile with office photos and a published 360° tour" width="480" height="480" loading="lazy"></div><div class="l-tile" style="background:#0d3a3a;color:#bdf3df">{ic2("camera")}&nbsp;Photos</div><div style="background:#0d3a3a;color:#bdf3df">{ic("orbit")}&nbsp;360° tour</div></div>
<div class="l-body"><div class="l-name">Your firm <span class="chip-s ok">Verified</span></div>
<div class="l-row">{ic("badge")}Primary category: your exact practice area</div><div class="l-row">{ic("check")}Name, address, phone match everywhere</div><div class="l-row">{ic("clock")}Hours listed</div><div class="l-row">{ic("orbit")}360° tour published</div></div></div>'''
    return f'''<div class="listing"><div class="l-photos"><div class="main">No photos</div><div></div><div></div></div>
<div class="l-body"><div class="l-name">Your firm <span class="chip-s bad">Unverified</span></div>
<div class="l-row miss">{ic2("x")}Primary category: generic</div><div class="l-row miss">{ic2("x")}Phone differs from website</div><div class="l-row miss">{ic2("x")}Hours missing</div><div class="l-row miss">{ic2("x")}No 360° tour</div></div></div>'''

def before_after(h="What a complete profile looks like",sub="Drag the handle. On the left, the kind of profile we see in audits. On the right, the same listing after verification, category, citation, and 360° tour work.",hid="ba"):
    return f'''<section class="sec bg-cream light" id="after-services" aria-labelledby="{hid}-h"><div class="wrap ba-wrap">
<div><span class="kicker">Before and after</span><h2 class="h2" id="{hid}-h" data-split>{h}</h2><p class="sub" data-rise>{sub}</p>
<p class="ba-note" data-rise>Illustration of the fixes, not a client listing.</p>
<p data-rise style="margin-top:28px"><a class="link" href="/request-your-free-gbp-audit/">See where your profile stands {ARW}</a></p></div>
<div class="ba glass-l" data-ba data-reveal>
<div class="ba-pane ba-before">{listing(False)}</div><div class="ba-pane ba-after">{listing(True)}</div>
<span class="ba-tag l">Before</span><span class="ba-tag r">After</span>
<input type="range" min="0" max="100" value="50" step="1" aria-label="Compare before and after. Move right to show more of the before view">
<span class="ba-line"></span><span class="ba-knob">{ic2("grip")}</span>
</div></div></section>'''

QUIZ_SVC={
 "verify":{"name":"Google 360° Tours & New Location Verification","url":"/services/google-360-tours-new-location-verification/","why":"Get the listing verified and live, with a 360° tour as proof the location is real"},
 "suspend":{"name":"Stay Verified on Google","url":"/services/stay-verified-on-google/","why":"Compliant reinstatement and protection against the next suspension"},
 "partner":{"name":"The JustifyLocal Partnership","url":"/services/the-justifylocal-partnership/","why":"Category, citation, and review velocity work aimed at the 3-pack"},
 "tour":{"name":"Google 360° Tours & New Location Verification","url":"/services/google-360-tours-new-location-verification/","why":"A 360° tour is one of the strongest trust signals for a profile"},
 "reviews":{"name":"Reputation Defense: 1-Star Google Review Removal","url":"/services/reputation-defense-1-star-google-review-removal/","why":"Removal of fake, spam, and policy-violating reviews. Charged only if removed"},
 "expand":{"name":"GBP Market Expansion Program","url":"/services/gbp-market-expansion-program/","why":"Market analysis, lease support, and verified profiles for the new location"},
}
QUIZ_Q=[
 ("Is your Google Business Profile verified and live right now?","Unverified listings rarely show in the Map Pack.","yes","verify",True),
 ("Has your profile been suspended, now or in the past?","Suspensions take a profile off the map without warning.","no","suspend",True),
 ("Is your primary category the exact service you want to rank for?","The primary category is the most important dropdown in local SEO.","yes","partner",True),
 ("Do your name, address, and phone match on your website and every listing?","NAP consistency is one of the first things our audits check.","yes","partner",True),
 ("Does your profile have a Google 360° virtual tour?","A 360° tour proves the business is real and physically there.","yes","tour",True),
 ("Are there fake, spam, or policy-violating 1-star reviews on your profile?","These can often be removed under Google’s content policies.","no","reviews",True),
 ("Are you planning to open or verify a new location this year?","Not scored. It helps us point you to the right service.","no","expand",False),
]
def quiz(hid="quiz",tone="bg-dusk dark"):
    steps=""
    for i,(q,why,good,svc,scored) in enumerate(QUIZ_Q):
        opts="".join(f'<label class="q-opt"><input type="radio" name="{hid}-q{i}" value="{v}"><span>{l}</span></label>' for v,l in [("yes","Yes"),("no","No"),("unsure","Not sure")])
        steps+=f'<fieldset class="q-step" data-good="{good}" data-svc="{svc}" data-score="{"yes" if scored else "no"}"{"" if i==0 else " hidden"}><legend>{esc(q)}</legend><p class="q-why">{esc(why)}</p><p class="visually-hidden">Choose with the arrow keys, then press Enter.</p><div class="q-opts">{opts}</div></fieldset>'
    scored=sum(1 for x in QUIZ_Q if x[4])
    return f'''<section class="sec {tone}" id="{hid}" aria-labelledby="{hid}-h"><div class="para" data-depth="1.6" style="right:-6%;top:12%;width:38%;height:70%"><img src="/assets/img/gbp-phone.webp" alt="" width="800" height="800" loading="lazy"></div>
<div class="wrap quiz-wrap">
<div><span class="kicker">60-second check</span><h2 class="h2" id="{hid}-h" data-split>How healthy is your Google Business Profile?</h2>
<p class="sub" data-rise>Seven quick questions based on what our audits look at. You get a score out of {scored} and the services that match your answers. Nothing is sent anywhere.</p></div>
<div class="quiz glass" data-quiz data-services='{esc(json.dumps(QUIZ_SVC))}' data-rise>
<div class="q-top"><span class="q-count mono" aria-live="polite">Question 1 of {len(QUIZ_Q)}</span><span class="mono">GBP health check</span></div>
<div class="q-bar" aria-hidden="true"><i></i></div>
{steps}
<div class="q-result" tabindex="-1" hidden aria-live="polite">
<div class="q-res-top"><div class="q-ring"><svg viewBox="0 0 120 120" width="128" height="128" aria-hidden="true"><circle class="bg" cx="60" cy="60" r="52"/><circle class="on" cx="60" cy="60" r="52"/></svg><b class="q-score num">0 of {scored}</b></div>
<div><p class="mono p3">Checks that look healthy</p><h3 class="q-headline">Your result</h3></div></div>
<p class="p2" style="margin-bottom:14px">Based on your answers, start here:</p>
<ul class="q-recs"></ul>
<div class="q-actions"><a class="btn btn-primary" href="/request-your-free-gbp-audit/">Get the full free audit {ARW}</a><button class="btn btn-quiet q-restart" type="button">Start over</button></div>
<p class="q-note">A self-check, not a diagnosis. The free audit looks at your actual listing, citations, and the 3-pack around you.</p></div>
<button class="q-back" type="button" hidden>{ARW}Back</button>
</div></div></section>'''

def tilt_services():
    arts={
     "the-justifylocal-partnership":'<img src="/assets/img/city-pins-480.webp" alt="" width="480" height="480" loading="lazy">',
     "gbp-market-expansion-program":'',
     "stay-verified-on-google":'<img src="/assets/img/gbp-phone-480.webp" alt="" width="480" height="480" loading="lazy">',
     "reputation-defense-1-star-google-review-removal":'',
     "google-360-tours-new-location-verification":'<img src="/assets/img/vinny-360-camera-480.webp" alt="" width="480" height="480" loading="lazy">',
    }
    overlay={
     "gbp-market-expansion-program":'<div class="t-art" style="top:-120px"><img src="/assets/img/us-map-glow.svg" alt="" width="960" height="604" loading="lazy"></div>',
     "reputation-defense-1-star-google-review-removal":f'<div class="t-art" style="top:-140px;color:#f3c9a2">{ic2("star")}</div>',
    }
    cards=""
    for i,s in enumerate(SERVICES):
        cards+=f'''<a class="tcard" data-tilt="10" href="/services/{s["slug"]}/"><div class="t-bg">{arts[s["slug"]]}</div>{overlay.get(s["slug"],"")}<div class="t-shine"></div>
<div class="t-top"><span class="pin{" on" if i==0 else ""}"><i>{i+1:02d}</i></span><span class="t-go">{ARW}</span></div>
<div class="t-body"><h3>{esc(s["name"])}</h3><p>{esc(s["one"])}</p></div></a>'''
    cards+=f'<a class="tcard end" href="/services/"><span class="kicker">All five</span><h3>Run them together in one partnership</h3><p class="p2" style="margin-top:16px">Partners pay $675 instead of $1,000 per removed 1-star review.</p><span class="link" style="margin-top:28px">Compare services {ARW}</span></a>'
    return f'''<section class="sec bg-dusk dark hscroll" aria-labelledby="svc-h"><div class="wrap hs-head">
<div><span class="kicker">Services</span><h2 class="h2" id="svc-h" data-split>Everything your profile needs, from first verification to the next city</h2></div>
<div><p class="sub" style="margin:0 0 20px" data-rise>Pick one service or run all five under one partnership.</p><div class="hs-bar" aria-hidden="true"><i></i></div><p class="swipe-hint mono" aria-hidden="true">Swipe for all five →</p></div></div>
<a class="skip-hs" href="#after-services">Skip the services gallery</a><div class="htrack" tabindex="0" role="region" aria-label="Services gallery">{cards}</div></section>'''

def state_map(hid="markets"):
    top=[s for s,_ in STATES.most_common(6)]
    opts='<option value="ALL">All states ('+str(NCITY)+')</option>'+"".join(f'<option value="{s}">{ST_NAMES.get(s,s)} ({n})</option>' for s,n in sorted(STATES.items(),key=lambda x:ST_NAMES.get(x[0],x[0])))
    chips='<button class="chip" type="button" data-st="ALL" aria-pressed="true">All</button>'+"".join(f'<button class="chip" type="button" data-st="{s}" aria-pressed="false">{ST_NAMES[s]}</button>' for s in top)
    return f'''<div class="sm" data-statemap>
<div class="sm-map glass" data-reveal>{map_svg(state_attrs=True,r=4.4,title=f"Map of the {NCITY} cities on the Justify Local coverage map")}</div>
<div class="sm-ctrl"><p class="sm-count num" aria-live="polite">{NCITY} cities on the map</p>
<label for="{hid}-st">Filter by state</label><select id="{hid}-st">{opts}</select>
<div class="chips" role="group" aria-label="Quick filters">{chips}</div>
<ul class="sm-list" tabindex="0" aria-label="Cities on the coverage map"></ul></div></div>'''

# ================= HOME =================
home_body=f'''
<section class="hero dark" aria-labelledby="h1">
<div class="hero-stage" aria-hidden="true"><img class="hero-fallback" src="/assets/img/us-map-glow.svg" alt="" width="960" height="604" fetchpriority="low"><canvas id="hero-gl"></canvas></div>
<div class="hero-vignette" aria-hidden="true"></div>
<div class="wrap"><div class="hero-copy">
<h1 id="h1" data-split>Get your firm into the Google <em>Map Pack</em>, and keep it there</h1>
<p class="sub" data-rise>Google Business Profile verification, suspension reinstatement, 1-star review removal, 360° tours, and market expansion for law firms and local businesses. Led by a Google Product Expert for Maps and Business Profile.</p>
<div class="hero-actions" data-rise><a class="btn btn-primary" href="/request-your-free-gbp-audit/">Get my free GBP audit {ARW}</a><a class="btn btn-quiet" href="#quiz">Take the 60-second check</a></div>
<p class="hero-note" data-rise>Free, no-pressure review. We reply within 24 hours. Or call <a href="tel:{TEL}" class="num">{PHONE}</a></p>
</div></div>
<div class="hud glass" aria-hidden="true"><div><b class="num">{NCITY}</b><span>cities on our coverage map</span></div><span class="sep"></span><div><span class="hud-city" data-idle="Move across the map">Move across the map</span><span>nearest city</span></div></div>
<div class="scroll-cue" aria-hidden="true"><i></i>Scroll</div>
</section>

<section class="band bg-dusk dark" aria-label="Track record" style="padding-bottom:40px"><div class="wrap stats-wrap" data-rise>{stats_band()}</div></section>

{tilt_services()}

{before_after()}

<section class="sec bg-mint light" aria-labelledby="founder-h"><div class="wrap founder">
<div class="f-media"><div class="f-photo" data-reveal><picture><source type="image/webp" srcset="/assets/img/vinny-360-camera-480.webp 480w, /assets/img/vinny-360-camera.webp 800w" sizes="(max-width:900px) 100vw, 560px"><img src="/assets/img/vinny-360-camera.jpg" width="800" height="800" alt="Vincent Crocitto filming a 360° Google tour in a law firm lobby with a camera on a tripod" loading="lazy" decoding="async"></picture></div>
<div class="f-float a glass-l" data-depth="1.4">{ic("badge")}<div><b>Google Product Expert</b><span>Google Maps and Google Business Profile</span></div></div>
<div class="f-float b glass-l" data-depth="2.2">{ic("pin")}<div><b>Level 10 Google Local Guide</b><span>The highest level in the program</span></div></div></div>
<div><span class="kicker">Why we exist</span>
<h2 class="h2" id="founder-h" data-split style="margin-bottom:32px">Built to replace broken agency promises</h2>
<blockquote data-rise><p>“For years, I heard story after story of businesses putting their trust in marketing agencies that promised results but never delivered. I often told people to fire them, and they did. Soon, those same clients began asking me to take over their local SEO directly.”</p></blockquote>
<p class="who" data-rise>Vincent Crocitto, Founder & CEO</p>
<p style="margin-top:32px" data-rise><a class="link" href="/about/">Read the full story {ARW}</a></p>
</div></div></section>

<section class="sec bg-deep dark pin-steps" aria-labelledby="how-h"><div class="para" data-depth="1" style="left:-8%;bottom:-10%;width:40%;height:60%;opacity:.18"><img src="/assets/img/city-pins.webp" alt="" width="800" height="800" loading="lazy"></div><div class="wrap">
<div class="sec-head" style="margin-bottom:0"><div><span class="kicker">How we work</span><h2 class="h2" id="how-h" data-split>Four steps, one point of contact</h2></div><p class="sub" data-rise>You always know what we are doing, why, and what it changed.</p></div>
<div class="steps-line" aria-hidden="true"><i></i></div>
<ol class="steps">
<li class="glass"><span class="pin on"><i>1</i></span><h3>Audit</h3><p>Listings, citations, website pages, reviews, and local technical SEO.</p></li>
<li class="glass"><span class="pin"><i>2</i></span><h3>Fix what moves rankings first</h3><p>Profile accuracy, NAP consistency, review velocity, and landing page relevance.</p></li>
<li class="glass"><span class="pin"><i>3</i></span><h3>Measure outcomes</h3><p>Impressions, calls and direction requests, booked appointments, revenue tied to local search.</p></li>
<li class="glass"><span class="pin"><i>4</i></span><h3>Report plainly</h3><p>Clear deliverables, a set update cadence, and one point of contact for each client.</p></li>
</ol></div></section>

{quiz()}

<section class="sec bg-deep dark" aria-labelledby="proof-h"><div class="wrap">
<div class="sec-head"><div><span class="kicker">Endorsements</span><h2 class="h2" id="proof-h" data-split>What firms say about working with Vinny</h2></div><p class="sub" data-rise>Read what partners say, then open their 360° tours on Google Maps and judge the work yourself.</p></div>
{quotes_html()}
<h3 class="h3" style="margin-top:96px" data-rise>Trusted by industry leaders nationwide</h3>
<p class="p2" style="margin-top:8px" data-rise>Each tile opens the client’s Google Maps listing, where the 360° tour is published.</p>
{tours()}
<p style="margin-top:36px"><a class="link" href="/our-results/">All results and endorsements {ARW}</a></p>
</div></section>

<section class="sec bg-teal dark" id="markets" aria-labelledby="excl-h"><div class="wrap">
<div class="sec-head"><div><span class="kicker">Local exclusivity</span><h2 class="excl-big" id="excl-h" data-split>One industry per market. No exceptions.</h2></div>
<p class="sub" data-rise>The JustifyLocal Partnership takes only one industry per market, with no exceptions. Filter the map by state.</p></div>
{state_map()}
<div class="ai-grid" data-rise data-stagger>
<div class="ai-card glass" data-tilt="6">{ic("map")}<b>Google Maps 3-pack</b><p>Categories, reviews, citations, and verified locations.</p></div>
<div class="ai-card glass" data-tilt="6">{ic("search")}<b>Organic results</b><p>Location and service-area pages that match your profile.</p></div>
<div class="ai-card glass" data-tilt="6">{ic("msg")}<b>AI search</b><p>Our SEO packages cover AI search visibility (ChatGPT, AI Overviews). Ask for it in your audit.</p></div>
</div></div></section>

{faq_block(["tours","multi","competitors","cost","expansion","heldback"],title="You asked, we answered",intro="No fluff. The essential answers about partnering with us.")}
{cta()}
'''
page("/","Justify Local | Google Map Pack and GBP experts for law firms",
 "Get into the Google Map Pack and stay there. GBP verification, suspension reinstatement, 1-star review removal, 360° tours, and market expansion. Free GBP audit: (321) 587-8439.",
 home_body,cur="/",schema=ld(org_graph(),website(),person(),faq_ld(["tours","multi","competitors","cost","expansion","heldback"])))

# ================= SERVICES HUB =================
hub="".join(f'''<a class="glass-l" data-tilt="4" href="/services/{s["slug"]}/"><span class="pin{" on" if i==0 else ""}"><i>{i+1:02d}</i></span><h2>{esc(s["name"])}</h2><p>{esc(s["one"])}</p><span class="t-go">{ARW}</span></a>''' for i,s in enumerate(SERVICES))
hub_ld={"@type":"ItemList","itemListElement":[{"@type":"ListItem","position":i+1,"url":f'{BASE}/services/{s["slug"]}/',"name":s["name"]} for i,s in enumerate(SERVICES)]}
page("/services/","Services | Justify Local",
 "Five Google Business Profile services: the JustifyLocal Partnership, GBP Market Expansion, suspension reinstatement, 1-star review removal, and Google 360° tours with new location verification.",
 phero([("Home","/"),("Services","/services/")],"Five ways we put you on the map","From a new location that needs verifying to a profile that was suspended overnight. Every service is built around Google Business Profile, and all five run together in the JustifyLocal Partnership.")+
 f'''<section class="sec bg-cream light"><div class="wrap"><div class="hub" data-rise data-stagger>{hub}</div></div></section>
{quiz(hid="quiz-s")}
{faq_block(["multi","competitors","exclusive","reply"])}
{cta()}''',cur="/services/",schema=ld(org_graph(),crumbs_ld("/services/",[("Home","/"),("Services","/services/")]),hub_ld))

# ================= SERVICE PAGES =================
for s in SERVICES:
    path=f'/services/{s["slug"]}/'
    inc="".join(f'<li>{ic("check")}<span>{esc(x)}</span></li>' for x in s["includes"])
    body_p="".join(f"<p>{esc(p)}</p>" for p in s["body"])
    price=""
    if s.get("price"):
        price='<h2>Pricing</h2><div class="price"><div class="glass-l"><b class="num" data-count="1000" data-suffix="">$1,000</b><span>Per removed review, non-partners</span></div><div class="glass-l"><b class="num">$675</b><span>Per removed review, active partners</span></div></div><p>You are only charged if the review is successfully removed.</p>'
        price=price.replace('<b class="num" data-count="1000" data-suffix="">$1,000</b>','<b class="num">$1,000</b>')
    others="".join(f'<a class="glass" data-tilt="8" href="/services/{o["slug"]}/"><b>{esc(o["name"])}</b><span class="link">View {ARW}</span></a>' for o in SERVICES if o is not s)
    svc_ld={"@type":"Service","@id":BASE+path+"#service","name":s["name"],"serviceType":s["stype"],"provider":{"@id":ORG_ID},"url":BASE+path,"description":s["lede"],
            "areaServed":[{"@type":"Place","name":"North America"},{"@type":"Place","name":"Europe"}]}
    if s.get("price"):
        svc_ld["offers"]=[{"@type":"Offer","name":"Review removal, non-partners","price":"1000","priceCurrency":"USD","description":"Per review, charged only if removed"},
                          {"@type":"Offer","name":"Review removal, active partners","price":"675","priceCurrency":"USD","description":"Per review, charged only if removed"}]
    short=s["short"][0].upper()+s["short"][1:]
    cr=[("Home","/"),("Services","/services/"),(short,path)]
    ftitle="Questions about the partnership" if s["short"]=="Partnership" else "Questions about "+s["short"].lower().replace("gbp","GBP")
    extra=""
    if s["slug"] in ("google-360-tours-new-location-verification","stay-verified-on-google"):
        extra=before_after(h="A verified profile, before and after" if s["slug"]=="stay-verified-on-google" else "What a 360° tour adds to a profile",hid="ba-s")
    img={"the-justifylocal-partnership":"city-pins","gbp-market-expansion-program":"city-pins","stay-verified-on-google":"gbp-phone","reputation-defense-1-star-google-review-removal":"gbp-phone","google-360-tours-new-location-verification":"vinny-360-camera"}[s["slug"]]
    page(path,f'{s["name"]} | Justify Local',s["one"],
    phero(cr,esc(s["h1"]),esc(s["lede"]),actions=True,kicker=s["name"],art=img)+
    f'''<section class="sec bg-cream light"><div class="para" data-depth="1.4" style="left:-10%;bottom:4%;width:30%;height:50%;opacity:.14"><img src="/assets/img/{img}.webp" alt="" width="800" height="800" loading="lazy"></div><div class="wrap detail">
<div class="prose" data-rise>{body_p}{price}</div>
<aside class="aside glass-l" data-tilt="5" aria-labelledby="inc-h"><h2 id="inc-h">What is included</h2><ul>{inc}</ul><a class="btn btn-primary" href="/contact/">Book a strategy call</a><p class="p3" style="font-size:13px">Reply within 24 hours. One industry per market.</p></aside>
</div></section>
{extra}
{faq_block(s["faqs"],title=ftitle,intro="Direct answers you can act on.",tone="bg-deep dark" if extra else "bg-mint light")}
<section class="sec-sm sec bg-dusk dark"><div class="wrap"><h2 class="h3" style="margin-bottom:28px" data-rise>Other services</h2><div class="others" data-rise data-stagger>{others}</div></div></section>
{cta()}''',cur="/services/",schema=ld(org_graph(),svc_ld,crumbs_ld(path,cr),faq_ld(s["faqs"])))

# ================= ABOUT =================
page("/about/","About Justify Local | Founded by Vincent Crocitto",
 "Justify Local was founded by Vincent Crocitto, a Google Product Expert and Level 10 Local Guide, to replace broken agency promises with clarity, accountability, and measurable growth.",
 phero([("Home","/"),("About","/about/")],"Founded out of frustration, run on accountability","Justify Local exists to replace confusion and short-term fixes with clarity, accountability, and measurable growth. We act as an invested partner, not a transactional vendor.")+
 f'''<section class="sec bg-mint light"><div class="wrap founder">
<div class="f-media"><div class="f-photo" data-reveal><picture><source type="image/webp" srcset="/assets/img/vinny-360-camera-480.webp 480w, /assets/img/vinny-360-camera.webp 800w" sizes="(max-width:900px) 100vw, 560px"><img src="/assets/img/vinny-360-camera.jpg" width="800" height="800" alt="Vincent Crocitto filming a 360° Google tour in a law firm lobby" loading="lazy" decoding="async"></picture></div>
<div class="f-float a glass-l" data-depth="1.4">{ic("badge")}<div><b>Google Product Expert</b><span>Selected by Google for mastery of its platforms, compliance, and accuracy</span></div></div>
<div class="f-float b glass-l" data-depth="2.2">{ic("pin")}<div><b>Level 10 Google Local Guide</b><span>The highest recognition level in the Local Guide program</span></div></div></div>
<div class="prose" data-rise><h2 style="margin-top:0" data-split>My story</h2>
<p>I founded JustifyLocal out of frustration and conviction. After years of watching businesses trust marketing agencies that overpromised and underdelivered, I started telling clients to fire those agencies. When they did, many asked me to take over their local SEO directly.</p>
<p>Working closely with Google Maps for more than a decade taught me more than tactics. It taught me how to build predictable, sustainable visibility in the map pack. That knowledge became the foundation of JustifyLocal.</p>
<p><strong>Vincent Crocitto</strong>, Founder & CEO</p></div></div></section>
<section class="sec bg-cream light"><div class="wrap">
<div class="sec-head"><div><span class="kicker">Mission</span><h2 class="h2" data-split>Lasting partnerships built on trust, respect, and transparency</h2></div><p class="sub" data-rise>Every strategy we create is guided by honesty, collaboration, and commitment to our clients’ success.</p></div>
<div class="values" data-rise data-stagger>
<div class="glass-l" data-tilt="6"><h3>Trust</h3><p>Honest communication, transparent methods, and follow-through. Real partnerships are earned through consistency and integrity.</p></div>
<div class="glass-l" data-tilt="6"><h3>Loyalty</h3><p>More than retention. We stand beside clients through challenges and wins and invest in their growth as if it were our own.</p></div>
<div class="glass-l" data-tilt="6"><h3>Respect</h3><p>Empathy, fairness, and professionalism. We listen before we act and hold ourselves to the standards we expect from others.</p></div>
</div></div></section>
<section class="sec bg-deep dark pin-steps"><div class="wrap">
<div class="sec-head" style="margin-bottom:0"><div><span class="kicker">How we work</span><h2 class="h2" data-split>What working with us looks like</h2></div><p class="sub" data-rise>Our vision: to be the most trusted local search partner for small and medium businesses, the company you call for reliable map-pack visibility and repeatable lead growth.</p></div>
<div class="steps-line" aria-hidden="true"><i></i></div>
<ol class="steps">
<li class="glass"><span class="pin on"><i>1</i></span><h3>Focused audit</h3><p>Listings, citations, website pages, reviews, and local technical SEO.</p></li>
<li class="glass"><span class="pin"><i>2</i></span><h3>Fast fixes first</h3><p>Profile accuracy, NAP consistency, review velocity, landing page relevance.</p></li>
<li class="glass"><span class="pin"><i>3</i></span><h3>Measured outcomes</h3><p>Impressions, calls and direction requests, booked appointments, revenue uplift.</p></li>
<li class="glass"><span class="pin"><i>4</i></span><h3>Full transparency</h3><p>Clear deliverables, update cadence, and a single point of contact.</p></li>
</ol></div></section>
<section class="sec bg-teal dark"><div class="wrap"><div class="sec-head"><div><span class="kicker">Why firms choose us</span><h2 class="h2" data-split>Accountable for outcomes, not just deliverables</h2></div></div>
<div class="ai-grid" style="margin-top:0" data-rise data-stagger>
<div class="ai-card glass" data-tilt="6">{ic("map")}<b>Deep, practical experience</b><p>With Google Maps and the map pack.</p></div>
<div class="ai-card glass" data-tilt="6">{ic2("shield")}<b>Built to prevent pitfalls</b><p>Processes designed to avoid the common mistakes agencies create.</p></div>
<div class="ai-card glass" data-tilt="6">{ic("check")}<b>A partnership model</b><p>We are accountable for outcomes, not just deliverables.</p></div></div></div></section>
{cta(title="Tell us about your business",body="Your business, number of locations, and your biggest local visibility pain point. We reply with a short, prioritized plan you can act on immediately.")}''',
 cur="/about/",schema=ld(org_graph(),person(),{"@type":"AboutPage","url":BASE+"/about/","about":{"@id":ORG_ID}},crumbs_ld("/about/",[("Home","/"),("About","/about/")])))

# ================= RESULTS =================
cut="".join(f'<figure class="quote glass" data-tilt="6"><div class="qm" aria-hidden="true">“</div><blockquote><p>{esc(q)}</p></blockquote><figcaption><b>{esc(r.split(", ")[1])}</b>{esc(r.split(", ")[0])}</figcaption></figure>' for q,r in QUOTES_CUT)
vid="".join(f'<figure class="quote glass-l"><div class="vid"><p class="p3">Video endorsement on file. The embed will appear here once a publishable file is approved.</p></div><figcaption><b>{esc(n)}</b>{esc(r)}</figcaption></figure>' for n,r in VIDEO)
cases=[("Omega Law Group","Google Business Profiles set up for over 20 locations","GBP Market Expansion, verification","ol"),
       ("Sisu Legal","Help avoiding a GBP suspension, on a call over a long holiday weekend","Stay Verified on Google",None),
       ("Hennessey Digital","Exclusive provider for all of their Google Virtual Tour needs","Google 360° Tours","hd")]
def case_logo(lg):
    if not lg: return ""
    meta=OFFICIAL_CASE.get(lg)
    if meta:
        fn,w,h,kind=meta
        return f'<div class="logo-slot logo-slot-{kind}"><img src="/assets/img/logos/{fn}" alt="" width="{w}" height="{h}" loading="lazy"></div>'
    return f'<div class="logo-slot logo-slot-mark"><img src="/assets/img/logos/{lg}.webp" alt="" width="160" height="160" loading="lazy"></div>'
case_html="".join(f'''<article class="stack-card glass-l"><div><span class="idx">Case {k+1:02d}</span><h3>{esc(n)}</h3>{case_logo(lg)}</div>
<dl><div><dt>What we did</dt><dd>{esc(w)}</dd></div><div><dt>Service</dt><dd>{esc(sv)}</dd></div></dl></article>''' for k,(n,w,sv,lg) in enumerate(cases))
page("/our-results/","Results and endorsements | Justify Local",
 "Endorsements from CCK Law, Campson Law, Hennessey Digital, Omega Law Group and more, plus 19 client 360° tours you can open on Google Maps.",
 phero([("Home","/"),("Results","/our-results/")],"Built on results, backed by trust","Our track record in numbers, in our partners’ words, and in 360° tours you can open on Google Maps right now.",art="vinny-360-camera")+
 f'''<section class="band bg-dusk dark" style="padding-bottom:64px"><div class="wrap stats-wrap" style="margin-top:-60px" data-rise>{stats_band()}</div></section>
<section class="sec bg-cream light" aria-labelledby="cs-h"><div class="wrap">
<div class="sec-head"><div><span class="kicker">Case studies</span><h2 class="h2" id="cs-h" data-split>Client work, in their words</h2></div><p class="sub" data-rise>Each case is built only from what the client said in their endorsement.</p></div>
<div class="stack">{case_html}</div></div></section>
<section class="sec bg-deep dark" aria-labelledby="q-h"><div class="wrap">
<div class="sec-head"><div><span class="kicker">Written endorsements</span><h2 class="h2" id="q-h" data-split>What partners say</h2></div></div>
{quotes_html()}
<div class="quotes" style="margin-top:24px" data-rise data-stagger>{cut}</div></div></section>
<section class="sec bg-mint light" aria-labelledby="v-h" hidden><div class="wrap">
<div class="sec-head"><div><span class="kicker">Video endorsements</span><h2 class="h2" id="v-h" data-split>Hear it from them</h2></div></div>
<div class="quotes q4" data-rise data-stagger>{vid}</div></div></section>
<section class="sec bg-teal dark" aria-labelledby="t-h"><div class="wrap">
<div class="sec-head"><div><span class="kicker">360° tours on Google Maps</span><h2 class="h2" id="t-h" data-split>Open a client’s 360° tour</h2></div><p class="sub" data-rise>Each tile opens the client’s Google Maps listing, where the 360° tour is published.</p></div>
{tours()}</div></section>
{cta()}''',cur="/our-results/",schema=ld(org_graph(),crumbs_ld("/our-results/",[("Home","/"),("Results","/our-results/")])))

# ================= FAQS =================
allk=["tours","multi","competitors","cost","expansion","heldback","what_removed","reinstate","verify","lease","custom","exclusive","reply","audit_get"]
qform=f'''<section class="sec bg-deep dark"><div class="wrap split">
<div><span class="kicker">Got a question?</span><h2 class="h2" data-split>Ask one of our experts</h2><p class="sub" data-rise>We reply within 24 hours.</p></div>
<div class="panel glass-l light" data-rise><form class="form" data-preview action="#" method="post" novalidate>
<div class="field full"><label for="fq-name">Full name</label><input id="fq-name" name="name" autocomplete="name" required></div>
<div class="field full"><label for="fq-email">Email</label><input id="fq-email" name="email" type="email" autocomplete="email" required></div>
<div class="field full"><label for="fq-q">Question</label><textarea id="fq-q" name="question" required></textarea></div>
<div class="full"><button class="btn btn-primary" type="submit" style="width:100%">Send question</button></div>
<p class="form-note full">Preview: this form is not connected yet, so nothing will be sent.</p>
<p class="form-status" role="status" tabindex="-1" hidden></p></form></div></div></section>'''
page("/faqs/","Local SEO and Google Business Profile FAQs | Justify Local",
 "Answers on Google 360° tours, multi-location GBPs, review removal pricing ($1,000, or $675 for partners), suspensions, verification, and market expansion.",
 phero([("Home","/"),("FAQs","/faqs/")],"Local SEO help center","Straight answers on Google Business Profile, the Map Pack, reviews, suspensions, and expansion. Still stuck? Ask us directly below.")+
 faq_block(allk,title="All questions",intro="Grouped from the questions firms ask us most.")+qform+cta(),
 cur="/faqs/",schema=ld(org_graph(),crumbs_ld("/faqs/",[("Home","/"),("FAQs","/faqs/")]),faq_ld(allk)))

# ================= BLOG =================
posts="".join(f'<a class="post glass-l" data-tilt="6" href="{BASE}/{slug}/"><span class="mono"><time datetime="{iso}">{d}</time></span><h2>{esc(t)}</h2><p>{esc(ex)}</p><span class="link">Read on justifylocal.com {ARW}</span></a>' for t,d,iso,slug,ex in POSTS)
older="".join(f'<li><a class="glass-l" href="{BASE}/{slug}/"><span>{esc(t)}</span><span class="mono p3">{d}</span></a></li>' for t,slug,d in OLDER)
page("/blogs/","Blog: Google Business Profile for law firms | Justify Local",
 "Practical guides on Google Business Profile for law firms: photos, attorney listings, office moves, city pages, review ethics, and categories.",
 phero([("Home","/"),("Blog","/blogs/")],"Field notes on the Map Pack","Practical writing on Google Business Profile for law firms and local businesses, from the team that verifies, protects, and expands them.",art="city-pins")+
 f'''<section class="sec bg-cream light"><div class="wrap"><h2 class="h3" style="margin-bottom:28px" data-rise>Latest</h2><div class="posts" data-rise data-stagger>{posts}</div>
<h2 class="h3" style="margin:80px 0 18px" data-rise>Earlier posts</h2><ul class="older" data-rise data-stagger>{older}</ul></div></section>
{cta()}''',cur="/blogs/",schema=ld(org_graph(),{"@type":"CollectionPage","url":BASE+"/blogs/","name":"Justify Local blog"},crumbs_ld("/blogs/",[("Home","/"),("Blog","/blogs/")])))

# ================= CONTACT =================
soc_list=" · ".join(f'<a href="{u}" rel="noopener" class="link">{n}</a>' for n,u in SOCIAL)
page("/contact/","Contact Justify Local | Schedule a strategy call",
 "Call (321) 587-8439 or email cs@justifylocal.com. Free 30-minute strategy call with a Google local expert. Open 24 hours, 7 days a week.",
 phero([("Home","/"),("Contact","/contact/")],"Schedule your strategy call","A free 30-minute consultation with a Google local expert. No high-pressure sales: we lead with education and leave you with knowledge you can use.",art="gbp-phone")+
 f'''<section class="sec bg-cream light"><div class="wrap split">
<div class="panel glass-l" data-rise><h2 class="h3" style="margin-bottom:24px">Send us a message</h2>
<form class="form" data-preview action="#" method="post" novalidate>
<div class="field"><label for="c-first">First name</label><input id="c-first" name="first" autocomplete="given-name" required></div>
<div class="field"><label for="c-last">Last name</label><input id="c-last" name="last" autocomplete="family-name" required></div>
<div class="field"><label for="c-email">Email</label><input id="c-email" name="email" type="email" autocomplete="email" required></div>
<div class="field"><label for="c-phone">Phone</label><input id="c-phone" name="phone" type="tel" autocomplete="tel"></div>
<div class="field full"><label for="c-msg">How can we help? <span class="hint">Locations, market, and your biggest local visibility problem</span></label><textarea id="c-msg" name="message" required></textarea></div>
<div class="full"><button class="btn btn-primary" type="submit" style="width:100%">Send message</button></div>
<p class="form-note full">We reply within 24 hours. Preview: this form is not connected yet, so nothing will be sent.</p>
<p class="form-status" role="status" tabindex="-1" hidden></p></form></div>
<div data-rise><ul class="contact-list glass-l">
<li>{ic("phone")}<div><b>Call us</b><a class="num" href="tel:{TEL}">{PHONE}</a></div></li>
<li>{ic("mail")}<div><b>Email us</b><a href="mailto:{EMAIL}">{EMAIL}</a></div></li>
<li>{ic("clock")}<div><b>Hours</b><span>Open 24 hours, 7 days a week</span></div></li>
<li>{ic("globe")}<div><b>Where we work</b><span>North America and Europe</span></div></li>
<li>{ic("pin")}<div><b>Exclusivity</b><span>One industry per market, no exceptions</span></div></li>
</ul>
<p class="p3" style="margin-top:24px;font-size:15px">Follow us: {soc_list}</p>
<p style="margin-top:28px"><a class="link" href="/request-your-free-gbp-audit/">Prefer a written audit first? Request the free GBP audit {ARW}</a></p></div>
</div></section>
<section class="sec bg-teal dark" aria-labelledby="cm-h"><div class="wrap"><div class="sec-head"><div><span class="kicker">Coverage</span><h2 class="h2" id="cm-h" data-split>Find your state on our map</h2></div><p class="sub" data-rise>One firm per industry in each market.</p></div>{state_map("cmap")}</div></section>''',
 cur="/contact/",schema=ld(org_graph(),{"@type":"ContactPage","url":BASE+"/contact/","about":{"@id":ORG_ID}},crumbs_ld("/contact/",[("Home","/"),("Contact","/contact/")])))

# ================= FREE AUDIT =================
page("/request-your-free-gbp-audit/","Free Google Business Profile audit | Justify Local",
 "Request a free GBP audit: we review your listings, categories, citations, reviews, and competitors, then send a short, prioritized plan. Reply within 24 hours.",
 phero([("Home","/"),("Free GBP audit","/request-your-free-gbp-audit/")],"Request your free GBP audit","Every day your GBP has errors, you lose revenue. Tell us where to look and we will show you what is holding it back, with a short, prioritized plan you can act on.",art="gbp-phone")+
 f'''<section class="sec bg-cream light" id="form"><div class="wrap split">
<div class="panel glass-l" data-rise>
<div class="quiz-prefill notice" id="quiz-prefill" hidden>
<p class="quiz-prefill-msg">We flagged <strong class="quiz-prefill-n">0</strong> <span class="quiz-prefill-unit">priority areas</span> from your 60-second check — enter your firm’s GBP link below so we can inspect them live.</p>
<ul class="quiz-prefill-flags"></ul>
</div>
<form class="form" data-preview action="#" method="post" novalidate>
<input type="hidden" name="quiz_score" id="a-quiz-score" value="">
<input type="hidden" name="quiz_of" id="a-quiz-of" value="">
<input type="hidden" name="quiz_flagged" id="a-quiz-flagged" value="">
<input type="hidden" name="quiz_flags" id="a-quiz-flags" value="">
<div class="field full"><label for="a-name">Full name</label><input id="a-name" name="name" autocomplete="name" required></div>
<div class="field"><label for="a-email">Email</label><input id="a-email" name="email" type="email" autocomplete="email" required></div>
<div class="field"><label for="a-phone">Phone</label><input id="a-phone" name="phone" type="tel" autocomplete="tel" required></div>
<div class="field"><label for="a-co">Company</label><input id="a-co" name="company" autocomplete="organization" required></div>
<div class="field"><label for="a-title">Job title <span class="hint">Optional</span></label><input id="a-title" name="title" autocomplete="organization-title"></div>
<div class="field full"><label for="a-gbp">Google Business Profile link(s)</label><input id="a-gbp" name="gbp" type="text" placeholder="Paste a Google Maps link" required></div>
<div class="field"><label for="a-cat">Business category <span class="hint">For law, add practice area</span></label><input id="a-cat" name="category" required></div>
<div class="field"><label for="a-loc">Locations on Google Maps</label><select id="a-loc" name="locations" required><option value="">Choose</option><option>1</option><option>2 to 5</option><option>6 to 20</option><option>More than 20</option></select></div>
<div class="field full"><label for="a-web">Website <span class="hint">Optional</span></label><input id="a-web" name="website" type="url" autocomplete="url" placeholder="https://"></div>
<div class="field full"><fieldset><legend>Do you work with an SEO or local SEO company now?</legend><label class="radio"><input type="radio" name="seo" value="yes"> Yes</label><label class="radio"><input type="radio" name="seo" value="no"> No</label></fieldset></div>
<div class="field full"><label for="a-goal">Primary goals <span class="hint">Optional</span></label><textarea id="a-goal" name="goals" style="min-height:96px"></textarea></div>
<div class="field full" hidden><label class="radio"><input type="checkbox" name="ai" value="yes" disabled> Also check how my business shows up in AI search (ChatGPT, AI Overviews)</label></div>
<div class="full"><button class="btn btn-primary" type="submit" style="width:100%">Request my free audit</button></div>
<p class="form-note full">We reply within 24 hours. No obligation. Preview: this form is not connected yet, so nothing will be sent.</p>
<p class="form-status" role="status" tabindex="-1" hidden></p></form></div>
<div data-rise><span class="kicker">What we check</span><h2 class="h2" style="font-size:38px;margin-bottom:28px">Where we look first</h2>
<ul class="check">
<li>{ic("check")}<span><b>Categories.</b> Primary and secondary, against the firms in the 3-pack</span></li>
<li>{ic("check")}<span><b>Citations.</b> Name, address, and phone consistency across listings</span></li>
<li>{ic("check")}<span><b>Reviews.</b> Velocity, response, and reviews that may break Google policy</span></li>
<li>{ic("check")}<span><b>Website pages.</b> Whether your site and profile tell the same story</span></li>
<li>{ic("check")}<span><b>Local technical SEO.</b> Location pages and the signals Google reads</span></li>
<li>{ic("check")}<span><b>Hidden penalties.</b> Ranking gaps and missed opportunities</span></li>
</ul>
<h3 class="h3" style="margin-top:48px;margin-bottom:16px">What happens next</h3>
<ol class="steps" style="grid-template-columns:1fr;gap:10px">
<li class="glass-l" style="flex-direction:row;align-items:flex-start;padding:16px 18px;margin:0"><span class="pin on"><i>1</i></span><p><b style="color:var(--pt-1);font-weight:500">We reply within 24 hours</b> to confirm the profile and market.</p></li>
<li class="glass-l" style="flex-direction:row;align-items:flex-start;padding:16px 18px;margin:0"><span class="pin"><i>2</i></span><p><b style="color:var(--pt-1);font-weight:500">We run the audit</b> on your listing and the competitors around it.</p></li>
<li class="glass-l" style="flex-direction:row;align-items:flex-start;padding:16px 18px;margin:0"><span class="pin"><i>3</i></span><p><b style="color:var(--pt-1);font-weight:500">You get a short, prioritized plan</b> you can act on immediately.</p></li>
</ol></div>
</div></section>
{quiz(hid="quiz-a")}
{faq_block(["audit_get","heldback","exclusive","reply"],title="About the audit",intro="What to expect before you send it.",tone="bg-mint light",hid="afaq")}''',
 cur=None,schema=ld(org_graph(),crumbs_ld("/request-your-free-gbp-audit/",[("Home","/"),("Free GBP audit","/request-your-free-gbp-audit/")]),faq_ld(["audit_get","heldback","exclusive","reply"])))

# ================= LEGAL + THANK YOU + 404 =================
def legal_html(txt):
    lines=[l.strip() for l in txt.replace("\ufeff","").split("\n") if l.strip()]
    out=[]
    for l in lines[1:]:
        if len(l)<70 and not l.endswith((".",":",";",",")) and not l.startswith("Last updated"): out.append(f"<h2>{esc(l)}</h2>")
        else: out.append(f"<p>{esc(l)}</p>")
    return "".join(out)
for slug,ttl,dsc in [("privacy-policy","Privacy policy","How Justify Local collects, uses, and protects your information."),
                     ("terms-and-conditions","Terms and conditions","The terms for using justifylocal.com."),
                     ("ada-compliance","Accessibility","How to request accessibility accommodations from Justify Local.")]:
    h=legal_html(open(f"{A}/legal/{slug}.txt").read())
    # Internal legal-review flag lives in README-v2.md, not on the page.
    # 3. TermsFeed cookie-article pointer removed. The free-plan credit is required (see README), so it is kept as a foot link.
    h=h.replace(" You can learn more about cookies on TermsFeed website article.","")
    # v2.1e: credit sentences moved out of the body into one muted, linked line at the foot (Privacy + Terms only).
    cred={"privacy-policy":(" This Privacy Policy has been created with the help of the Privacy Policy Generator.","https://www.termsfeed.com/privacy-policy-generator/","Privacy Policy Generator"),
          "terms-and-conditions":(" This Terms and Conditions agreement has been created with the help of the Terms and Conditions Generator.","https://www.termsfeed.com/terms-conditions-generator/","Terms and Conditions Generator")}.get(slug)
    if cred:
        assert h.count(cred[0])==1, slug
        h=h.replace(cred[0],"")+f'<p class="p3 legal-credit">Generated with TermsFeed’s <a href="{cred[1]}" target="_blank" rel="noopener">{cred[2]}<span class="visually-hidden"> (opens in a new tab)</span></a>.</p>'
    note=""
    page(f"/{slug}/",f"{ttl} | Justify Local",dsc,phero([("Home","/"),(ttl,f"/{slug}/")],esc(ttl),None)+f'''<section class="sec bg-cream light"><div class="wrap"><div class="legal glass-l">{note}{h}</div></div></section>''',schema=ld(org_graph()))
page("/thank-you/","Thank you | Justify Local","Thanks for contacting Justify Local.",phero([("Home","/"),("Thank you","/thank-you/")],"Thank you","Thanks for taking the time to reach out. We will get in touch within 24 hours.")+f'<section class="sec-sm sec bg-dusk dark"><div class="wrap"><a class="btn btn-quiet" href="/">Back to the homepage</a></div></section>')
page("/404.html","Page not found | Justify Local","This page does not exist.",phero([("Home","/"),("404","/404.html")],"That page is off the map","The link may be old. Try the services page or call us.")+f'<section class="sec-sm sec bg-dusk dark"><div class="wrap hero-actions" style="margin:0"><a class="btn btn-primary" href="/services/">See services</a><a class="btn btn-quiet num" href="tel:{TEL}">{PHONE}</a></div></section>')

urls=["/","/services/"]+[f'/services/{s["slug"]}/' for s in SERVICES]+["/about/","/our-results/","/faqs/","/blogs/","/contact/","/request-your-free-gbp-audit/","/privacy-policy/","/terms-and-conditions/","/ada-compliance/"]
open(f"{ROOT}/sitemap.xml","w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+"".join(f"<url><loc>{BASE}{u}</loc><lastmod>2026-11-29</lastmod></url>" for u in urls)+"</urlset>\n")
open(f"{ROOT}/robots.txt","w").write("# Preview build: keep out of search until launch\nUser-agent: *\nDisallow: /\n")
print("built v2:",len(urls)+2,"pages")
