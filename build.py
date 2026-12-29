"""Build Eliza's bilingual blog from local, curated archive data. Python 3.10+."""
from __future__ import annotations

import argparse
import csv
from datetime import date
from functools import partial
from html import escape as esc, unescape
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import re
import shutil
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent
PROJECT = "elizaolarean.com"
GIFT_ENABLED = True  # Temporary welcome on the two homepages only.
OUT = ROOT / "dist"
PAGES_ROOT = ROOT / "dist-pages"
PAGES_OUT = PAGES_ROOT / PROJECT


def data(name):
    return json.loads((ROOT / "content" / (name + ".json")).read_text(encoding="utf8"))


posts, pages, photos, categories, visited = map(data, ["posts", "pages", "images", "categories", "visited"])
world = (ROOT / "content/world.svg").read_text(encoding="utf8")
missing = {}
with (ROOT / "recovery/media.csv").open(encoding="utf8", newline="") as f:
    for row in csv.DictReader(f):
        if row["role"] in ("inline", "cover", "video") and row["upload"] not in photos:
            missing.setdefault(row["page"], set()).add(row["upload"])

# Paths retain original slugs. The three pages sharing a WordPress language query
# have separate English directories to make both versions work on static servers.
HOME = {"ro": "/", "en": "/en/"}
ARCHIVE = {"ro": "/articole/", "en": "/en/archive/"}
PLACES = {"ro": "/locuri-vizitate/", "en": "/where-i-have-been/"}
GALLERY = {"ro": "/inspiratie/", "en": "/travel-inspirations/"}
ABOUT = {"ro": "/about-me/", "en": "/en/about-me/"}
CONTACT = {"ro": "/contact/", "en": "/en/contact/"}
NAV = [HOME, ABOUT, PLACES, GALLERY, CONTACT]
MONTHS = {
    "ro": "ianuarie februarie martie aprilie mai iunie iulie august septembrie octombrie noiembrie decembrie".split(),
    "en": "January February March April May June July August September October November December".split(),
}
ALIASES = {
    "/2017/03/24/activitati-si-recomandari-rio-de-janeiro/": "/2017/03/27/activitati-si-recomandari-rio-de-janeiro/",
    "/2017/03/30/ghid-buenos-aires/": "/2017/03/26/ghid-buenos-aires/",
    "/2017/06/04/5-islands-from-caraibe-in-photos/": "/2017/06/04/photos-of-5-islands-in-the-caraibbean/",
    "/despre-mine/": "/about-me/", "/idei-de-calatorit/": "/inspiratie/",
}
# Categories seen in navigation and article headers. A few changed over time.
COUNTRIES = {
    "RO": ("romania-ro", "romania"), "IT": ("italia", "italy"), "BR": ("brazilia", "brazil"),
    "AR": ("argentina", "argentine"), "CN": ("china-ro", "china"), "HK": ("hong-kong", "hongkong"),
    "JP": ("japonia", "japan"), "IN": ("india-ro", "india"), "US": ("sua-ro", "sua"),
    "KY": ("insulele-cayman", "cayman-islands"), "MG": ("madagascar-ro", "madagascar"),
    "AQ": ("antarctica-ro", "antarctica"), "AE": ("emiratele-arabe-unite", "united-arab-emirates"),
    "FR": ("franta", "france"), "MU": ("mauritius-ro", "mauritius"), "LK": ("sri-lanka-ro", "scri-lanka"),
    "MV": ("maldive", "the-maldives"), "ES": ("spania", "spain"), "TH": ("thailanda", "thailand"),
}
# Use explicitly named destinations to surface articles that WordPress filed
# only under Featured. Never infer a visit from this index.
EXTRA = {
    "FR": "paris", "IT": "venezia|venetia|verona|siena|bologna|city-love|orasul-iubirii",
    "IN": "india", "US": "nevada|miam|alaska|grandcanyon|marelecanion|viza-sua",
    "RO": "bukovina|bucovina|athenaeum|ateneul|festivalurilor", "KY": "central-america|america-centrala",
    "BR": "rio-de-janeiro|riodejaneiro", "MU": "mauritius", "ES": "barcelona", "TH": "thailand",
    "JP": "okinawa|kyoto", "AQ": "antarctica|beagle",
}
for code, pair in COUNTRIES.items():
    for lang, slug in zip(("ro", "en"), pair):
        key = f"/{slug}/"
        pattern = EXTRA.get(code)
        more = [k for k, d in posts.items() if d["lang"] == lang and pattern and re.search(pattern, k)]
        if key in categories or more:
            entry = categories.setdefault(key, {"title": visited[code]["name"], "lang": lang, "links": []})
            entry["links"] = [k for k, p in posts.items() if p["lang"] == lang and (k in entry["links"] or k in more)]
            ALIASES.pop(key, None)


def link(path, text, cls=""):
    return f'<a class="{cls}" href="{esc(path)}">{esc(text)}</a>'


def language(lang):
    return "en" if lang == "ro" else "ro"


def stamp(p):
    d = date.fromisoformat(p["date"])
    return f'<time datetime="{d}">{MONTHS[p["lang"]][d.month - 1]} {d.day}, {d.year}</time>'


def cover(p):
    return photos.get(p.get("cover"), {}).get("file")


def photo(p, eager=False):
    if not cover(p):
        return ""
    loading = "eager" if eager else "lazy"
    return f'<img loading="{loading}" src="/static/{quote(cover(p))}" alt="">'


def navigation(lang, path, alternate):
    ro = lang == "ro"
    home = HOME[lang]
    other = language(lang)
    menu = []
    for group, title in zip(NAV, pages[home]["nav"]):
        el = link(group[lang], title, "current" if path == group[lang] else "")
        if group == PLACES and ro:
            lists = ""
            for key in ("/ghidul-incepatorului/", "/recomandate/"):
                page = pages[key]
                links = "".join(link(k, posts[k]["title"]) for k in page["links"])
                lists += f'<section>{link(key, page["title"], "subhead")}{links}</section>'
            el += f'''<button class="expand" aria-label="Ghiduri și recomandări" aria-expanded="false"
                    aria-controls="subnav"><span></span></button><div id="subnav" hidden>{lists}</div>'''
        menu.append(f'<div class="nav-item">{el}</div>')
    switch = alternate or HOME[other]
    return f'''<header class="top"><div class="frame bar">
      <a href="{home}" class="brand"><img src="/static/logo_eliza.png" alt="Eliza Olarean" width="290" height="63"></a>
      <button class="toggle" aria-controls="nav" aria-expanded="false" aria-label="{"Meniu" if ro else "Menu"}"><i></i></button>
      <nav id="nav">{"".join(menu)}
        <a class="glass" href="{ARCHIVE[lang]}" aria-label="{"Caută" if ro else "Search"}"></a>
        <a class="switch" lang="{other}" hreflang="{other}" href="{switch}"
          title="{"English" if ro else "Română"}">{other.upper()}</a>
      </nav></div></header>'''


def footer(lang):
    ro = lang == "ro"
    return f'''<footer><div class="frame footer">
      <div><h2>{"Despre elizaolarean.com" if ro else "About me"}</h2>
      <p>{esc(pages[HOME[lang]]["footer"])}</p>
      {link(ABOUT[lang], "Mai mult" if ro else "More about me", "pill")}</div>
      <div><h2>{"Arhivă" if ro else "Archive"}</h2>
      {link(ARCHIVE[lang], "Toate articolele" if ro else "All posts")}
      {link(PLACES[lang], pages[PLACES[lang]]["title"])}
      {link(GALLERY[lang], pages[GALLERY[lang]]["title"].capitalize())}
      {link(CONTACT[lang], "Contact")}</div>
      </div><div class="credits">Eliza Olarean &nbsp; · &nbsp; 2016–2018 &nbsp; · &nbsp;
      {"Arhivă restaurată" if ro else "Restored archive"}</div></footer>'''


def write_page(output, key, markup):
    """Resolve every internal link relative to this directory, at either mount point."""
    dest = output / key.strip("/")
    dest.mkdir(parents=True, exist_ok=True)
    root = "../" * len(dest.relative_to(output).parts) or "./"
    markup = re.sub(r'( (?:href|src|action)="|content="0;url=)/(?!/)',
                    lambda m: m[1] + root, markup)
    markup = re.sub(r"[ \t]+(?=\n)", "", markup)
    (dest / "index.html").write_text(markup, encoding="utf8")


def render(output, path, lang, title, body, alternate=None):
    for group in NAV + [ARCHIVE]:
        if path == group[lang]:
            alternate = group[language(lang)]
    if alternate is None:
        alternate = posts.get(path, {}).get("translation")
    alt = f'<link rel="alternate" hreflang="{language(lang)}" href="{alternate}">' if alternate else ""
    suffix = "" if path in HOME.values() else " – ElizaOlarean.com"
    intro = GIFT_ENABLED and path in HOME.values()
    gift_css = '<link rel="stylesheet" href="/static/gift.css">' if intro else ""
    gift_script = '<script src="/static/gift.js"></script>' if intro else ""
    document = f'''<!doctype html>
<html lang="{lang}"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow"><meta name="referrer" content="no-referrer">
<title>{esc(title + suffix)}</title>{alt}
<link rel="icon" href="/static/cropped-bg_eliza_logo-1.jpg">
<link rel="stylesheet" href="/static/style.css"><script src="/static/blog.js" defer></script>
{gift_css}</head><body>{gift_script}
<a href="#main" class="skip">{"Conținut" if lang=="ro" else "Skip to content"}</a>
{navigation(lang, path, alternate)}
<main id="main">{body}</main>{footer(lang)}
</body></html>'''
    write_page(output, path, document)


def search(lang):
    ro = lang == "ro"
    label = "Caută un articol sau o destinație" if ro else "Search posts or destinations"
    return f'''<form role="search" action="{ARCHIVE[lang]}">
        <input type="search" name="q" aria-label="{label}" placeholder="{label}">
        <button aria-label="{"Caută" if ro else "Search"}"><span class="glass"></span></button>
        </form>'''


def card(key, featured=False, searchable=False):
    p = posts[key]
    ro = p["lang"] == "ro"
    flags = '<span class="tag">' + ("Fragment" if ro else "Excerpt") + '</span>' if p.get("partial") else ""
    text = p.get("excerpt", "").replace("[...]", "…")
    if not text:
        text = unescape(re.sub("<[^>]*>", "", p.get("body", ""))).strip()
        if len(text) > 150:
            text = text[:150].rsplit(" ", 1)[0] + "…"
    desc = "" if featured else f'<p>{esc(text)}</p>'
    extra = ""
    if searchable:
        words = unescape(re.sub("<[^>]*>", " ", p.get("body", "")))
        extra = f' data-words="{esc(words)}" data-year="{p["date"][:4]}"'
    return f'''<a class="{"feature" if featured else "card"}" href="{key}"{extra}>
        {photo(p, featured)}<div><div class="meta"><span class="pill">{esc(p["category"])}</span>
        {stamp(p)}{flags}</div><h3>{esc(p["title"])}</h3>{desc}</div></a>'''


def grid(keys):
    return '<div class="grid">' + "".join(card(k) for k in dict.fromkeys(keys)) + '</div>'


def atlas(lang):
    dest = PLACES[lang]
    def region(match):
        code = match[1]
        title = esc(visited[code]["name"])
        return (f'<a href="{dest}#{code}" aria-label="{title}" data-code="{code}" '
                f'fill="{visited[code]["color"]}"><title>{title}</title>')
    svg = re.sub('<a data-code="([A-Z]+)" fill="[^"]+">', region, world)
    return f'''<div class="atlas"><h2 class="title">{link(dest, "Locuri vizitate" if lang=="ro" else "Where I Have Been")}</h2>
       {svg}<output aria-live="polite"></output>
       {link(dest+"#lista", "Vezi toate destinațiile" if lang=="ro" else "See all destinations", "textlink")}</div>'''


def homepage(lang):
    info = pages[HOME[lang]]
    ro = lang == "ro"
    keys = pages["/"]["featured"] if ro else [
        "/2018/01/10/first-time-in-mauritius/", "/2017/12/14/beagle-channel-and-cape-horn-in-pictures/",
        "/2017/10/12/part2californianevadaarizona/"]
    return f'''<div class="collage"></div>
      <div class="welcome"><h1>FORGET TOMORROW, START TRAVELING NOW</h1>
      {search(lang)}</div>
      <div class="frame"><div class="features">{"".join(card(k, True) for k in keys)}</div>
      {atlas(lang)}
      <h2 class="title">{"Articole populare" if ro else "Popular posts"}</h2>
      {grid(info["popular"])}
      <h2 class="title">{"Articole recomandate" if ro else "Featured Posts"}</h2>
      {grid(info["recommended"])}
      <div class="more">{link(ARCHIVE[lang], "Mai mult" if ro else "All posts", "pill")}</div></div>'''


def banner(title, extra="", picture=""):
    return f'<div class="banner{"" if picture else " plain"}">{picture}<div class="frame"><h1>{esc(title)}</h1>{extra}</div></div>'


def archive(lang):
    ro = lang == "ro"
    title = "Toate articolele" if ro else "All posts"
    rows = "".join(card(k, searchable=True) for k, p in posts.items() if p["lang"] == lang)
    vintage = link("/2017/about-me/", "Despre mine · 2017") if ro else link("/south-america/", "South America · 2017")
    directory = "".join(link(k, c["title"]) for k, c in sorted(categories.items(), key=lambda e: e[1]["title"])
                        if c["lang"] == lang)
    return title, banner(title) + f'''<div class="frame archive">{search(lang)}
        <div class="filters"><label>{"Anul" if ro else "Year"}
        <select><option value="">{"Toți anii" if ro else "All years"}</option>
        <option>2018</option><option>2017</option>{"<option>2016</option>" if not ro else ""}</select></label>
        <output aria-live="polite"></output></div><div class="grid">{rows}</div>
        <details><summary>{"Categorii și pagini vechi" if ro else "Categories and early pages"}</summary>
        <div class="directory">{vintage}{directory}</div></details></div>'''


def destinations(lang):
    ro = lang == "ro"
    info = pages[PLACES[lang]]
    # These codes follow the two ordered 50-tile destination lists.
    codes = ("IN US KY DK GR JP MU PR RU ES ES VI YE IT AQ CL EG HN JO MX QA SC LK MV AE "
             "HK BR VG CN FK HU MG PL RE SG TW TR GB AR CA CY FR JM MA PT RO SK TH TC UY").split()
    tiles = {code: {"name": v["name"]} for code, v in visited.items()}
    for code, tile in zip(codes, info["places"], strict=True):
        if tile["name"] == "Spain" and code == "ES" and ro:
            continue
        tiles[code] = tile
    output = []
    for code, tile in sorted(tiles.items(), key=lambda a: a[1]["name"]):
        cat = COUNTRIES.get(code, ("", ""))[int(not ro)]
        url = "/" + cat + "/"
        name = tile["name"]
        label = link(url, name) if url in categories else esc(name)
        desc = f'<p>{esc(tile["note"])}</p>' if tile.get("note") else ""
        output.append(f'<li id="{code}">{label}{desc}</li>')
    return banner(info["title"]) + f'''<div class="frame">{atlas(lang)}
        <ul class="places" id="lista">{"".join(output)}</ul></div>'''


def source_label(p):
    label = "Captura originală" if p["lang"] == "ro" else "Archive source"
    return f'<a class="source" href="{esc(p["source"])}" rel="noreferrer">{label} ↗</a>'


def story_html(key, p):
    ro = p["lang"] == "ro"
    def inline(match):
        item = photos.get(unescape(match[1]))
        if not item:
            return ""
        return f'<img loading="lazy" src="/static/{quote(item["file"])}" alt="">'
    body = re.sub('<img data-photo="([^"]+)">', inline, p.get("body", ""))
    # Drop the obsolete verification parameter from the historic Bloglovin link.
    body = re.sub(r'(https://www[.]bloglovin[.]com/blog/[0-9]+/)[?]claim=[^"]*', r"\1", body)
    body = re.sub(r"(<(?:p|h2|h3)>)(?:\s*<br>)+", r"\1", body)
    body = re.sub(r'<(p|h2|h3|strong|em|b|i)>\s*</\1>', '', body)
    if p.get("partial"):
        notice = ("Din acest articol s-a păstrat doar fragmentul de mai jos." if ro else
                  "Only this excerpt of the original post survives in the archive.")
        return f'<aside>{notice}</aside><p>{esc(p["excerpt"])}</p>'
    if key in missing:
        msg = ("Unele imagini sau înregistrări lipsesc din arhivă." if ro else
               "Some images or videos are missing from the archive.")
        body = f'<aside>{msg}</aside>' + body
    return body


def article(key, p):
    lang = p["lang"]
    ro = lang == "ro"
    cat = next((u for u, c in categories.items() if key in c["links"] and c["title"] == p["category"]), None)
    badge = link(cat, p["category"], "pill") if cat else f'<span class="pill">{esc(p["category"])}</span>'
    meta = f'<div class="meta">{badge} Eliza Olarean &nbsp;–&nbsp; {stamp(p)}</div>'
    hero = banner(p["title"], meta, photo(p, True)).replace("banner plain", "banner no-photo")
    siblings = [k for k, other in posts.items() if other["lang"] == lang]
    i = siblings.index(key)
    prev = link(siblings[i + 1], "← " + posts[siblings[i + 1]]["title"]) if i + 1 < len(siblings) else ""
    nxt = link(siblings[i - 1], posts[siblings[i - 1]]["title"] + " →") if i > 0 else ""
    return hero + f'''<article class="story">{story_html(key, p)}
        <div class="sources">{source_label(p)}{link(ARCHIVE[lang], "Toate articolele" if ro else "All posts")}</div>
        <nav class="neighbors"><div>{prev}</div><div>{nxt}</div></nav></article>'''


def page(key, p):
    lang = p["lang"]
    ro = lang == "ro"
    if key in HOME.values():
        return homepage(lang)
    if key in PLACES.values():
        return destinations(lang)
    hero = banner(p["title"])
    if key in CONTACT.values():
        labels = ["Pinterest", "Twitter", "Instagram"]
        accounts = "".join(f"<li>{name} &nbsp; {esc(handle)}</li>" for name, handle in zip(labels, p["handles"]))
        note = ("Formularul de contact nu este activ în această arhivă." if ro else
                "The original contact form is inactive in this archive.")
        return hero + f'''<section class="story"><h2>{esc(p["heading"])}</h2><ul>{accounts}</ul>
            <p>{esc(p["message"])}</p><aside>{note}</aside>{source_label(p)}</section>'''
    if key in GALLERY.values():
        note = ("Galerie refăcută din imaginile păstrate ale articolelor. Galeria originală nu s-a păstrat." if ro else
                "This selection uses surviving article images. The original gallery was unavailable.")
        keys = [k for k, d in posts.items() if d["lang"] == lang and cover(d)]
        return hero + f'<div class="frame"><p class="note">{note}</p><div class="gallery">' + "".join(
            card(k, True) for k in keys) + '</div></div>'
    if "links" in p:
        links = list(dict.fromkeys(p["links"] + categories.get(key, {}).get("links", [])))
        return hero + '<div class="frame listing">' + grid(links) + '</div>'
    other = ""
    if key == "/about-me/":
        other = link("/2017/about-me/", "Despre mine · 2017")
    if key.startswith("/south-america/"):
        other = link("/south-america/", "South America")
    return hero + f'''<article class="story">{story_html(key, p)}
        <div class="sources">{source_label(p)}{other}</div></article>'''


def site_assets():
    return {item["file"] for item in photos.values()} | {
        "blog.js", "style.css", "playfair.ttf", "raleway.ttf", "raleway-semibold.ttf",
        "OFL-playfairdisplay.txt", "OFL-raleway.txt",
        "gift.js", "gift.css", "gift-box.webp", "gift-lid.webp",
    }


def build(pages_mode=False):
    output = PAGES_OUT if pages_mode else OUT
    (output / "static").mkdir(exist_ok=True, parents=True)
    for filename in site_assets():
        src = ROOT / "static" / filename
        if src.is_symlink() or src.parent != ROOT / "static":
            raise ValueError(f"Invalid public asset {filename}")
        shutil.copyfile(src, output / "static" / filename)
    if pages_mode:
        (output / ".nojekyll").write_bytes(b"")
    for lang in HOME:
        title, body = archive(lang)
        render(output, ARCHIVE[lang], lang, title, body)
    for key, p in pages.items():
        render(output, key, p["lang"], p["title"], page(key, p))
    for key, p in posts.items():
        render(output, key, p["lang"], p["title"], article(key, p))
    for key, c in categories.items():
        if key in pages:
            continue
        body = banner(c["title"]) + '<div class="frame listing">' + grid(c["links"]) + '</div>'
        render(output, key, c["lang"], c["title"], body)
    old = "".join(link(k, p["title"]) for k, p in pages.items() if k.startswith("/south-america/"))
    render(output, "/south-america/", "en", "South America", banner("South America") + f'<div class="story old">{old}</div>')
    for alias, target in ALIASES.items():
        write_page(output, alias,
            f'<!doctype html><meta charset="utf-8"><meta http-equiv="refresh" content="0;url={target}">'
            f'<title>Eliza Olarean</title>{link(target, "Eliza Olarean →")}')
    print(f'Built {len(list(output.rglob("index.html")))} pages in {output}', flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--serve", action="store_true", help="Serve the site on localhost after building")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--pages", action="store_true", help="Build for the GitHub Pages project URL")
    args = parser.parse_args()
    build(args.pages)
    root = PAGES_ROOT if args.pages else OUT
    prefix = f"/{PROJECT}" if args.pages else ""
    if args.serve:
        with ThreadingHTTPServer(("127.0.0.1", args.port),
                                 partial(SimpleHTTPRequestHandler, directory=str(root))) as server:
            print(f"Open http://127.0.0.1:{args.port}{prefix}/", flush=True)
            try:
                server.serve_forever()
            except KeyboardInterrupt:
                pass
