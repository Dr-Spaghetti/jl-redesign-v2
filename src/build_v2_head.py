import json, re, os, html, shutil
from content import *
ROOT=os.environ.get("V2_ROOT","/workspace/jl-redesign/site-v2")
A="/workspace/jl-redesign/audit"
esc=html.escape
marquee=json.load(open(f"{A}/marquee.json"))
def tour_url(u):
    u=u.replace("http://google.com/","https://www.google.com/")
    m=re.search(r"/fid/(0x[0-9a-fA-F]+):(0x[0-9a-fA-F]+)",u)
    if m:
        return f"https://www.google.com/maps?cid={int(m.group(2),16)}"
    m=re.search(r"(https://www\.google\.com/maps/place/[^/@]+)",u)
    if m:
        return m.group(1).rstrip("/")
    return u
marquee={("East Cherokee Veterinary Clinic" if k.startswith("East Chrokee") else k):tour_url(v) for k,v in marquee.items()}
# Live marquee only has a bare /maps/place/<name> search for these 6, which opens an empty map.
# CIDs come from the v2 photosphere FIDs; each was opened in Chrome and resolves to the named business.
TOUR_CID={
 "Jacoby & Meyers":"9300412518613935601",
 "Morris Bart":"16794113986300908494",
 "NextLaw - Seattle":"11480832250450948833",
 "Omega Law Group":"11554349131193602076",
 "Schiller & Hamilton":"3876799643163242429",
 "Siegfried & Jensen":"6125394003563543315",
}
for _k,_cid in TOUR_CID.items():
    assert _k in marquee, _k
    marquee[_k]=f"https://www.google.com/maps?cid={_cid}"
# v2.1f: the marquee's Hennessey cid (6535640207074151789) is the listing that carries the tour and it is named
# "Hennessey Studios" (verified in Chrome), so the tile is labelled Hennessey Studios. The Hennessey Digital listing has no tour.
assert marquee["Hennessey Digital"]=="https://www.google.com/maps?cid=6535640207074151789"
marquee={("Hennessey Studios" if k=="Hennessey Digital" else k):v for k,v in marquee.items()}
# v2.1e: the NextLaw cid is NextLaw PLLC, 115 State Ave NE, Olympia WA (verified in Chrome), so label it Olympia.
marquee={("NextLaw - Olympia" if k=="NextLaw - Seattle" else k):v for k,v in marquee.items()}

# ---------- icons (lucide, stroke 1.5) ----------
def ic(name):
    p={
    "arrow":'<path d="M5 12h14"/><path d="m12 5 7 7-7 7"/>',
    "phone":'<path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72c.13.96.36 1.9.7 2.81a2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45c.91.34 1.85.57 2.81.7A2 2 0 0 1 22 16.92z"/>',
    "mail":'<rect x="2" y="4" width="20" height="16" rx="2"/><path d="m22 7-10 6L2 7"/>',
    "clock":'<circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/>',
    "pin":'<path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0Z"/><circle cx="12" cy="10" r="3"/>',
    "check":'<path d="M20 6 9 17l-5-5"/>',
    "plus":'<path d="M12 5v14"/><path d="M5 12h14"/>',
    "chev":'<path d="m9 18 6-6-6-6"/>',
    "globe":'<circle cx="12" cy="12" r="10"/><path d="M2 12h20"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/>',
    "badge":'<path d="M3.85 8.62a4 4 0 0 1 4.78-4.77 4 4 0 0 1 6.74 0 4 4 0 0 1 4.78 4.78 4 4 0 0 1 0 6.74 4 4 0 0 1-4.77 4.78 4 4 0 0 1-6.75 0 4 4 0 0 1-4.78-4.77 4 4 0 0 1 0-6.76Z"/><path d="m9 12 2 2 4-4"/>',
    "map":'<path d="M14.1 6.1 9.9 3.9a2 2 0 0 0-1.8 0L3.6 6.2A1 1 0 0 0 3 7.1v12.3a1 1 0 0 0 1.4.9l3.7-1.9a2 2 0 0 1 1.8 0l4.2 2.2a2 2 0 0 0 1.8 0l4.5-2.3a1 1 0 0 0 .6-.9V5.1a1 1 0 0 0-1.4-.9l-3.7 1.9a2 2 0 0 1-1.8 0Z"/><path d="M15 6v15"/><path d="M9 3v15"/>',
    "orbit":'<circle cx="12" cy="12" r="3"/><path d="M3 12a9 4 0 1 0 18 0 9 4 0 1 0-18 0"/>',
    "menu":'<path d="M4 6h16"/><path d="M4 12h16"/><path d="M4 18h16"/>',
    "ext":'<path d="M15 3h6v6"/><path d="M10 14 21 3"/><path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/>',
    "search":'<circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/>',
    "msg":'<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>',
    }[name]
    return f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{p}</svg>'

SOC_IC={ # simple-icons style marks, single color
 "Facebook":'<path fill="currentColor" d="M9.1 23.7v-8H6.6V12h2.5v-1.6c0-4.1 1.9-6 5.9-6 .8 0 2.1.2 2.7.3v3.3h-1.5c-1.9 0-2.6.7-2.6 2.6V12h3.9l-.7 3.7h-3.2v8.1A12 12 0 1 0 9.1 23.7z"/>',
 "X":'<path fill="currentColor" d="M18.9 1.2h3.7l-8 9.2L24 22.8h-7.4l-5.8-7.6-6.6 7.6H.5l8.6-9.8L0 1.2h7.6l5.2 6.9zm-1.3 19.4h2L6.5 3.2H4.3z"/>',
 "YouTube":'<path fill="currentColor" d="M23.5 6.2a3 3 0 0 0-2.1-2.1C19.5 3.6 12 3.6 12 3.6s-7.5 0-9.4.5A3 3 0 0 0 .5 6.2 31 31 0 0 0 0 12a31 31 0 0 0 .5 5.8 3 3 0 0 0 2.1 2.1c1.9.5 9.4.5 9.4.5s7.5 0 9.4-.5a3 3 0 0 0 2.1-2.1A31 31 0 0 0 24 12a31 31 0 0 0-.5-5.8zM9.6 15.6V8.4l6.2 3.6z"/>',
 "Instagram":'<path fill="none" stroke="currentColor" stroke-width="1.6" d="M7 2.5h10A4.5 4.5 0 0 1 21.5 7v10a4.5 4.5 0 0 1-4.5 4.5H7A4.5 4.5 0 0 1 2.5 17V7A4.5 4.5 0 0 1 7 2.5z"/><circle cx="12" cy="12" r="4.2" fill="none" stroke="currentColor" stroke-width="1.6"/><circle cx="17.6" cy="6.4" r="1.1" fill="currentColor"/>',
 "TikTok":'<path fill="currentColor" d="M16.6 5.8A4.3 4.3 0 0 1 15.5 3h-3.1v12.4a2.6 2.6 0 1 1-2.6-2.6c.3 0 .5 0 .8.1V9.7a5.8 5.8 0 1 0 5 5.7V9.1a7.4 7.4 0 0 0 4.3 1.4V7.4a4.3 4.3 0 0 1-3.3-1.6z"/>',
}

# ---------- map ----------
def build_map():
    s=open(f"{A}/us-map.svg").read()
    d=re.search(r'<path class="jl-land"[^>]* d="([^"]+)"',s).group(1)
    d=re.sub(r'(\d+)\.(\d)',lambda m: str(round(float(m.group(0)))),d)
    circ=re.findall(r'<circle cx="([\d.]+)" cy="([\d.]+)" r="[\d.]+"><title>([^<]+)</title>',s)
    dots="".join(f'<circle cx="{float(x):.0f}" cy="{float(y):.0f}" r="3.8"/>' for x,y,t in circ)
    svg=(f'<svg viewBox="0 0 960 604" role="img" aria-labelledby="maptitle"><title id="maptitle">Map of the United States with {len(circ)} green markers for the cities on the Justify Local coverage map</title>'
         f'<path class="land" d="{d}"/><g class="dots">{dots}</g></svg>')
    return svg,[t for _,_,t in circ]
MAP_SVG,CITIES=build_map()
NCITY=len(CITIES)

# ---------- schema ----------
ORG_ID=f"{BASE}/#organization"
def org_graph():
    return {"@type":["Organization","ProfessionalService"],"@id":ORG_ID,"name":"Justify Local","alternateName":"JustifyLocal","legalName":"JustifyLocal LLC",
     "url":BASE,"logo":f"{BASE}/assets/img/jl-logo.png","image":f"{BASE}/assets/img/og-card.jpg",
     "email":EMAIL,"telephone":"+1-321-587-8439",
     "description":"Local SEO and Google Business Profile agency for law firms and local businesses: GBP verification, suspension reinstatement, 1-star review removal, Google 360° virtual tours, and market expansion.",
     "areaServed":[{"@type":"Place","name":"North America"},{"@type":"Place","name":"Europe"}],
     "openingHoursSpecification":{"@type":"OpeningHoursSpecification","dayOfWeek":["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"],"opens":"00:00","closes":"23:59"},
     "contactPoint":[{"@type":"ContactPoint","telephone":"+1-321-587-8439","email":EMAIL,"contactType":"customer support","hoursAvailable":"Mo-Su 00:00-23:59"}],
     "founder":{"@id":f"{BASE}/about/#vincent-crocitto"},
     "sameAs":[u for _,u in SOCIAL]+[GBP_SHARE],
     "knowsAbout":["Local SEO","Google Business Profile","Google Maps","Google 360° virtual tours","Review removal","GBP suspension reinstatement","AI search visibility"]}
def person():
    return {"@type":"Person","@id":f"{BASE}/about/#vincent-crocitto","name":"Vincent Crocitto","alternateName":"Vinny Crocitto","jobTitle":"Founder & CEO","worksFor":{"@id":ORG_ID},
     "description":"Level 10 Google Local Guide and Google Product Expert for Google Maps and Google Business Profile."}
def website():
    return {"@type":"WebSite","@id":f"{BASE}/#website","url":BASE,"name":"Justify Local","publisher":{"@id":ORG_ID},"inLanguage":"en-US"}
def crumbs_ld(path,items):
    return {"@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":i+1,"name":n,"item":BASE+u} for i,(n,u) in enumerate(items)]}
def faq_ld(keys):
    return {"@type":"FAQPage","mainEntity":[{"@type":"Question","name":FAQ_ALL[k][0],"acceptedAnswer":{"@type":"Answer","text":FAQ_ALL[k][1]}} for k in keys]}
def ld(*nodes):
    g={"@context":"https://schema.org","@graph":[n for n in nodes if n]}
    return '<script type="application/ld+json">'+json.dumps(g,ensure_ascii=False,separators=(",",":"))+'</script>'

