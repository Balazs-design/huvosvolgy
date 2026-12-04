#!/usr/bin/env python3
"""Hűvösvölgyi Autókozmetika – 5 oldalas statikus oldal generátora.
Futtatás: python3 build.py
A data-assumed jelölésű tartalmak (árak, nyitvatartás, elérhetőség, szövegek egy része)
kitaláltak: az ügyféllel egyeztetni kell.
"""
import json

# ---- Ügyféladatok (CSERÉLENDŐ) -------------------------------------------
NAME = "Hűvösvölgyi Autókozmetika"
TEL = "+36209245823"
TEL_TXT = "06 20 924 5823"
MAIL = "info@pelda.hu"         # TODO: valódi e-mail
FB = "https://www.facebook.com/people/H%C5%B1v%C3%B6sv%C3%B6lgyi-Aut%C3%B3kozmetika/100054352338659/"
PLACE = "1029 Budapest, Ördögárok utca 90."
MAPS = "https://www.google.com/maps/search/?api=1&query=H%C5%B1v%C3%B6sv%C3%B6lgyi+Aut%C3%B3kozmetika+%C3%96rd%C3%B6g%C3%A1rok+u.+90+Budapest"
HOURS = [("Hétfő–péntek", "8:00–18:00"), ("Szombat", "9:00–14:00"), ("Vasárnap", "zárva")]  # TODO

# ---- Képek: az ügyfél saját fotói (rendszámok kitakarva) ------------------
IMG = {
    "hero":    ("corvette", "Frissen mosott szürke Corvette a mosóállásban"),
    "suds":    ("gt86", "Narancs Toyota GT86 mosás után"),
    "wheel":   ("jaguar-kormany", "Jaguar E-Type műszerfal és kormány"),
    "garage":  ("amg", "Zöld Mercedes-AMG GT R a műhelyben"),
    "polish":  ("ferrari", "Piros Ferrari 308 polírozás után"),
    "wax":     ("ferrari-lampa", "Ferrari hátsó lámpák, tükröződő fényezés"),
    "tire":    ("amg", "Mercedes-AMG felni és féknyereg"),
    "black":   ("jaguar-elol", "Sárga Jaguar E-Type a műhely kapujában"),
    "parked":  ("jaguar-hatul", "Sárga Jaguar E-Type cabrio a műhelyben"),
    "sedan":   ("amg", "Zöld Mercedes-AMG GT R a mosóállásban"),
    "wet":     ("ferrari", "Piros Ferrari 308 a garázsban"),
    "seats":   ("jaguar-hatul", "Jaguar E-Type a műhelyben"),
}

def ph(key, cls="", w=0, eager=False, extra=""):
    f, alt = IMG[key]
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    return (f'<div class="ph {cls}" {extra}><img src="img/foto/{f}.jpg" alt="{alt}" {load} '
            f'decoding="async"></div>')

# ---- Ikonok (lucide) ------------------------------------------------------
def icon(paths):
    return ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{paths}</svg>')
ARROW = icon('<path d="M7 7h10v10"/><path d="M7 17 17 7"/>')
CROSS = icon('<circle cx="12" cy="12" r="10"/><path d="M22 12h-4M6 12H2M12 6V2M12 22v-4"/>')
CLOCK = icon('<circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/>')
SHIELD = icon('<path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/><path d="m9 12 2 2 4-4"/>')

# ---- Árak (KITALÁLT, egyeztetendő) ----------------------------------------
SIZES = [("kis", "Kisautó", "pl. Polo, Yaris"), ("kozep", "Közép", "pl. Octavia, Golf"), ("nagy", "Nagy", "SUV, egyterű")]
PRICES = [
    ("Kézi külső mosás", "Előmosás aktív habbal, kézi mosás, felni és gumi, kézi szárítás.", "kb. 40 perc", (6900, 7900, 9900)),
    ("Belső takarítás", "Porszívózás a csomagtartóig, műanyagok, ajtókárpitok, belső üvegek, szőnyegek.", "kb. 1 óra", (8900, 9900, 11900)),
    ("Külső-belső takarítás", "A kettő együtt. A legtöbben ezt kérik.", "1,5–2 óra", (14900, 16900, 19900)),
    ("Kárpittisztítás", "Ülések és szőnyeg gépi mosása, folttisztítás, belső takarítással együtt.", "fél nap", (29900, 34900, 39900)),
    ("Polírozás", "Fényezésmérés, gyantás tisztítás, egylépcsős gépi polírozás, védőwax.", "1 nap", (49900, 59900, 69900)),
    ("Kerámia bevonat", "Teljes polírozás után kerámia bevonat a fényezésre és a felnikre.", "2 nap", (129000, 149000, 169000)),
]
EXTRAS = [
    ("Fényszóró-polírozás (pár)", "9 900 Ft"), ("Bőrülés tisztítás és ápolás", "9 900 Ft-tól"),
    ("Kutyaszőr eltávolítás", "4 900 Ft-tól"), ("Ózonos szagtalanítás", "7 900 Ft"),
    ("Motortér tisztítás", "7 900 Ft"), ("Felnik mélytisztítása", "9 900 Ft"),
]

def ft(n):
    return f"{n:,}".replace(",", " ") + " Ft"

# ---- Közös részek ---------------------------------------------------------
PAGES = [("index.html", "Főoldal"), ("szolgaltatasok.html", "Szolgáltatások"), ("arak.html", "Árak"),
         ("rolunk.html", "Rólunk"), ("kapcsolat.html", "Kapcsolat")]

def head(title, desc):
    return f"""<!DOCTYPE html>
<html lang="hu">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="theme-color" content="#000000">
<meta property="og:type" content="website">
<meta property="og:locale" content="hu_HU">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="img/foto/corvette.jpg">
<link rel="icon" href="img/favicon.svg" type="image/svg+xml">
<link rel="preload" href="fonts/instrument-serif-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="css/fonts.css">
<link rel="stylesheet" href="css/site.css">
<script>document.documentElement.classList.add('js')</script>
</head>
<body>
<a class="skip" href="#tartalom">Ugrás a tartalomra</a>
<div class="grain" aria-hidden="true"></div>
"""

def nav(cur):
    links = "".join(
        f'<a href="{h}"{" aria-current=\"page\"" if h == cur else ""}>{t}</a>' for h, t in PAGES[1:])
    big = "".join(
        f'<a class="big" href="{h}"{" aria-current=\"page\"" if h == cur else ""}>{t}</a>' for h, t in PAGES)
    return f"""<header class="nav">
  <div class="wrap">
    <a class="brand" href="index.html">Hűvösvölgyi <span>Autókozmetika</span></a>
    <nav class="nav__links" aria-label="Fő menü">{links}</nav>
    <a class="btn nav__cta" href="kapcsolat.html">Időpontot kérek</a>
    <button class="nav__toggle" aria-label="Menü" aria-expanded="false" aria-controls="menu"><span></span></button>
  </div>
</header>
<div class="overlay" id="menu">
  {big}
  <div class="overlay__foot">
    <a class="tel" href="tel:{TEL}">{TEL_TXT}</a>
    <a class="btn btn--solid" href="kapcsolat.html" style="justify-content:center">Időpontot kérek</a>
  </div>
</div>
<main id="tartalom">
"""

def footer():
    pages = "".join(f'<li><a href="{h}">{t}</a></li>' for h, t in PAGES)
    return f"""</main>
<footer class="footer">
  <div class="wrap">
    <div class="footer__grid">
      <div class="footer__brand">
        <a class="brand" href="index.html">Hűvösvölgyi <span>Autókozmetika</span></a>
        <p>Kézi autómosás és autókozmetika a II. kerületben, az Ördögárok utcában.</p>
      </div>
      <div><h4>Oldalak</h4><ul>{pages}</ul></div>
      <div><h4>Kapcsolat</h4><ul>
        <li><a href="tel:{TEL}">{TEL_TXT}</a></li>
        <li><a href="mailto:{MAIL}" data-assumed>{MAIL}</a></li>
        <li><a href="kapcsolat.html">Időpontkérés</a></li>
      </ul></div>
      <div><h4>Itt is megtalál</h4><ul>
        <li><a href="{FB}" target="_blank" rel="noopener">Facebook</a></li>
        <li><a href="{MAPS}" target="_blank" rel="noopener">Google Térkép</a></li>
      </ul></div>
    </div>
    <div class="footer__bar">
      <span>© 2026 {NAME}</span>
      <span>{PLACE}</span>
    </div>
  </div>
</footer>
<div class="callbar" aria-hidden="false">
  <a href="kapcsolat.html">Időpontot kérek</a>
  <a href="tel:{TEL}">Hívás</a>
</div>
<script src="js/site.js" defer></script>
</body>
</html>
"""

def label(t):
    return f'<p class="label rv">{t}</p>'

def cta_section():
    return f"""<section class="cta">
  {ph('parked', w=1800)}
  <div class="wrap">
    <div class="cta__box rv">
      <h2>Foglaljon időpontot</h2>
      <p>Hívjon minket, vagy írja meg, milyen autóval jönne és mit szeretne. Munkanapokon pár órán belül visszajelzünk.</p>
      <div class="cta__actions">
        <a class="btn btn--solid" href="kapcsolat.html">Időpontot kérek {ARROW}</a>
        <a class="tel-big" href="tel:{TEL}">{TEL_TXT}</a>
      </div>
    </div>
  </div>
</section>
"""

def page(fname, title, desc, body):
    html = head(title, desc) + nav(fname) + body + footer()
    open(fname, "w", encoding="utf-8").write(html)

# ---- Főoldal --------------------------------------------------------------
home_cards = [
    ("suds", "Kézi mosás", 6900, "Előmosás aktív habbal, kézi mosás két vödörrel, felni és gumi, kézi szárítás.", "mosas"),
    ("wheel", "Külső-belső takarítás", 14900, "A kézi mosás mellé porszívózás, műszerfal, ajtókárpitok és belső üvegek.", "belso"),
    ("wax", "Polírozás és bevonat", 49900, "Hologramok és finom karcok eltávolítása, utána kerámia vagy wax védelem.", "polir"),
]
cards = "".join(f"""
      <a class="card rv" style="--d:{i*0.15}s" href="szolgaltatasok.html#{anchor}">
        {ph(k, w=900)}
        <div class="card__body">
          <div class="card__top"><h3>{t}</h3><span class="price" data-assumed>{ft(p)}-tól</span></div>
          <p>{d}</p>
          <span class="more"><span class="ulink">Részletek</span> →</span>
        </div>
      </a>""" for i, (k, t, p, d, anchor) in enumerate(home_cards))

features = [
    (CROSS, "Kézzel, alaposan", "Minden autót kézzel mosunk, két vödörrel és puha kesztyűvel, hogy a homok ne karcolja a fényezést."),
    (CLOCK, "Időpontra dolgozunk", "Nem kell sorban állni. Megbeszéljük, mikor hozza, és megmondjuk, mikorra lesz kész."),
    (SHIELD, "Fix ár, előre", "Az árlistából előre látja, mennyit fizet. Ha az autó a szokottnál koszosabb, munka előtt szólunk."),
]
feats = "".join(f"""
        <div class="feature rv" style="--d:{i*0.2}s" data-assumed>
          <span class="ico">{ic}</span>
          <div><h3>{t}</h3><p>{d}</p></div>
        </div>""" for i, (ic, t, d) in enumerate(features))

page("index.html",
     f"Autókozmetika Hűvösvölgyben | {NAME}",
     "Kézi autómosás, belső takarítás, kárpittisztítás, polírozás és kerámia bevonat Budapest II. kerületében, Hűvösvölgyben. Időpontra, fix árakkal.",
     f"""<section class="hero">
  <div class="wrap hero__text">
    <h1 class="enter">Autókozmetika Hűvösvölgyben</h1>
    <p class="lead enter" style="--d:.2s">Kézi mosás, belső takarítás, polírozás és kerámia bevonat a II. kerületben. Időpontra, fix árakkal.</p>
    <div class="hero__cta enter" style="--d:.4s">
      <a class="btn btn--solid" href="kapcsolat.html">Időpontot kérek {ARROW}</a>
      <a class="arrow-link" href="arak.html">Árak {ARROW}</a>
    </div>
    <p class="hero__fact enter" style="--d:.5s"><a class="ulink" href="{MAPS}" target="_blank" rel="noopener">4,7 a Google-on, 23 vélemény</a> · Ördögárok utca 90.</p>
  </div>
  <div class="hero__img enter-img">{ph('hero', w=2000, eager=True)}</div>
</section>

<section class="sec" id="szolgaltatasok">
  <div class="wrap">
    {label('Szolgáltatások')}
    <div class="split-head">
      <h2 class="rv">Minden részletre figyelünk</h2>
      <p class="rv" style="--d:.1s">A heti mosástól a teljes felújításig. A pontos ár az autó méretétől függ, az árlistában előre megnézheti.</p>
    </div>
    <div class="cards">{cards}
    </div>
  </div>
</section>

<section class="band">
  {ph('black', w=2000)}
  <div class="wrap">
    <blockquote class="rv">Kézzel mossuk, kézzel szárítjuk, és csak akkor adjuk vissza, ha mi is szívesen beülnénk.</blockquote>
    <cite class="rv" style="--d:.15s">{NAME}</cite>
  </div>
</section>

<section class="sec">
  <div class="wrap why">
    <div>
      {label('Miért hozzánk')}
      <h2 class="rv">Jó kezekben lesz az autója</h2>
      <div class="rv" style="--d:.15s">{ph('garage', w=1200)}</div>
    </div>
    <div class="features">{feats}
      <a class="arrow-link rv" style="--d:.6s" href="rolunk.html">Rólunk {ARROW}</a>
    </div>
  </div>
</section>

{cta_section()}""")

# ---- Szolgáltatások -------------------------------------------------------
SVCS = [
    ("mosas", "suds", "Kézi külső mosás",
     "A heti vagy havi mosás. Aktív habbal fellazítjuk a koszt, aztán kézzel, két vödörrel mossuk le, hogy a homok ne karcolja a fényezést.",
     ["Előmosás aktív habbal", "Kézi mosás két vödörrel", "Felni és gumi tisztítása, gumiápolás", "Kézi szárítás mikroszálas kendővel"],
     6900, "kb. 40 perc"),
    ("belso", "wheel", "Belső takarítás",
     "Porszívózás a csomagtartóig, a műanyag felületek letörlése és ápolása, ablakok belülről. Utána a szélvédő a szembe sütő napban sem csíkos.",
     ["Porszívózás, csomagtartóval együtt", "Műszerfal, középkonzol, ajtókárpitok", "Belső üvegek és tükrök", "Lábszőnyegek tisztítása"],
     8900, "kb. 1 óra"),
    ("karpit", "seats", "Kárpittisztítás",
     "Ha a porszívó már kevés: foltok, kiömlött kávé, a gyerekülés nyoma. Az üléseket és a szőnyeget gépi extrakcióval mossuk ki, és megszárítjuk.",
     ["Ülések és szőnyeg gépi mosása", "Folttisztítás", "Kutyaszőr eltávolítása", "Ózonos szagtalanítás kérésre"],
     29900, "fél nap"),
    ("polir", "polish", "Polírozás",
     "A napfényben látszó kör alakú karcok és a mosókefe nyomai polírozással eltüntethetők. A fényezés állapota szerint egy- vagy kétlépcsős polírozást végzünk.",
     ["Fényezésvastagság mérése előtte", "Gyantás tisztítás (clay)", "Egy- vagy kétlépcsős gépi polírozás", "Védőwax a végén"],
     49900, "1 nap"),
    ("keramia", "wax", "Kerámia bevonat",
     "A polírozott fényezésre kerámia bevonatot viszünk fel. A víz lepereg róla, a kosz nehezebben tapad meg, és az autót sokkal könnyebb lemosni.",
     ["Teljes polírozás előtte", "Bevonat a fényezésre és a felnikre", "Kötési idő a műhelyben", "Ápolási útmutató az átadáskor"],
     129000, "2 nap"),
    ("felni", "tire", "Felni és fényszóró",
     "A fékportól barna felni és a besárgult fényszóró öregíti az autót a legjobban. Mindkettő néhány óra alatt rendbe hozható.",
     ["Felnik mélytisztítása", "Fényszóró-polírozás UV-védelemmel", "Gumiápolás"],
     9900, "1–2 óra"),
]
rows = "".join(f"""
    <article class="svc" id="{sid}">
      <div class="svc__img rv">{ph(k, w=1300)}</div>
      <div>
        <p class="svc__num rv">{i+1:02d}</p>
        <h2 class="rv">{t}</h2>
        <p class="rv">{d}</p>
        <ul class="ticks rv">{''.join(f'<li>{x}</li>' for x in ticks)}</ul>
        <div class="svc__foot rv">
          <span class="svc__price" data-assumed><strong>{ft(p)}-tól</strong> · {dur}</span>
          <a class="arrow-link" href="kapcsolat.html?szolg={sid}">Ezt kérem {ARROW}</a>
        </div>
      </div>
    </article>""" for i, (sid, k, t, d, ticks, p, dur) in enumerate(SVCS))

page("szolgaltatasok.html",
     f"Szolgáltatások | {NAME}",
     "Kézi mosás, belső takarítás, kárpittisztítás, polírozás, kerámia bevonat, felni- és fényszóró-felújítás Hűvösvölgyben.",
     f"""<section class="phero">
  <div class="wrap">
    <h1 class="enter">Szolgáltatások</h1>
    <p class="lead enter" style="--d:.2s">A gyors kézi mosástól a kerámia bevonatig. Mindent kézzel végzünk, időpontra.</p>
  </div>
</section>
<section class="sec--tight" style="padding-top:24px">
  <div class="wrap">{rows}
  </div>
</section>
{cta_section()}""")

# ---- Árak -----------------------------------------------------------------
size_btns = "".join(
    f'<button type="button" data-size="{k}" aria-pressed="{"true" if k == "kozep" else "false"}">{t}<small>{s}</small></button>'
    for k, t, s in SIZES)
prow = "".join(f"""
      <tr data-p='{json.dumps({k: ft(v) for (k, _, _), v in zip(SIZES, vals)}, ensure_ascii=False)}' data-assumed>
        <td class="pname">{n}</td>
        <td class="pdesc">{d}</td>
        <td class="pval"><span class="v">{ft(vals[1])}</span><small>{dur}</small></td>
      </tr>""" for n, d, dur, vals in PRICES)
extras = "".join(f'<div data-assumed><span>{n}</span><span>{p}</span></div>' for n, p in EXTRAS)

page("arak.html",
     f"Árak | {NAME}",
     "Autókozmetika árak Hűvösvölgyben: kézi mosás, belső takarítás, kárpittisztítás, polírozás, kerámia bevonat, autóméret szerint.",
     f"""<section class="phero">
  <div class="wrap">
    <h1 class="enter">Árak</h1>
    <p class="lead enter" style="--d:.2s">Fix árak, az autó mérete szerint. Ha az autó a szokottnál koszosabb, a felárat még a munka előtt megmondjuk.</p>
  </div>
</section>
<section class="sec--tight" style="padding-top:16px">
  <div class="wrap">
    <div class="sizes rv" role="group" aria-label="Autó mérete">{size_btns}</div>
    <table class="ptable rv"><tbody>{prow}
    </tbody></table>
  </div>
</section>
<section class="sec--tight">
  <div class="wrap">
    {label('Kiegészítők')}
    <h2 class="rv" style="margin-bottom:32px">Bármelyik csomag mellé</h2>
    <div class="extras rv">{extras}</div>
    <p class="note rv">Az árak bruttó árak. Készpénzzel és bankkártyával is fizethet. Céges autóra számlát adunk.</p>
  </div>
</section>
{cta_section()}""")

# ---- Rólunk ---------------------------------------------------------------
faqs = [
    ("Meg kell várnom az autót?", "Nem kell. Leadhatja reggel, és szólunk, amikor elkészült. Egy kézi mosást viszont meg is várhat."),
    ("Mennyi ideig tart?", "Kézi mosás kb. 40 perc, külső-belső takarítás 1,5–2 óra, kárpittisztítás fél nap, polírozás egy nap, kerámia bevonat két nap."),
    ("Hogyan fizethetek?", "Készpénzzel és bankkártyával, átvételkor. Céges autóra számlát adunk."),
    ("Mi van, ha nagyon koszos az autó?", "Erősen szennyezett belső térnél (kutyaszőr, homok, sok folt) felárat számolunk. Ezt mindig a munka előtt megmondjuk."),
    ("Mennyi ideig tart a kerámia bevonat?", "Rendszeres kézi mosással évekig. Az átadáskor elmondjuk, hogyan érdemes mosni, hogy minél tovább kitartson."),
]
faq = "".join(f'<details class="rv" data-assumed><summary>{q}</summary><p>{a}</p></details>' for q, a in faqs)

page("rolunk.html",
     f"Rólunk | {NAME}",
     "Kis csapat Hűvösvölgyben: kézi autómosás és autókozmetika időpontra, a II. kerületben.",
     f"""<section class="phero">
  <div class="wrap">
    <h1 class="enter">Rólunk</h1>
    <p class="lead enter" style="--d:.2s">Kis csapat vagyunk Hűvösvölgyben. Családi autón, sportautón és veteránon ugyanúgy dolgozunk: kézzel, időpontra.</p>
    <div class="phero__img enter-img">{ph('sedan', w=2000, eager=True)}</div>
  </div>
</section>
<section class="sec">
  <div class="wrap about">
    <div class="prose" data-assumed>
      <p class="rv">Az autókozmetika nálunk kézimunka. Nincs mosóalagút, és nincs sietség.</p>
      <p class="rv">Időpontra dolgozunk, ezért amikor leadja az autót, már tudjuk, mit csinálunk vele, és meg tudjuk mondani, mikorra lesz kész. Ha munka közben észreveszünk valamit, amire érdemes figyelni, például egy kőfelverődést vagy egy kopott gumit, szólunk.</p>
      <p class="rv">Sok ügyfelünk a környéken lakik vagy dolgozik: reggel leteszi az autót, délután elviszi.</p>
    </div>
    <div class="rv" style="--d:.15s">{ph('wet', w=1100)}</div>
  </div>
</section>
<section class="sec" style="padding-top:0">
  <div class="wrap">
    {label('Gyakori kérdések')}
    <div class="faq">{faq}</div>
  </div>
</section>
{cta_section()}""")

# ---- Kapcsolat ------------------------------------------------------------
hours = "".join(f"<span>{d}</span><span>{h}</span>" for d, h in HOURS)
opts = "".join(f'<option value="{t}" data-id="{sid}">{t}</option>' for sid, _, t, *_ in SVCS)

page("kapcsolat.html",
     f"Kapcsolat és időpontkérés | {NAME}",
     "Kérjen időpontot autókozmetikára Hűvösvölgyben telefonon vagy az űrlapon.",
     f"""<section class="phero" style="padding-bottom:48px">
  <div class="wrap">
    <h1 class="enter">Kapcsolat</h1>
    <p class="lead enter" style="--d:.2s">Hívjon, vagy írja meg az űrlapon, milyen autóval jönne és mit szeretne. Munkanapokon pár órán belül visszajelzünk.</p>
  </div>
</section>
<section class="sec--tight" style="padding-top:24px">
  <div class="wrap contact">
    <dl class="cinfo rv">
      <div><dt>Telefon</dt><dd><a href="tel:{TEL}" class="ulink">{TEL_TXT}</a></dd></div>
      <div><dt>E-mail</dt><dd><a href="mailto:{MAIL}" class="ulink" data-assumed>{MAIL}</a></dd></div>
      <div><dt>Cím</dt><dd>{PLACE}<small>Budapest II. kerület, Hűvösvölgy · <a class="ulink" href="{MAPS}" target="_blank" rel="noopener">Útvonalterv a Google Térképen</a></small></dd></div>
      <div><dt>Nyitvatartás</dt><dd><a class="ulink" href="{MAPS}" target="_blank" rel="noopener">Aktuális nyitvatartás a Google Térképen</a><small>Hívás előtt érdemes ránézni, ünnepnapokon változhat.</small></dd></div>
      <div><dt>Facebook</dt><dd><a href="{FB}" class="ulink" target="_blank" rel="noopener">Hűvösvölgyi Autókozmetika</a></dd></div>
    </dl>
    <form class="form rv" style="--d:.15s" data-mail="{MAIL}" novalidate>
      <div class="form__fields">
        <div class="row">
          <div class="field"><label for="f-nev">Név</label><input id="f-nev" name="nev" autocomplete="name" required></div>
          <div class="field"><label for="f-tel">Telefonszám</label><input id="f-tel" name="tel" type="tel" autocomplete="tel" inputmode="tel" required></div>
        </div>
        <div class="row">
          <div class="field"><label for="f-auto">Autó típusa</label><input id="f-auto" name="auto" placeholder="pl. Škoda Octavia kombi"></div>
          <div class="field"><label for="f-szolg">Szolgáltatás</label><select id="f-szolg" name="szolg">{opts}<option>Még nem tudom, segítsenek</option></select></div>
        </div>
        <div class="field"><label for="f-nap">Melyik nap lenne jó?</label><input id="f-nap" name="nap" placeholder="pl. jövő kedd délelőtt"></div>
        <div class="field"><label for="f-uzenet">Üzenet</label><textarea id="f-uzenet" name="uzenet" rows="3" placeholder="Bármi, amit érdemes tudnunk az autóról"></textarea></div>
        <div style="display:flex;flex-wrap:wrap;gap:16px 24px;align-items:center">
          <button class="btn btn--solid" type="submit">Időpontot kérek {ARROW}</button>
          <span class="hint">A gomb megnyitja a levelezőjét egy előre kitöltött üzenettel.</span>
        </div>
      </div>
      <div class="form__done" role="status">
        <h3>Már csak el kell küldenie</h3>
        <p>Megnyílt a levelezője az előre kitöltött üzenettel. Ha nem nyílt meg, hívjon minket: <a class="ulink" href="tel:{TEL}">{TEL_TXT}</a></p>
      </div>
    </form>
  </div>
</section>
<script>
(function(){{var m=location.search.match(/szolg=([a-z]+)/);if(!m)return;var o=document.querySelector('#f-szolg option[data-id="'+m[1]+'"]');if(o)o.selected=true;}})();
</script>""")

print("kész:", ", ".join(p for p, _ in PAGES))
