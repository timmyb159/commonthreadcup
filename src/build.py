#!/usr/bin/env python3
"""Builds the static site into ../public from destinations.json and these templates.
Run: python3 src/build.py   (then commit public/)"""
import json, html, os, shutil
from pathlib import Path

SRC = Path(__file__).resolve().parent
OUT = SRC.parent / "public"
D = json.load(open(SRC / "destinations.json"))
PH = json.load(open(SRC / "photos.json")) if (SRC / "photos.json").exists() else {}
def credit(c, link=True):
    lic = e(c["license"])
    return f'Photo: {e(c["artist"])}, <a href="{e(c["source"])}" rel="noopener">{lic}</a>' if link else f'Photo: {e(c["artist"])}, {lic}'
MAY = [d for d in D if d["month"] == "may"]
JUNE = [d for d in D if d["month"] == "june"]
LO_ALL = min(d["lo"] for d in D)
HI_ALL = max(d["hi"] for d in D)
e = html.escape
money = lambda v: f"${v:,}"
rng = lambda d: f"{money(d['lo'])}-{money(d['hi'])}"
MONTH = {"may": "Early May", "june": "Early June"}
DATES = {"may": "Thu Apr 29 to Sun May 2, 2027", "june": "Thu June 3 to Sun June 6, 2027"}

SIL = {
 "desert": ["M0,70 C40,60 80,62 120,55 C170,46 210,64 260,58 C310,52 350,40 400,48 L400,100 L0,100Z",
            "M0,82 C60,74 110,86 170,78 C230,70 280,84 340,76 C370,72 390,74 400,76 L400,100 L0,100Z"],
 "canyon": ["M0,60 L40,60 L40,40 L90,40 L90,58 L150,58 L150,30 L210,30 L210,55 L290,55 L290,38 L340,38 L340,60 L400,60 L400,100 L0,100Z",
            "M0,80 C80,72 140,86 220,78 C300,70 350,84 400,80 L400,100 L0,100Z"],
 "hills": ["M0,60 C60,30 110,40 160,52 C210,64 250,34 310,38 C350,40 380,52 400,56 L400,100 L0,100Z",
           "M0,80 C70,62 130,78 200,70 C270,62 330,82 400,74 L400,100 L0,100Z"],
 "pines": ["M0,70 " + " ".join(f"L{x},{70 - (18 if i % 2 else 30)} L{x+10},70" for i, x in enumerate(range(10, 400, 22))) + " L400,70 L400,100 L0,100Z",
           "M0,84 C80,76 160,88 240,80 C320,72 360,84 400,82 L400,100 L0,100Z"],
 "mountain": ["M0,70 L60,35 L95,55 L150,15 L205,60 L250,30 L300,58 L350,25 L400,55 L400,100 L0,100Z",
              "M0,82 C70,70 140,86 220,76 C300,66 350,82 400,78 L400,100 L0,100Z"],
 "lake": ["M0,58 L70,30 L120,50 L180,22 L240,52 L300,34 L360,50 L400,40 L400,100 L0,100Z",
          "M0,76 L400,76 L400,100 L0,100Z"],
 "coast": ["M0,52 C50,48 90,40 130,50 C170,60 200,36 240,44 L260,60 L400,60 L400,100 L0,100Z",
           "M0,78 C40,72 80,84 120,78 C160,72 200,84 240,78 C280,72 320,84 360,78 C380,75 395,78 400,78 L400,100 L0,100Z"],
}
def art(terrain, cls="art", extra=""):
    a, b = SIL.get(terrain, SIL["hills"])
    return (f'<div class="{cls} t-{terrain}">{extra}<svg viewBox="0 0 400 100" preserveAspectRatio="none" aria-hidden="true">'
            f'<path d="{a}" fill="rgba(14,26,46,.28)"/><path d="{b}" fill="rgba(14,26,46,.45)"/></svg></div>')

def tags(d, month=True):
    t = []
    if month: t.append(f'<span class="tag">{MONTH[d["month"]]}</span>')
    if d["rec"]: t.append('<span class="tag cu">Recommended</span>')
    if d["lit2"]: t.append('<span class="tag lt">Lit par 3</span>')
    return "".join(t)

NAV = [("/", "Home"), ("/format/", "The Format"), ("/destinations/", "Destinations"), ("/join/", "Join")]

def page(path, title, desc, body, active):
    nav = "".join(f'<a href="{h}"{" aria-current=page" if h == active else ""}>{n}</a>' for h, n in NAV)
    nav += f'<a class="vote" href="/vote/"{" aria-current=page" if active == "/vote/" else ""}>Vote</a>'
    full = "The Common Thread Cup" if title is None else f"{title} | The Common Thread Cup"
    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(full)}</title>
<meta name="description" content="{e(desc)}">
<meta property="og:title" content="{e(full)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="https://commonthreadcup.com/assets/logo.jpg">
<link rel="icon" href="/assets/emblem.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cinzel:wght@600;700&family=Barlow:wght@400;500;600&family=Barlow+Condensed:wght@600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/site.css">
</head>
<body>
<header class="site-head"><div class="wrap">
<a class="brand" href="/"><img src="/assets/emblem-light.png" alt="" width="60" height="40"><span>The Common Thread Cup</span></a>
<button class="menu" aria-expanded="false" aria-controls="nav">Menu</button>
<nav class="nav" id="nav" aria-label="Main">{nav}</nav>
</div></header>
<main>
{body}
</main>
<footer class="site-foot"><div class="wrap">
<a class="brand" href="/"><img src="/assets/emblem-light.png" alt="" width="60" height="40"><span>The Common Thread Cup</span></a>
<div>{"".join(f'<a href="{h}">{n}</a>' for h, n in NAV)}<a href="/vote/">Vote</a><a href="/credits/">Photo credits</a></div>
<div>48 guys. Two teams. Spring 2027.</div>
</div></footer>
<script>
{{const b=document.querySelector('.menu'),n=document.getElementById('nav');b.addEventListener('click',()=>{{const o=n.classList.toggle('open');b.setAttribute('aria-expanded',o);b.textContent=o?'Close':'Menu';}});}}
</script>
</body>
</html>
"""
    p = OUT / path.strip("/") / "index.html" if path != "/" else OUT / "index.html"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(doc)

def photo_art(slug):
    return f'<div class="art photo" style="background-image:url(/assets/photos/{PH[slug][0]["small"]})"></div>' if PH.get(slug) else art("hills")

# ---------------- Home ----------------
home = f"""<section class="hero"><div class="wrap">
<div>
<h1><span>48 Guys.</span><span>Two Teams.</span><span>One Great Weekend.</span></h1>
<p>The Common Thread Cup is a Ryder Cup style weekend where you'll know a few guys walking in and leave with a lot more.</p>
<div class="btns"><a class="btn ghost" href="/format/">How it works</a><a class="btn" href="/vote/">Cast your vote</a></div>
</div>
<div class="logo"><img src="/assets/logo.jpg" alt="The Common Thread Cup logo: a copper ribbon looping around a flagstick and golf ball" width="900" height="600"></div>
</div>
<svg class="hills" viewBox="0 0 400 40" preserveAspectRatio="none" aria-hidden="true"><path d="M0,30 C80,10 160,26 240,18 C320,10 360,22 400,16 L400,40 L0,40Z" fill="#fff"/></svg>
</section>
<section class="facts" aria-label="Quick facts">
<div><b>48</b><span>players, 2 teams of 24</span></div>
<div><b>3 nights</b><span>Thursday to Sunday</span></div>
<div><b>May or June</b><span>2027</span></div>
<div><b>{money(LO_ALL)}-{money(HI_ALL)}</b><span>est. per person before airfare</span></div>
</section>
<section class="band sec"><div class="wrap">
<p class="kicker">The Cup</p>
<h2>Everything you need to know</h2>
<div class="lcards">
<a class="lcard" href="/format/">{photo_art("big-cedar")}<div class="body"><h3>The Format</h3><p>Two teams of 24, flights by handicap, a Friday team day with an evening par 3, and Saturday singles. 60 points, 30.5 wins it.</p><span class="go">See the weekend &rarr;</span></div></a>
<a class="lcard" href="/destinations/">{photo_art("scottsdale")}<div class="body"><h3>Destinations</h3><p>Ten places that fit the weekend: five for early May and five for early June, with courses, lodging and costs for each.</p><span class="go">Explore destinations &rarr;</span></div></a>
<a class="lcard" href="/join/">{photo_art("bend")}<div class="body"><h3>Join</h3><p>How the invites work, what you'll need before the trip, and the dates we're looking at.</p><span class="go">How to join &rarr;</span></div></a>
</div>
</div></section>
<section class="band dark sec"><div class="wrap" style="display:flex;flex-wrap:wrap;gap:20px;align-items:center;justify-content:space-between">
<div><p class="kicker">Where should we go?</p><h2>Vote for your top three</h2><p class="soft">Pick up to three destinations and tell us which dates don't work for you.</p></div>
<a class="btn" href="/vote/">Cast your vote</a>
</div></section>
<script>if(['#destinations','#may','#june'].includes(location.hash))location.replace('/destinations/');</script>"""
page("/", None, "48 guys, two teams, one great weekend of golf. A Ryder Cup style golf trip in spring 2027.", home, "/")

# ---------------- Format ----------------
fmt = """<section class="phead"><div class="wrap">
<h1>Modified Ryder Cup Rules</h1>
<p>Everything is net match play off handicaps. Every match is worth a point, and a halved match is worth half.</p>
</div></section>
<section class="band sec"><div class="wrap">
<h2>Teams and flights</h2>
<p>Each team is split into 4 flights of 6 golfers by handicap. Friday's matches are drawn at random from the 6 golfers in a flight, and uneven matches get balanced with strokes. For the Friday evening par 3, teams are redrawn so everyone gets a new partner. For Saturday singles, both teams list their players by handicap and get matched up in order, lowest against lowest. It's a little less Ryder Cup, but it makes for the closest, most fun matches on the course.</p>
<div class="days">
<div class="day"><header><b>Thursday</b><span>Arrive</span></header><ul>
<li><em>Afternoon</em>Optional round for early arrivals</li>
<li><em>Evening</em>Captains are picked and we have a welcome dinner</li>
<li><em>Night</em>Live team draft, with a draft card and fun fact for every player</li></ul></div>
<div class="day"><header><b>Friday</b><span>Team day</span></header><ul>
<li><em>Round 1, front nine</em>2-man scramble</li>
<li><em>Round 1, back nine</em>Shamble</li>
<li><em>Evening</em>Par 3 course, two-man best ball with a new partner</li></ul>
</div>
<div class="day"><header><b>Saturday</b><span>Singles</span></header><ul>
<li><em>Round 2</em>24 head-to-head singles matches, paired by handicap</li>
<li><em>Night</em>Closing dinner and the Cup handed to the winners</li></ul>
</div>
<div class="day"><header><b>Sunday</b><span>Head home</span></header><ul>
<li><em>Morning</em>Flights home. If Friday's par 3 can't happen, a quick unscored one Sunday morning for anyone with a late flight</li></ul></div>
</div>
</div></section>
<section class="band tint sec"><div class="wrap">
<h2>Format and Points Breakdown</h2>
<div class="fmts">
<div class="fmt"><h3>2-man scramble</h3><div class="when">Friday, front nine</div><div class="fpts">12 points</div><p>Both hit every shot, pick the better one, and both play from there until the ball is holed.</p></div>
<div class="fmt"><h3>Shamble</h3><div class="when">Friday, back nine</div><div class="fpts">12 points</div><p>Both drive, pick the better drive, then each plays his own ball into the hole. The better net score counts.</p></div>
<div class="fmt"><h3>Two-man best ball</h3><div class="when">Friday evening, par 3 course</div><div class="fpts">12 points</div><p>Both play their own ball the whole way, and the better net score on each hole counts. Partners are redrawn, so everyone plays with someone new.</p></div>
<div class="fmt"><h3>Singles</h3><div class="when">Saturday</div><div class="fpts">24 points</div><p>One on one, net match play. Both teams' handicap lists are lined up, 1 against 1 down to 24 against 24.</p></div>
</div>
</div></section>
<section class="band dark sec"><div class="wrap">
<h2>Scoring</h2>
<div class="score">
<div><b>36</b><span>points on Friday</span></div>
<div><b>24</b><span>points on Saturday</span></div>
<div><b>60</b><span>points in all; 30.5 wins the Cup</span></div>
<div><b>Live</b><span>leaderboard on your phone all weekend. A tie goes to a captains' playoff</span></div>
</div>
</div></section>
<section class="band sec"><div class="wrap">
<h2>Captains and the draft</h2>
<p>Nobody arrives on a team. Teams are built Thursday night, after everyone is in town.</p>
<ol class="steps">
<li><b>Captains are picked</b>Two captains are chosen at the welcome dinner on Thursday evening.</li>
<li><b>The live draft</b>Captains draft their teams live, with a draft card and a fun fact for every player.</li>
<li><b>Flights are set</b>Each team's 24 players are split into 4 flights of 6 by handicap, ready for Friday.</li>
</ol>
</div></section>"""
page("/format/", "The Format", "How the Common Thread Cup works: teams, flights, formats and scoring.", fmt, "/format/")

# ---------------- Join ----------------
join = f"""<section class="phead"><div class="wrap">
<p class="kicker">Join</p>
<h1>Everyone is one invite from everyone else</h1>
<p>The roster grows by invitation, so every guy knows a few people walking in.</p>
</div></section>
<section class="band sec"><div class="wrap two">
<div>
<h2>How the invites work</h2>
<p>It starts with a core group of six, who invite two friends each. Each of those twelve invites two more, and the first 6 guys to say yes in wave 3 each get one invite of their own. That gets us to 48 in four waves, and every guy on the roster is connected to the rest by a short chain of friends.</p>
<p class="small">An invite is a seat that belongs to whoever holds it: if your guy can't make it, you invite someone else.</p>
</div>
<div class="fig" id="wave" role="img" aria-label="Invite waves: 6 players after wave 1, 18 after wave 2, 42 after wave 3 and 48 after wave 4"><svg></svg></div>
</div></section>
<section class="band tint sec"><div class="wrap">
<h2>What you'll need</h2>
<div class="need">
<div><h3>A handicap</h3><p>Everyone plays off an official index (GHIN in the US, Golf Canada up north). No index yet? Sign up this winter and post a few rounds before the trip.</p></div>
<div><h3>A deposit</h3><p>About $250 to hold your spot, collected in early spring. The final amount and dates depend on the lodging and course terms we land.</p></div>
<div><h3>A few days</h3><p>Thursday to Sunday in early May or early June 2027, depending on where we go. Total cost runs about {money(LO_ALL)} to {money(HI_ALL)} before airfare.</p></div>
</div>
</div></section>
<section class="band dark sec"><div class="wrap">
<h2>The dates we're looking at</h2>
<div class="dates">
<div><span class="kicker">Early May</span><b>{DATES['may']}</b><span class="small">May 6 to 9 runs into Mother's Day</span></div>
<div><span class="kicker">Early June</span><b>{DATES['june']}</b><span class="small">Longer evenings for the par 3</span></div>
</div>
<p style="margin-top:22px"><a class="btn" href="/vote/">Vote and tell us which dates work</a></p>
</div></section>
<script>
{{const fig=document.getElementById('wave'),svg=fig.querySelector('svg');
const waves=[{{w:'Wave 1',who:'the core group of 6',n:6,add:6}},{{w:'Wave 2',who:'the core invites 2 each',n:18,add:12}},{{w:'Wave 3',who:'each of those invites 2',n:42,add:24}},{{w:'Wave 4',who:'first 6 of wave 3 invite 1',n:48,add:6}}];
const draw=()=>{{const W=fig.clientWidth,H=fig.clientHeight;const narrow=W<520;const left=narrow?96:175,right=W-56,top=26,rowH=(H-top-20)/waves.length;const cols=12,gap=3;const dot=Math.min(14,((right-left)-gap*(cols-1))/cols);let out='';let total=0;
waves.forEach((v,i)=>{{const y=top+i*rowH;out+=`<text x="0" y="${{y+18}}" font-size="15" font-weight="600" fill="var(--ink)">${{v.w}}</text><text x="0" y="${{y+36}}" font-size="13" fill="var(--soft)">${{narrow?'+'+v.add:v.who}}</text>`;
for(let k=0;k<v.n;k++){{const cx=left+(k%cols)*(dot+gap)+dot/2,cy=y+8+Math.floor(k/cols)*(dot+gap)+dot/2;const isNew=k>=total;out+=`<circle cx="${{cx}}" cy="${{cy}}" r="${{dot/2}}" fill="${{isNew?'var(--cu)':'var(--navy)'}}" ${{isNew?'':'opacity=".85"'}}${{k===0?' stroke="var(--cu)" stroke-width="2"':''}}></circle>`;}}
out+=`<text x="${{W-4}}" y="${{y+22}}" text-anchor="end" font-family="Barlow Condensed" font-weight="700" font-size="24" fill="var(--ink)">${{v.n}}</text>`;total=v.n;}});
out+=`<text x="${{left}}" y="${{H-2}}" font-size="13" fill="var(--soft)">Copper = new guys added in that wave</text>`;svg.setAttribute('viewBox',`0 0 ${{W}} ${{H}}`);svg.innerHTML=out;}};
new ResizeObserver(draw).observe(fig);}}
</script>"""
page("/join/", "Join", "How invites work for the Common Thread Cup, what you'll need, and the dates.", join, "/join/")

# ---------------- Destinations ----------------
pct = lambda v: (v - 800) / (2500 - 800) * 100
def bars(lst):
    rows = "".join(
        f'<div class="row"><a href="/destinations/{d["slug"]}/">{e(d["n"])}{" *" if d["lit2"] else ""}</a>'
        f'<div class="track"><i class="{"rec" if d["rec"] else ""}" style="left:{pct(d["lo"]):.1f}%;width:{pct(d["hi"])-pct(d["lo"]):.1f}%"></i></div>'
        f'<div class="v">{rng(d)}</div></div>' for d in sorted(lst, key=lambda d: d["lo"] + d["hi"]))
    ticks = "".join(f'<span style="left:{pct(t):.1f}%">{money(t)}</span>' for t in (800, 1200, 1600, 2000, 2400))
    return rows + f'<div class="axis"><div></div><div>{ticks}</div><div></div></div>'

def dcard(d):
    return (f'<a class="dcard" href="/destinations/{d["slug"]}/" data-month="{d["month"]}">'
            + (f'<div class="art photo" style="background-image:url(/assets/photos/{PH[d["slug"]][0]["small"]})"><div class="tags">{tags(d)}</div></div>' if PH.get(d["slug"]) else art(d["terrain"], extra=f'<div class="tags">{tags(d)}</div>'))
            + f'<div class="body"><h3>{e(d["n"])}</h3><div class="sub">{e(d["s"])}</div>'
            f'<div class="row2"><span class="big">{rng(d)}</span><span class="go">Details &rarr;</span></div></div></a>')

def mblock(key, title, intro, lst):
    return (f'<div class="mblock" data-month="{key}"><div class="mhead"><h2>{title}</h2><span class="small">{DATES[key]}</span></div>'
            f'<p class="soft" style="max-width:72ch;margin:-6px 0 20px">{intro}</p>'
            f'<div class="dgrid">{"".join(dcard(d) for d in lst)}</div></div>')

dest = f"""<section class="phead"><div class="wrap">
<p class="kicker">Destinations</p>
<h1>Ten places that fit the weekend</h1>
<p>Every option has an optional Thursday round, a Friday team round with an evening par 3, and a Saturday singles finale. The desert works in early May and is too hot by June. The mountains and the north are at their best in June.</p>
<div class="filters" role="group" aria-label="Filter by month"><button aria-pressed="true" data-f="all">All 10</button><button aria-pressed="false" data-f="may">Early May (5)</button><button aria-pressed="false" data-f="june">Early June (5)</button></div>
</div></section>
<section class="band sec"><div class="wrap">
{mblock("may", "Early May: the desert and the South", "Sunset is between about 7:15 and 8:15 PM, so the par 3 matters more in May. Scottsdale and Palm Springs have lit par 3 courses and can play after dark; the rest need a shotgun around 5 PM.", MAY)}
{mblock("june", "Early June: the mountains, the coast and the north", "Sunset is between about 8:25 and 9:20 PM, so a 6 PM shotgun on 9 holes finishes in daylight. San Diego's Mission Bay is the only lit option in this group, and its lights run seasonally.", JUNE)}
</div></section>
<section class="band tint sec"><div class="wrap">
<h2 style="margin-bottom:18px">Compare costs</h2>
<div class="mchart"><h3>Estimated cost per person, excluding airfare</h3><p>Golf, lodging, ground transport and a shared food and drink fund for 3 nights. Bar = low to high estimate. Copper = recommended. * = lit par 3.</p>
<h4>Early May</h4>{bars(MAY)}<h4>Early June</h4>{bars(JUNE)}</div>
</div></section>
<section class="band notes sec"><div class="wrap">
<h2 style="margin-bottom:10px">Good to know</h2>
<ul>
<li>Costs are estimates from published and operator-quoted green fees and typical rental rates for each month. Torrey Pines, Black Desert and RTJ Golf Trail group prices are estimates; group quotes come next.</li>
<li>48 players is 12 foursomes. Each Friday and Saturday course needs a block of back-to-back tee times or a shotgun. For early May, tee times and lodging get locked by January 2027; for June, by February.</li>
<li>Lodging assumes shared rental homes or condos at about 2 guys per bedroom. Private rooms for everyone would add roughly $150 to $400 per person.</li>
</ul>
<p style="margin-top:22px"><a class="btn" href="/vote/">Vote for your top three</a></p>
</div></section>
<script>
{{const bs=document.querySelectorAll('.filters button');const set=f=>{{bs.forEach(b=>b.setAttribute('aria-pressed',b.dataset.f===f));document.querySelectorAll('.mblock').forEach(m=>m.hidden=f!=='all'&&m.dataset.month!==f);}};
bs.forEach(b=>b.addEventListener('click',()=>{{set(b.dataset.f);history.replaceState(null,'',b.dataset.f==='all'?location.pathname:'#'+b.dataset.f);}}));
const h=location.hash.slice(1);if(h==='may'||h==='june')set(h);}}
</script>"""
page("/destinations/", "Destinations", "Ten destination options for the Common Thread Cup, with courses, lodging and costs.", dest, "/destinations/")

for lst in (MAY, JUNE):
    for i, d in enumerate(lst):
        prev, nxt = lst[i - 1], lst[(i + 1) % len(lst)]
        gal = "".join(f'<div class="t-{d["terrain"]}" style="background:var(--g)">{lbl}</div>' for lbl in ("Photos coming soon", "", ""))
        ph = PH.get(d["slug"], [])
        hero_art = (f'<div class="art photo" style="background-image:url(/assets/photos/{ph[0]["file"]})"></div>{"" if ph[0].get("own") else f'<div class="hcredit">{credit(ph[0])}</div>'}' if ph else art(d["terrain"]))
        if ph[1:]:
            gal = "".join(f'<figure><img src="/assets/photos/{c["small"]}" alt="{e(d["n"])}" loading="lazy"><figcaption>{credit(c)}</figcaption></figure>' for c in ph[1:4])
            gal_html = f'<div class="gal real">{gal}</div>'
        else:
            gal_html = f'<div class="gal">{gal}</div>'
        body = f"""<section class="dhero{' has-photo' if ph else ''}">{hero_art}<div class="inner"><div class="wrap">
<div class="crumb"><a href="/destinations/">Destinations</a> / {MONTH[d["month"]]}</div>
<h1>{e(d["n"])}</h1><p>{e(d["s"])}</p><div class="tags">{tags(d)}</div>
</div></div></section>
<section class="keys" aria-label="Key facts">
<div><span>Est. per person</span><b>{rng(d)}</b></div>
<div><span>Dates</span><b>{DATES[d["month"]].replace(", 2027", "")}</b></div>
<div><span>Fly into</span><b>{e(d["fly"].split(",")[0])}</b></div>
<div><span>Weather</span><b>{e(d["wx"].split(",")[0])}</b></div>
</section>
<section class="band sec"><div class="wrap dlay">
<div>
<h2>The weekend here</h2>
<ol class="itin">
<li><div class="when">Thursday afternoon, optional</div><b>{e(d["thu"])}</b></li>
<li><div class="when">Friday, Round 1</div><b>{e(d["fri"])}</b><p>Front nine scramble, back nine shamble. 24 points.</p></li>
<li><div class="when">Friday evening, par 3</div><b>{e(d["p3"])}</b><p>{e(d["lit"])}. Two-man best ball, 12 points.</p></li>
<li><div class="when">Saturday, singles</div><b>{e(d["sat"])}</b><p>24 singles matches. 24 points.</p></li>
</ol>
<h2 style="margin-top:20px">Photos</h2>
{gal_html}
</div>
<aside class="side">
<div class="box"><h3>Cost per person</h3><p class="small">3 nights, excluding airfare</p><div class="costs"><div><b>{e(d["golf"])}</b><span>golf</span></div><div><b>{e(d["lodge"])}</b><span>lodging</span></div><div><b>{e(d["fun"])}</b><span>food, drink, rides</span></div></div></div>
<div class="box"><h3>Where we'd stay</h3><p>{e(d["stay"])}</p></div>
<div class="box"><h3>Getting there</h3><p>{e(d["fly"])}</p></div>
<div class="box"><h3>Weather</h3><p>{e(d["wx"])}</p></div>
<div class="box"><h3>Off the course</h3><p>{e(d["extra"])}</p></div>
<div class="box warn"><h3>Watch out</h3><p>{e(d["watch"])}</p></div>
<a class="btn" href="/vote/?pick={d["slug"]}">Vote for {e(d["n"].split(",")[0])}</a>
</aside>
</div></section>
<section class="band tint"><div class="wrap pn">
<a href="/destinations/{prev["slug"]}/">&larr; {e(prev["n"])}</a>
<a href="/destinations/">All destinations</a>
<a href="/destinations/{nxt["slug"]}/">{e(nxt["n"])} &rarr;</a>
</div></section>"""
        page(f"/destinations/{d['slug']}/", d["n"], f"{d['n']}: {d['s']}. Courses, lodging and costs for the Common Thread Cup.", body, "/destinations/")

# ---------------- Vote ----------------
def plist(title, lst):
    return (f'<div class="plist"><h3>{title}</h3>' + "".join(
        f'<label class="opt"><input type="checkbox" value="{e(d["n"])}" data-slug="{d["slug"]}"><span class="t">{e(d["n"])}{" *" if d["lit2"] else ""}'
        f'<a href="/destinations/{d["slug"]}/">details</a></span><span class="c">{rng(d)}</span><span class="rank"></span></label>' for d in lst) + "</div>")

vote = f"""<section class="phead"><div class="wrap">
<p class="kicker">Vote</p>
<h1>Where should we go?</h1>
<p>Tap up to three destinations in the order you like them, add your name and any dates that don't work, and submit your vote. * = lit par 3.</p>
</div></section>
<section class="band sec"><div class="wrap">
<div class="picks" id="picks">{plist("Early May", MAY)}{plist("Early June", JUNE)}</div>
<form class="vote" name="vote" method="POST" data-netlify="true" netlify-honeypot="bot-field" id="vote">
<input type="hidden" name="form-name" value="vote">
<p hidden><label>Leave this empty <input name="bot-field"></label></p>
<input type="hidden" name="pick1" id="pick1"><input type="hidden" name="pick2" id="pick2"><input type="hidden" name="pick3" id="pick3">
<div class="fields">
<label for="vname">Your name<input id="vname" name="name" required autocomplete="name"></label>
<label for="vdates">Dates that don't work for you (optional)<input id="vdates" name="dates" placeholder="e.g. Apr 29 to May 2"></label>
</div>
<div class="out"><p id="msg">Pick up to three destinations above.</p><div class="btns"><button class="btn" type="submit" id="send">Submit my vote</button><button type="button" class="btn ghost" id="reset">Clear</button></div></div>
<p class="small" id="copied" aria-live="polite"></p>
</form>
<p class="small" style="margin-top:18px">Not sure yet? <a href="/destinations/">Compare all ten destinations</a>.</p>
</div></section>
<script>
{{const pk=document.getElementById('picks'),msg=document.getElementById('msg');
const all=[...pk.querySelectorAll('input')].map(i=>i.value);
let sel=[];try{{sel=JSON.parse(localStorage.getItem('ctc-picks')||'[]').filter(n=>all.includes(n)).slice(0,3)}}catch(e){{sel=[]}}
const q=new URLSearchParams(location.search).get('pick');if(q){{const i=pk.querySelector(`input[data-slug="${{CSS.escape(q)}}"]`);if(i&&!sel.includes(i.value)&&sel.length<3)sel.push(i.value);}}
const text=()=>sel.length?`Your vote:\\n${{sel.map((n,i)=>`${{i+1}}. ${{n}}`).join('\\n')}}`:'Pick up to three destinations above.';
const sync=()=>{{for(const b of pk.querySelectorAll('input')){{const i=sel.indexOf(b.value);b.checked=i>-1;b.closest('label').querySelector('.rank').textContent=i>-1?i+1:'';b.disabled=i<0&&sel.length>=3;}}msg.textContent=text();try{{localStorage.setItem('ctc-picks',JSON.stringify(sel))}}catch(e){{}}}};
pk.addEventListener('change',e=>{{const v=e.target.value;if(e.target.checked){{if(sel.length<3)sel.push(v)}}else sel=sel.filter(n=>n!==v);sync();}});
document.getElementById('reset').addEventListener('click',()=>{{sel=[];sync();}});
const vf=document.getElementById('vote');
vf.addEventListener('submit',async e=>{{e.preventDefault();const c=document.getElementById('copied');if(!sel.length){{c.textContent='Pick at least one destination first.';return}}
['pick1','pick2','pick3'].forEach((id,i)=>document.getElementById(id).value=sel[i]||'');
const btn=document.getElementById('send');btn.disabled=true;c.textContent='Sending...';
try{{const r=await fetch('/',{{method:'POST',headers:{{'Content-Type':'application/x-www-form-urlencoded'}},body:new URLSearchParams(new FormData(vf)).toString()}});if(!r.ok)throw new Error(r.status);c.textContent='Thanks, your vote is in. You can vote again to change it; the latest one counts.';}}
catch(err){{c.textContent='That did not go through. Check your connection and try again.'}}finally{{btn.disabled=false}}}});
sync();}}
</script>"""
page("/vote/", "Vote", "Vote for your top three Common Thread Cup destinations.", vote, "/vote/")

# Logo options (mockups)
def hero_variant(label, desc, mark_html):
    oid = label.split()[1].rstrip(":")
    return f"""<div class="logoopt" data-o="{oid}"><div class="optlabel" id="o{oid}"><div class="wrap"><b>{label}</b> {desc}</div></div>
<section class="hero"><div class="wrap">
<div>
<h1><span>48 Guys.</span><span>Two Teams.</span><span>One Great Weekend.</span></h1>
<p>The Common Thread Cup is a Ryder Cup style weekend where you'll know a few guys walking in and leave with a lot more.</p>
<div class="btns"><a class="btn ghost" href="/format/">How it works</a><a class="btn" href="/vote/">Cast your vote</a></div>
</div>
{mark_html}
</div>
<svg class="hills" viewBox="0 0 400 40" preserveAspectRatio="none" aria-hidden="true"><path d="M0,30 C80,10 160,26 240,18 C320,10 360,22 400,16 L400,40 L0,40Z" fill="#fff"/></svg>
</section></div>"""
opts = (hero_variant("Option 1:", "the mark in its original colors, no box or text, with a thin white outline so the navy parts show on the dark page.", '<div class="mark m1"><img src="/assets/mark-color.png" alt="Common Thread Cup mark"></div>')
      + hero_variant("Option 2:", "an all-light version. The flagstick and green turn cream and the ribbon and flag stay copper, like a logo on a navy hat.", '<div class="mark m2"><img src="/assets/mark-light.png" alt="Common Thread Cup mark"></div>')
      + hero_variant("Option 3:", "Option 2 with a soft copper glow behind it.", '<div class="mark m3"><img src="/assets/mark-light.png" alt="Common Thread Cup mark"></div>'))
page("/logo-options/", "Logo options", "Logo mockups", opts + '<section class="band"><div class="wrap"><p class="small">Mockups for review. This page isn\'t linked from the site.</p></div></section><script>{const o=new URLSearchParams(location.search).get("only");if(o)document.querySelectorAll(".logoopt").forEach(x=>x.hidden=x.dataset.o!==o);}</script>', "")

# Photo credits
rows = "".join(f'<li><a href="/destinations/{d["slug"]}/">{e(d["n"])}</a><ul>' + "".join(f'<li>{e(c["title"])}. {credit(c)}</li>' for c in PH.get(d["slug"], []) if not c.get("own")) + '</ul></li>' for d in D if PH.get(d["slug"]))
page("/credits/", "Photo credits", "Photo credits for the Common Thread Cup site.", f'<section class="phead"><div class="wrap"><h1>Photo credits</h1><p>Photos come from Wikimedia Commons under the licenses listed. Thanks to the photographers.</p></div></section><section class="band notes sec"><div class="wrap"><ul class="credits">{rows}</ul></div></section>', "")

# 404
page("/404/", "Page not found", "Page not found", '<section class="phead"><div class="wrap"><h1>That page is out of bounds</h1><p><a style="color:#fff" href="/">Back to the clubhouse</a></p></div></section>', "")
shutil.move(OUT / "404" / "index.html", OUT / "404.html"); os.rmdir(OUT / "404")

(OUT / "assets").mkdir(exist_ok=True)
shutil.copy(SRC / "site.css", OUT / "assets" / "site.css")
print("built", sum(1 for _ in OUT.rglob("*.html")), "pages")
