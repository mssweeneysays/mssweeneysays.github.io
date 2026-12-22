#!/usr/bin/env python3
"""Build the Ms Sweeney Decoded site.

  schools/<slug>.json  ->  <slug>/index.html + <slug>/og.png   (one cheat sheet per school)
  all live schools     ->  index.html + og.png                  (the library)
  icon                 ->  favicon.svg, favicon-32.png, apple-touch-icon.png

Add a school: copy schools/unc.json to schools/<slug>.json, change the content, run
  python3 build.py
A school with "status": "draft" gets the review banner, "draft for Amanda" tags and
noindex, and stays off the library. Flip it to "live" once Amanda signs off.
  python3 build.py --preview   also lists draft schools in the library (for review only).

Guides (not schools) live in guides/<slug>.json and name their own template, e.g.
  guides/piq.json  ->  piq/index.html + piq/og.png   (templates/piq.html)
Same draft/live rule. Blanks in a guide's card "frame" are written {like this}.

Needs: jinja2 and playwright (python). Images render with Chromium.
"""
import json, re, sys, time, pathlib
from jinja2 import Environment, FileSystemLoader, StrictUndefined

ROOT = pathlib.Path(__file__).resolve().parent
BASE = "https://mssweeneysays.github.io/"
PREVIEW = "--preview" in sys.argv
BUILD = time.strftime("%Y%m%d%H%M")

SHARE_ICON = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" '
              'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
              '<path d="M12 3v12"/><path d="M7 8l5-5 5 5"/><path d="M5 13v6a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-6"/></svg>')

ICON_SVG = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
            '<rect width="64" height="64" rx="14" fill="#2D6BFF"/>'
            '<path d="M10 40 L54 28" stroke="#FFD43B" stroke-width="14" stroke-linecap="round"/>'
            '<path d="M18 33 L28 43 L47 20" fill="none" stroke="#06251C" stroke-width="7" '
            'stroke-linecap="round" stroke-linejoin="round"/></svg>')

REQUIRED = ["slug", "status", "name", "short", "updated", "preview", "library", "hero", "deadline",
            "chances", "ladder", "numbers", "dates", "money", "take", "offer", "notes", "footer_source"]

env = Environment(loader=FileSystemLoader(ROOT / "templates"), undefined=StrictUndefined,
                  autoescape=True, trim_blocks=False, lstrip_blocks=False)
import datetime as _dt
env.filters["human_date"] = lambda d: (lambda x: x.strftime("%b ") + str(x.day) + x.strftime(", %Y"))(_dt.date.fromisoformat(str(d)))


def load_schools():
    schools = []
    for f in sorted((ROOT / "schools").glob("*.json")):
        s = json.loads(f.read_text())
        missing = [k for k in REQUIRED if k not in s]
        if missing:
            sys.exit(f"{f.name}: missing {', '.join(missing)}")
        if s["status"] not in ("draft", "live"):
            sys.exit(f"{f.name}: status must be draft or live")
        s.setdefault("self_check", None)
        s.setdefault("todo", None)
        schools.append(s)
    return schools


def frame_parts(frame, where):
    """'In {a group}, ...' -> [{'t': 'In '}, {'ph': 'a group', 'i': 0}, {'t': ', ...'}]"""
    parts, i = [], 0
    for k, chunk in enumerate(re.split(r"\{([^{}]+)\}", frame)):
        if k % 2:
            parts.append({"ph": chunk, "i": i}); i += 1
        elif chunk:
            # Punctuation right after a blank stays in the draft but isn't shown on its own line
            m = re.match(r"^([\s,.;:!?]*)(.*)$", chunk, re.S) if parts else None
            lead, rest = (m.group(1), m.group(2)) if m else ("", chunk)
            parts.append({"t": chunk, "lead": lead, "rest": rest})
    if not i or any("{" in p.get("t", "") or "}" in p.get("t", "") for p in parts):
        sys.exit(f"{where}: check the {{blanks}} in the frame")
    return parts


def load_guides():
    guides = []
    for f in sorted((ROOT / "guides").glob("*.json")) if (ROOT / "guides").exists() else []:
        g = json.loads(f.read_text())
        if g.get("status") not in ("draft", "live"):
            sys.exit(f"{f.name}: status must be draft or live")
        for c in g.get("cards", []):
            c["parts"] = frame_parts(c["frame"], f"{f.name} card {c['n']}")
            c["blanks"] = [p for p in c["parts"] if "ph" in p]
            if len(c["example"]["fills"]) != len(c["blanks"]):
                sys.exit(f"{f.name} card {c['n']}: {len(c['blanks'])} blanks but "
                         f"{len(c['example']['fills'])} example fills")
        guides.append(g)
    return guides


def page_data(s):
    """Only what the browser script needs."""
    return json.dumps({
        "slug": s["slug"],
        "deadline": s["deadline"]["date"],
        "grids": [{"filled": g["filled"], "color": g["color"]} for g in s["chances"]["grids"]],
        "gpa": s["numbers"]["gpa"],
        "todo_done": (s["todo"] or {}).get("done", ""),
        "check_done": (s["self_check"] or {}).get("all_done", ""),
        "notes": s["notes"],
    }, ensure_ascii=False).replace("</", "<\\/")


def render_images(jobs):
    """jobs: list of (html, out_path). Rendered from templates/ so relative asset paths resolve."""
    from playwright.sync_api import sync_playwright
    tmp = ROOT / "templates" / "_render.html"
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1200, "height": 630}, device_scale_factor=1)
        for html, out, size in jobs:
            tmp.write_text(html)
            pg.set_viewport_size({"width": size[0], "height": size[1]})
            pg.goto(tmp.as_uri())
            pg.wait_for_load_state("networkidle")
            pg.evaluate("document.fonts.ready")
            pg.screenshot(path=str(out), omit_background=False)
        b.close()
    tmp.unlink(missing_ok=True)


def home_faq(h):
    e = h["email"]
    return [
        {"q": "How fast do I get feedback?",
         "a": "Within 5 business days of when the Google Doc arrives, and often sooner. Need it faster? Express gets feedback on a finished draft back within 24 hours for $100 more, with 2 spots a day. Message me on Instagram to check one is open."},
        {"q": "Who books, me or my student?",
         "a": "A parent or guardian books and pays. Students: send this page to a parent."},
        {"q": "Do you rewrite or edit the essay?",
         "a": "No. It's feedback only. I explain each fix and show it with a made-up example, and your student writes the change in their own words."},
        {"q": "How do we share the essay?",
         "a": f"Share the Google Doc with {e} as a Commenter. At the top, add your student's first name, their top schools and their intended major."},
        {"q": "How do we keep a record that the essay is my student's own work?",
         "a": "Keep working in the original Google Doc, and don't delete it after you submit. Its version history shows every change your student made after my comments. A downloaded file or a copy of the Doc doesn't carry that history. The UC application verifies a random sample of applicants each December, and the Common App and every college require that essays be the student's own work."},
        {"q": "Do I need a PayPal account?",
         "a": "No. On PayPal's checkout page, choose Pay with Debit or Credit Card. PayPal emails your receipt."},
        {"q": "What's your refund policy?",
         "a": "Full refund before I start reading, or if I miss the 5 business days. No refund after the feedback is delivered."},
        {"q": "Can you guarantee my student gets in?",
         "a": "No, and no one honestly can. What I can do is show your student how a reader will see the essay, and what to fix first."},
        {"q": "What's the difference between feedback only and a College Plan?",
         "a": "Feedback only is for essays that are already written: $49 an essay, $19 a short answer, never more than $149 per college. I rank the 3 biggest fixes. It does not include college research or matching to your student. A College Plan ($249) starts before the writing: I research what the college wants most, match it to your student's own stories, tell them exactly what to write about, then give 1 full round of feedback on every essay."},
        {"q": "What if my student needs more than one essay read?",
         "a": "Pick each one above, or message me on Instagram and I'll suggest the right mix."},
    ]


def home_schema(h, faq):
    offers = h["tiers"] + [o for g in h["groups"] for o in g["items"]] + [
        {"name": "School essay feedback, per essay", "price": h["feedback"]["essay"]}, {"name": "School essay feedback, per short answer", "price": h["feedback"]["short"]}]
    data = {"@context": "https://schema.org", "@graph": [
        {"@type": "Person", "@id": BASE + "#amanda", "name": "Amanda Sweeney", "alternateName": "Ms Sweeney",
         "jobTitle": "College essay coach; former UChicago admissions reader and AP English teacher",
         "image": BASE + "assets/amanda.jpg", "email": "mailto:" + h["email"], "url": BASE,
         "sameAs": ["https://www.instagram.com/mssweeneysays/", "https://www.tiktok.com/@mssweeneysays",
                    "https://www.youtube.com/channel/UCTzqjrx59KTrswPyQrg0cYw", "https://www.facebook.com/1438973769293559"]},
        {"@type": "ProfessionalService", "@id": BASE + "#service", "name": "Ms Sweeney Says", "url": BASE,
         "founder": {"@id": BASE + "#amanda"},
         "description": "Written feedback on Common App, supplement and scholarship essays. Feedback only; essays are never rewritten.",
         "hasOfferCatalog": {"@type": "OfferCatalog", "name": "Essay reads", "itemListElement": [
             {"@type": "Offer", "name": o["name"], "price": str(o["price"]), "priceCurrency": "USD"} for o in offers]}},
        {"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q["q"], "acceptedAnswer": {"@type": "Answer", "text": q["a"]}} for q in faq]},
    ]}
    return json.dumps(data, ensure_ascii=False).replace("</", "<\\/")


def main():
    schools = load_schools()
    sheet, library, og = env.get_template("sheet.html"), env.get_template("library.html"), env.get_template("og.html")
    images = []

    for s in schools:
        out = ROOT / s["slug"]
        out.mkdir(exist_ok=True)
        url = f"{BASE}{s['slug']}/"
        (out / "index.html").write_text(sheet.render(
            s=s, draft=s["status"] == "draft", url=url, build=BUILD,
            share_icon=SHARE_ICON, js_data=page_data(s)))
        name = s["name"]
        images.append((og.render(
            title=f'<span class="hl">{name}</span>',
            title_size=88 if len(name) <= 16 else 70,
            sub="Your one-page application check", note=s["preview"]["image_line"],
            chip=s["library"]["deadline_text"]), out / "og.png", (1200, 630)))
        print(f"  {s['slug']}/  ({s['status']})")

    guides = load_guides()
    for g in guides:
        out = ROOT / g["slug"]
        out.mkdir(exist_ok=True)
        url = f"{BASE}{g['slug']}/"
        js = json.dumps({"slug": g["slug"], "deadline": g["deadline"]["date"], "grids": [], "gpa": None,
                         "todo_done": "", "check_done": g["self_check"]["all_done"], "notes": g["notes"]},
                        ensure_ascii=False).replace("</", "<\\/")
        (out / "index.html").write_text(env.get_template(g["template"]).render(
            g=g, draft=g["status"] == "draft", url=url, build=BUILD, share_icon=SHARE_ICON, js_data=js))
        images.append((og.render(title=f'<span class="hl">{g["name"]}</span>', title_size=88,
                                 sub=g["preview"]["title"].split(", ", 1)[-1].capitalize(),
                                 note=g["preview"]["image_line"], chip=g["library"]["deadline_text"]),
                       out / "og.png", (1200, 630)))
        print(f"  {g['slug']}/  ({g['status']}, guide)")

    listed = [s for s in schools if s["status"] == "live" or PREVIEW]
    listed.sort(key=lambda s: s["name"])
    desc = "One-page college cheat sheets from a former admissions reader: what each school says matters most, straight from its own Common Data Set."
    lib_dir = ROOT / "cheat-sheets"
    lib_dir.mkdir(exist_ok=True)
    (lib_dir / "index.html").write_text(library.render(
        schools=listed, guides=[g for g in guides if g["status"] == "live" or PREVIEW], url=BASE + "cheat-sheets/", build=BUILD, share_icon=SHARE_ICON, description=desc))
    images.append((og.render(title='Your school, <span class="hl">on one page</span>', title_size=76,
                             sub="College cheat sheets from a former admissions reader",
                             note="Straight from each school's own data", chip=""),
                   lib_dir / "og.png", (1200, 630)))

    # Home page: services, prices and about (data in site/home.json)
    home = json.loads((ROOT / "site" / "home.json").read_text())
    faq = home_faq(home)
    (ROOT / "index.html").write_text(env.get_template("home.html").render(
        home=home, faq=faq, url=BASE, build=BUILD, schema=home_schema(home, faq)))
    images.append((og.render(title='Essay feedback from a <span class="hl">former admissions reader</span>', title_size=70,
                             sub="Common App, supplement and scholarship essay reads",
                             note="Feedback only. Every word stays your student's.", chip=""),
                   ROOT / "og.png", (1200, 630)))
    # "You're booked!" page: where every PayPal checkout link returns after payment (noindex, no own og image)
    (ROOT / "booked").mkdir(exist_ok=True)
    (ROOT / "booked" / "index.html").write_text(env.get_template("booked.html").render(
        home=home, url=BASE + "booked/", base=BASE, build=BUILD))
    print("  booked/")
    print(f"  library: {len(listed)} school(s){' (preview: drafts included)' if PREVIEW else ''}")

    (ROOT / "favicon.svg").write_text(ICON_SVG)
    def icon_html(svg):
        return f'<html><body style="margin:0">{svg.replace("<svg ", "<svg width=100% height=100% style=display:block ")}</body></html>'
    # iPhone rounds the corners itself, so the touch icon is full-bleed
    images += [(icon_html(ICON_SVG.replace('rx="14"', 'rx="0"')), ROOT / "apple-touch-icon.png", (180, 180)),
               (icon_html(ICON_SVG), ROOT / "favicon-32.png", (32, 32))]
    render_images(images)
    (ROOT / ".nojekyll").write_text("")
    write_sitemap()
    print("done")


def write_sitemap():
    """List every public page (skips /for/, /booked/ and noindex pages) in sitemap.xml."""
    import subprocess, datetime
    urls = []
    for f in sorted(ROOT.rglob("index.html")):
        rel = f.parent.relative_to(ROOT).as_posix()
        if rel.split("/")[0] in ("for", "booked", "templates", ".git"):
            continue
        if re.search(r'<meta name="robots"[^>]*noindex', f.read_text(errors="ignore")):
            continue
        d = subprocess.run(["git", "log", "-1", "--format=%cs", "--", str(f)], capture_output=True,
                           text=True, cwd=ROOT).stdout.strip() or datetime.date.today().isoformat()
        urls.append((BASE + ("" if rel == "." else rel + "/"), d))
    body = "".join(f"  <url><loc>{u}</loc><lastmod>{d}</lastmod></url>\n" for u, d in urls)
    (ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + body + "</urlset>\n")
    print(f"  sitemap: {len(urls)} public page(s)")


if __name__ == "__main__":
    main()
