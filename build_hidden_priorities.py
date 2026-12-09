#!/usr/bin/env python3
"""Build the Hidden Priorities, Unlocked pages (the $27 per-college research offer).

  hidden-priorities/index.html                      evergreen sales page (pick a college)
  hidden-priorities/<slug>/index.html               college sales page: free priority on top, evergreen below
  hidden-priorities/<slug>/unlocked-<key>/index.html  the paid page PayPal returns buyers to (noindex)

Add a college: research it with the hidden-priorities skill, add a dict to COLLEGES, make its
$27 PayPal link (return URL = its unlocked page, required note "Student's first name",
shipping OFF), paste the link into "pay27", run  python3 build_hidden_priorities.py

Rules: every priority links to where the college said it. Made-up students only.
No politics, no rankings, admit rates or money troubles in essay advice. "I," not "we".
"""
import html, json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent
BASE = "https://mssweeneysays.github.io/"
PAY_249 = "https://www.paypal.com/ncp/payment/VQQDWBLYADDTL"   # Work with me, 1 to 5 colleges
PAY_99 = "https://www.paypal.com/ncp/payment/G2BSHYRRS49U6"    # Supplement read (Why Us Read)
EMAIL = "MsSweeneySays@gmail.com"
IG = "https://www.instagram.com/mssweeneysays/"
e = html.escape

COLLEGES = [
dict(
  slug="cornell", name="Cornell", key="f9546a7f", deadline="Jan 2",
  pay27="https://www.paypal.com/ncp/payment/PLB-FG8ACL82KWRZ",
  prompt_note=("Cornell asks for 1 essay, written for the college inside Cornell you're applying to "
               "(Engineering asks more than one short question). That college reads it against its own mission, "
               "not \"Cornell.\" So every priority below works best when you tie it to your college."),
  homework=("Open your college's own mission page and highlight the 3 words it repeats most. "
            "Those words tell you which priority below to lead with."),
  skip=["Quoting \"any person, any study.\" Every applicant does.",
        "The gorges, Ithaca's beauty, or the Big Red name.",
        "Naming a professor or program with no link to something you've done.",
        "Rankings, admit rates or anything about Cornell's money. Readers don't want to hear it.",
        "Reusing your Common App story. They read your whole file, so say something new."],
  priorities=[
    dict(title="Helping real communities with research", lenses="U (Up top) + N (News + money)",
      says=("Cornell is investing $30 million over 3 years in research with practical benefits for farmers, "
            "on top of a big new commitment to public engagement in its 2026 plan for the future."),
      sources=[("Cornell Provost: Future of American Agriculture Initiative", "https://www.provost.cornell.edu/initiatives/future-of-american-agriculture"),
               ("Cornell Chronicle: Future of the American University report (Sept 2026)", "https://news.cornell.edu/stories/2026/09/future-american-university-report-charts-bold-path-forward")],
      tells="Cornell wants students who use what they learn to help real people.",
      one="I already use what I learn to help real people, and I want to do it bigger at Cornell.",
      fit="you can name a person or group you helped, and what changed for them.",
      extra="Agriculture and Life Sciences, Human Ecology, ILR, and Engineering.",
      skipif="your only link is \"I care about my community.\"",
      act_look="anything where you solved a real problem for a real person: volunteering, a job, a club project, caring for family.",
      act_yes=["Tutored 4 kids at the library every Saturday, 2 years", "Fixed the Wi-Fi and phones for 3 older neighbors"],
      act_no="\"Member, Key Club\" alone. A title isn't a match unless you can say who you helped and what changed.",
      ess_look="a moment you noticed someone near you had a problem, and you asked questions, tested something or tried to fix it.",
      bulbs=["Who did you help this year, even once?", "When did you look something up because someone you know needed an answer?",
             "What problem in your town or school bugs you every time you see it?"],
      moment=("The summer I tested soil on Grandma's farm, the corn on the east side came up yellow.", "I've always been passionate about helping my community."),
      proof=("I tested 40 soil samples over 2 summers and found the yellow side was low on nitrogen. Grandma changed her fertilizer.", "I worked really hard and learned a lot."),
      there=("At Cornell, I'll join research that helps farmers because I care about farms like Grandma's. I want to take it further: help a whole county, not just one field.",
             "Cornell has amazing opportunities that will help me grow.")),
    dict(title="Human-centered AI in every field", lenses="U (Up top) + L (Language it repeats)",
      says=("Cornell named a new vice provost for AI strategy in January 2026, and its 2026 plan for the future "
            "centers human-centered learning that builds sound judgment."),
      sources=[("Cornell Chronicle: vice provost for AI strategy (Jan 2026)", "https://www.news.cornell.edu/stories/2026/01/thorsten-joachims-named-vice-provost-ai-strategy"),
               ("Cornell Chronicle: Future of the American University report (Sept 2026)", "https://news.cornell.edu/stories/2026/09/future-american-university-report-charts-bold-path-forward")],
      tells="Cornell wants AI used in every major, with people's judgment in charge, not the tool's.",
      one="I use new tools, but I think hard about how they help or hurt people.",
      fit="you used a tool (AI, an app, code, a spreadsheet) and noticed what it got right or wrong for people.",
      extra="Engineering, Computing and Information Science, and any major where you'd use data.",
      skipif="your only link is \"I'm interested in AI.\"",
      act_look="coding, robotics, research, a job or club where you used tech, or any project where a tool helped, failed or left someone out.",
      act_yes=["Used a chatbot to quiz myself for AP Bio, then caught 3 wrong answers", "Built spreadsheets so my mom's bakery stopped running out of flour"],
      act_no="\"Interested in AI.\" Interest isn't proof. You need a time you used it or questioned it.",
      ess_look="a time you questioned a tool, a rule or a shortcut, or saw tech help or confuse someone you love.",
      bulbs=["When did an app or AI get something wrong, and you noticed?", "Who in your life gets confused or left out by new tech?",
             "In the major you want, how could AI help people, or hurt them?"],
      moment=("In AP Bio, I asked a chatbot to quiz me, and 3 of its answers didn't match my textbook.", "I'm fascinated by artificial intelligence."),
      proof=("I checked 50 of its answers, found 9 wrong, and made a fact-check guide my study group of 6 still uses.", "I learned a lot about technology."),
      there=("At Cornell, I'll take a class in my college that uses AI because I care that tools get things right for the people using them. I want to take it further: build tools people can trust.",
             "Cornell is a leader in AI.")),
    dict(title="Talking across differences", lenses="U (Up top) + C (Campus + community)",
      says="Cornell's 2026 plan for the future commits it to rigorous deliberation and engaged discourse: real debate, done well.",
      sources=[("Cornell Chronicle: Future of the American University report (Sept 2026)", "https://news.cornell.edu/stories/2026/09/future-american-university-report-charts-bold-path-forward")],
      tells="Cornell wants students who can disagree with someone and still work with them.",
      one="I can disagree with someone and still build something together.",
      fit="you can name a real disagreement you worked through with someone.",
      extra="ILR, Public Policy, Arts and Sciences, and any team leader.",
      skipif="your only link is \"I get along with everyone.\"",
      act_look="team captain, debate, Model UN, group projects, a job with customers, translating for family.",
      act_yes=["Co-captain who rebuilt the robotics team with someone I argue with", "Translated at my brother's parent-teacher meetings since 8th grade"],
      act_no="\"I get along with everyone.\" Getting along isn't the same as working through a real disagreement.",
      ess_look="a time you changed your mind, or stood between 2 people or 2 groups and helped them understand each other.",
      bulbs=["Who do you argue with but still respect?", "When did you change your mind about something, even a little?", "When were you the bridge between 2 people?"],
      moment=("My co-captain and I argued for a week about whether to rebuild our robot or fix it.", "I'm very open-minded."),
      proof=("We split the team into 2 groups, tested both ideas in 3 days, and used the best parts of each. We placed 2nd of 24 teams.", "I always listen to everyone."),
      there=("At Cornell, I'll join a project team where people disagree about how to build things, because I care about getting it right together. I want to take it further: lead teams that solve problems no one person could.",
             "Cornell's diverse community will expose me to new ideas.")),
    dict(title="A strongly connected community", lenses="U (Up top) + C (Campus + community)",
      says="A strongly connected community is one of the 5 commitments in Cornell's 2026 plan for the future.",
      sources=[("Cornell Chronicle: Future of the American University report (Sept 2026)", "https://news.cornell.edu/stories/2026/09/future-american-university-report-charts-bold-path-forward")],
      tells="Cornell wants students who build community, not just join it.",
      one="I make the groups I'm in stronger, and I'll do that at Cornell.",
      fit="you started, grew or held together a group, even a small one.",
      extra="every college. It's a great second priority next to one of the first 3.",
      skipif="your only link is a long list of clubs you're a member of.",
      act_look="anything you started or grew: a club, a group chat that turned into something, a team tradition, a family or church role.",
      act_yes=["Started a lunch study group that grew from 3 to 15 people", "Ran the team's carpool sheet so 9 players never missed practice"],
      act_no="\"Member of 6 clubs.\" Joining isn't building. You need a time you made a group better.",
      ess_look="a time you brought people together, welcomed someone new, or kept a group going when it was falling apart.",
      bulbs=["What group would fall apart a little if you left?", "Who did you welcome in when no one else did?", "What tradition did you start, even a small one?"],
      moment=("Freshman year, I ate lunch alone for 2 weeks and noticed 4 other people doing the same.", "I love being part of a community."),
      proof=("I started a lunch table for anyone new. It grew from 3 to 15 people, and 2 of them run it now.", "I'm a very social person."),
      there=("At Cornell, I'll start or join a group in my dorm that welcomes first-years, because I know what eating alone feels like. I want to take it further: make sure no one at Cornell eats alone their first week.",
             "I can't wait to be part of the Big Red community.")),
  ]),
]

NEXT_UP = ["Harvard", "Columbia", "UChicago", "Northwestern", "Penn", "Brown", "Syracuse", "USC", "Purdue", "Michigan"]

CSS = """
@font-face{font-family:"Manrope";font-weight:500;font-display:swap;src:url(/assets/fonts/manrope-latin-500-normal.woff2) format("woff2")}
@font-face{font-family:"Manrope";font-weight:700;font-display:swap;src:url(/assets/fonts/manrope-latin-700-normal.woff2) format("woff2")}
@font-face{font-family:"Manrope";font-weight:800;font-display:swap;src:url(/assets/fonts/manrope-latin-800-normal.woff2) format("woff2")}
@font-face{font-family:"Caveat";font-weight:700;font-display:swap;src:url(/assets/fonts/caveat-latin-700-normal.woff2) format("woff2")}
@font-face{font-family:"Ms Sweeney Hand";font-weight:400;font-display:swap;src:url(/assets/fonts/ms-sweeney-hand.woff2) format("woff2")}
:root{--bg:#F6F2E8;--paper:#FFFDF8;--ink:#06251C;--soft:#4A5D56;--cobalt:#2D6BFF;--yellow:#FFD43B;--jade:#28C97A;--green:#1E9E5E;--coral:#FF6B6B;--red:#B3261E;--line:#E3DCCB;color-scheme:light}
*{box-sizing:border-box;min-width:0}
html{scroll-behavior:smooth}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}*{transition:none!important}}
body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.55 Manrope,system-ui,sans-serif;overflow-x:clip;-webkit-text-size-adjust:100%}
.wrap{max-width:660px;margin:0 auto;padding:0 16px}
section{padding:36px 0;border-bottom:1px solid var(--line)}
h1{font-size:clamp(30px,7.4vw,44px);line-height:1.08;margin:6px 0 14px;font-weight:800;letter-spacing:-.01em}
h2{font-size:clamp(24px,5.6vw,32px);line-height:1.15;margin:0 0 14px;font-weight:800}
h3{font-size:20px;line-height:1.25;margin:0 0 8px}
p{margin:0 0 12px}
a{color:var(--cobalt)}
.kicker{font-size:13px;font-weight:800;letter-spacing:.08em;text-transform:uppercase;color:var(--cobalt);margin:0 0 6px}
.hand{font-family:"Ms Sweeney Hand",Caveat,cursive;font-size:30px;line-height:1.2;color:var(--cobalt)}
.hl{background:linear-gradient(transparent 55%,var(--yellow) 55%)}
.btn{display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;gap:2px;background:var(--cobalt);color:#fff;text-decoration:none;font-weight:800;font-size:18px;border-radius:14px;padding:15px 18px;margin:10px 0;border:2px solid var(--ink);box-shadow:3px 3px 0 var(--ink)}
.btn small{font-weight:600;font-size:13px;opacity:.9}
.btn.second{background:var(--jade);color:var(--ink)}
.btn.yellow{background:var(--yellow);color:var(--ink)}
.bio{display:flex;gap:14px;align-items:center;margin:18px 0 0}
.bio img{width:64px;height:64px;border-radius:50%;object-fit:cover;flex:none;border:3px solid var(--yellow)}
.photo{display:block;width:100%;height:auto;border-radius:16px;border:2px solid var(--ink);margin:14px 0 6px}
.photo.half{max-width:250px;margin-left:auto;margin-right:auto}
.cap{font-family:"Ms Sweeney Hand",Caveat,cursive;font-size:24px;color:var(--cobalt);text-align:center;margin:0 0 6px}
.tq{margin:14px 0;background:#fff;border:1px solid var(--line);border-top:5px solid var(--yellow);border-radius:18px;padding:18px}
.tq .who{display:flex;gap:12px;align-items:center}
.tq .av{display:inline-flex;align-items:center;justify-content:center;width:40px;height:40px;flex:none;border-radius:50%;color:var(--ink);font-size:15px;font-weight:800}
.tq .who div{font-size:14px;line-height:1.4}
.tq blockquote{margin:12px 0 8px;padding:12px 14px;border-radius:12px;background:#f0f1f4;color:#24252a;font-size:17px;line-height:1.55}
.tq figcaption{font-size:12px;color:#666}
.rec .tq{color:var(--ink)}
.btn.ghost{background:var(--paper);color:var(--ink)}
.btn:active{transform:translate(2px,2px);box-shadow:1px 1px 0 var(--ink)}
.card{background:var(--paper);border:1px solid var(--line);border-radius:16px;padding:18px;margin:12px 0}
.pain{background:#FFF1E8;border-radius:12px;padding:12px 14px;margin:8px 0;font-weight:600}
.fix{background:#FFF5F4;border:2px solid var(--coral);border-radius:12px;padding:12px 14px;margin:10px 0}
.fix b{color:var(--red)}
.list{padding-left:20px;margin:6px 0 12px}
.list li{margin:6px 0}
.lock{background:var(--paper);border:1px dashed #9BA8A2;border-radius:12px;padding:12px 14px;margin:8px 0;color:var(--soft);font-weight:700}
.lock span{filter:blur(4px);user-select:none}
.free{background:var(--paper);border:3px solid var(--ink);border-radius:18px;padding:18px;box-shadow:5px 5px 0 var(--yellow)}
.tag{display:inline-block;background:var(--yellow);border-radius:6px;padding:1px 8px;font-size:12px;font-weight:800;letter-spacing:.04em}
.letter{display:flex;gap:12px;align-items:flex-start;margin:10px 0}
.letter b.l{flex:none;width:40px;height:40px;border-radius:10px;background:var(--yellow);border:2px solid var(--ink);display:flex;align-items:center;justify-content:center;font-size:22px}
.rec{background:var(--ink);color:#fff;border-radius:18px;padding:20px;margin:14px 0}
.rec a.btn{background:var(--yellow);color:var(--ink);border-color:var(--yellow);box-shadow:none}
.rec .badge{display:inline-block;background:var(--yellow);color:var(--ink);font-size:12px;font-weight:800;border-radius:6px;padding:2px 8px;letter-spacing:.06em}
.rec ol{padding-left:20px}
.rec li{margin:6px 0}
table{width:100%;border-collapse:collapse;font-size:14px;margin:12px 0;background:var(--paper);border-radius:12px;overflow:hidden}
th,td{padding:8px 6px;border-bottom:1px solid var(--line);text-align:center}
th:first-child,td:first-child{text-align:left}
th.win,td.win{background:#FFF6D1;font-weight:800}
details{background:var(--paper);border:1px solid var(--line);border-radius:12px;padding:12px 14px;margin:8px 0}
summary{font-weight:800;cursor:pointer}
.venn{display:block;margin:6px auto;max-width:420px;width:100%}
.fine{font-size:14px;color:var(--soft)}
.copy{font:inherit;font-weight:800;font-size:15px;background:none;border:0;color:var(--cobalt);text-decoration:underline;cursor:pointer;padding:6px 0}
footer{padding:28px 0 48px;font-size:14px;color:var(--soft)}
/* paid page */
.banner{background:var(--jade);color:var(--ink);text-align:center;font-weight:800;padding:10px 12px;font-size:15px}
.pcard{background:var(--paper);border:2px solid var(--ink);border-radius:18px;padding:18px;margin:18px 0}
.pcard .src{font-size:14px}
.fitbox{background:#E5F7EC;border-radius:12px;padding:12px 14px;margin:10px 0;font-size:15px}
.step{border:2px solid var(--ink);border-radius:14px;padding:14px;margin:12px 0;background:#fff}
.step .n{display:inline-flex;width:30px;height:30px;border-radius:50%;background:var(--yellow);border:2px solid var(--ink);align-items:center;justify-content:center;font-weight:800;margin-right:8px}
.starter{background:#FFF3B0;border-radius:10px;padding:10px 12px;margin:8px 0;font-size:15px}
.good{color:var(--green)} .bad{color:var(--red)}
textarea,input[type=text]{width:100%;font:inherit;font-size:16px;border:2px solid #C9C2B2;border-radius:10px;padding:10px;background:#fff;color:var(--ink)}
textarea{min-height:76px;resize:vertical}
.row{display:grid;gap:12px;margin:16px 0}
@media(min-width:620px){.row{grid-template-columns:1fr 1.25fr}}
.left{background:#D3F4E3;border:2px solid var(--green);border-radius:14px;padding:14px}
.right{background:#DCE6FF;border:2px solid var(--cobalt);border-radius:14px;padding:14px;font-size:15px}
.bulb{background:#FFF3B0;border-radius:10px;padding:10px 12px;margin:8px 0}
.check{display:flex;gap:8px;align-items:flex-start;margin:6px 0;font-weight:700}
.check input{width:20px;height:20px;margin-top:3px;flex:none}
.toc a{display:block;margin:4px 0}
.cta{background:var(--paper);border:2px solid var(--ink);border-left:10px solid var(--jade);border-radius:16px;padding:16px 18px;margin:4px 0 8px}
.cta .k{font-size:12px;font-weight:800;letter-spacing:.08em;text-transform:uppercase;color:var(--green);margin:0 0 4px}
.cta h3{margin:0 0 6px}
.cta .btn{margin:12px 0 4px}
@media print{.banner,.btn,.copy,nav{display:none}}
"""

def head(title, desc, url, noindex=False):
    robots = '<meta name="robots" content="noindex, nofollow">\n' if noindex else ''
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
{robots}<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Ms Sweeney Says">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}og.png">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#2D6BFF">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="preload" href="/assets/fonts/manrope-latin-800-normal.woff2" as="font" type="font/woff2" crossorigin>
<style>{CSS}</style>
</head>
<body>
"""

VENN = """<svg class="venn" viewBox="0 0 520 300" role="img" aria-label="Two circles: who you are, and what this college wants most. The overlap, Hidden Priorities Unlocked, is your essay.">
<defs><clipPath id="cl"><circle cx="190" cy="150" r="135"/></clipPath></defs>
<circle cx="190" cy="150" r="135" fill="#DCE6FF"/><circle cx="330" cy="150" r="135" fill="#D3F4E3"/>
<circle cx="330" cy="150" r="135" fill="#FFD43B" clip-path="url(#cl)"/>
<circle cx="190" cy="150" r="135" fill="none" stroke="#2D6BFF" stroke-width="3"/><circle cx="330" cy="150" r="135" fill="none" stroke="#1E9E5E" stroke-width="3"/>
<g font-family="Manrope,system-ui,sans-serif" fill="#06251C" text-anchor="middle">
<text x="118" y="108" font-size="36">🎒</text>
<text x="118" y="146" font-size="20" font-weight="800">Who</text><text x="118" y="170" font-size="20" font-weight="800">you are</text>
<text x="118" y="196" font-size="15" font-weight="600">your story</text>
<text x="402" y="108" font-size="36">🏛️</text>
<text x="402" y="146" font-size="20" font-weight="800">What your</text><text x="402" y="170" font-size="20" font-weight="800">college</text>
<text x="402" y="196" font-size="15" font-weight="600">wants most</text>
<text x="260" y="104" font-size="32">🔑</text>
<text x="260" y="140" font-size="17" font-weight="800">Hidden</text><text x="260" y="161" font-size="17" font-weight="800">Priorities</text>
<text x="260" y="190" font-size="14" font-weight="700">= your essay</text>
</g></svg>"""

T = dict(
  jeannette=("JC", "#B9A7FF", "Jeannette C., parent of a first-year applicant", "Express application essay review",
    "As college applications deadline approached, Ms. Sweeney helped calm our nerves and provided much needed support. With our busy schedules it becomes difficult to sit and give our daughter feedback, but with the help of Ms. Sweeney the process became better."),
  azuree=("AM", "#B9A7FF", "Azuree M., mom of twin UC applicants", "UC PIQ review",
    "She was honest, quick, and pushed the girls to put back what only they would say. They redrafted 8 PIQs with her, and the difference is real. They sound like my twins now. 10/10."),
  nina2=("NF", "#FF6B6B", "Nina F., parent of a UC transfer", "Transfer student essay review",
    "I really liked that Ms Sweeney used the students words and never change their style. After my son received feedback, he was able to use that to further enhance his PIQs and we had a final review for polish and to make sure things were ready for submission."),
  yinka=("YA", "#28C97A", "Yinka A., parent of a first-year UC applicant", "First-year and scholarship essay review",
    "She provided very detailed feedback on the essay but also went above and beyond by providing additional information about the college, deadlines and other pertinent information that can be otherwise overlooked."),
  nina1=("NF", "#FF6B6B", "Nina F., parent of a UC transfer", "Transfer student essay review",
    "Most of the college counselors wanted to charge outrageous fees and I didn't feel comfortable with any of them. Ms Sweeney had a lot of reasonable options which were very direct and specific and manageable."),
)

def tq(k):
    ini, col, who, svc, text = T[k]
    return (f'<figure class="tq"><div class="who"><span class="av" style="background:{col}" aria-hidden="true">{ini}</span>'
            f'<div><b>{e(who)}</b><br>{e(svc)}</div></div><blockquote>{e(text)}</blockquote>'
            '<figcaption>From Instagram, shared with permission. Initials used for privacy.</figcaption></figure>')

BIO = ('<div class="bio"><img src="/assets/hp/amanda-headshot.jpg" alt="Ms Sweeney" width="64" height="64">'
       '<p style="margin:0;font-size:15px"><b>Researched by Ms Sweeney.</b> Former admissions reader at UChicago and AP English teacher. '
       'I read what colleges publish so you don\'t have to.</p></div>')

def parent_note_js(link):
    return ("<script>(function(){var b=document.querySelectorAll('[data-note]');b.forEach(function(x){x.addEventListener('click',function(){"
            f"var t='Can we get this for my supplement? It shows exactly what the college wants, so I stop guessing. $27: {link}';"
            "function done(){x.textContent='Copied. Paste it to your parent.'}"
            "if(navigator.clipboard){navigator.clipboard.writeText(t).then(done,function(){prompt('Copy this:',t)})}else{prompt('Copy this:',t)}})})})();</script>")

def evergreen_body(c=None):
    """Sections 2-10. c = college dict for a college page, None for the evergreen page."""
    if c:
        unlock_href, unlock_label = c["pay27"], f"Unlock all of {c['name']}'s priorities · $27"
        unlock_small = "Instant: you go straight to your page after you pay"
        unlock_attr = ' target="_blank" rel="noopener"'
    else:
        unlock_href, unlock_label, unlock_small, unlock_attr = "#colleges", "Unlock my college's priorities · $27", "Pick your college below", ""
    unlock = f'<a class="btn" href="{unlock_href}"{unlock_attr}><span>{unlock_label}</span><small>{unlock_small}</small></a>'
    work = f'<a class="btn second" href="{PAY_249}" target="_blank" rel="noopener"><span>Work with me · $249</span><small>Research + exactly what to write + my feedback</small></a>'
    out = []
    spine = "" if not c else ('<section><p class="kicker">Why this works</p><h2>Every college has hidden priorities.</h2>'
        '<p>Feel like every supplement has hidden expectations? You\'re right. Every college has hidden priorities: the kinds of students it wants more of this year. '
        'Your job is to show you\'re one of them, using only the parts of your story that fit.</p></section>')
    out.append(spine)
    out.append('<section><p class="kicker">Sound familiar? 😰</p>'
        '<div class="pain">😰 Every single supplement seems to have hidden expectations, beyond what it actually asks.</div>'
        '<div class="pain">😓 Every college sounds like the same school in a different font.</div>'
        '<div class="pain">😟 You\'ve rewritten it 6 times, and it still feels like it\'ll never be up to par.</div>'
        '<p class="hand" style="margin-top:14px">Let me be the reader, so you can be the parent.</p>' + tq("jeannette") + '</section>')
    out.append('<section><p class="kicker">The 3 usual fixes, and why they backfire</p>'
        '<div class="fix">❌ <b>"I\'ll reuse part of my Common App essay,"</b> or another college\'s Why Us with the name swapped.<br>'
        '<span class="fine">Readers see your whole application together, so a repeat wastes space. A swapped essay still sounds like it was written for somewhere else.</span></div>'
        '<div class="fix">❌ <b>"I\'ll read the college\'s website and name a few programs."</b><br>'
        '<span class="fine">Every applicant reads the same pages. Naming a program or professor with no link to your life is one of the most common Why Us mistakes.</span></div>'
        '<div class="fix">❌ <b>"I\'ll ask ChatGPT for a first draft."</b><br>'
        '<span class="fine">Cornell researchers compared 30,000 real application essays with AI ones and found the AI essays came out generic. '
        '<a href="https://news.cornell.edu/stories/2025/09/ai-can-write-your-college-essay-it-wont-sound-you" target="_blank" rel="noopener">The study</a></span></div></section>')
    out.append('<section><p class="kicker">The real job, in one picture</p>' + VENN +
        '<p>Only the yellow part goes in the essay. It shows the reader you\'re the student their class needs. Leave the rest out.</p></section>')
    when = "Right after you pay, you go straight to your page." if c else "Right after you pay, you go straight to your college's page."
    out.append('<section><p class="kicker">What you get for $27</p><h2>One college, unlocked.</h2>'
        f'<p>{when}</p><ul class="list">'
        '<li><b>Know exactly what your college wants.</b> Its hidden priorities in plain words, ranked. No more 9 open tabs.</li>'
        '<li><b>Proof it\'s real.</b> A link to where the college said each one, so you can trust it.</li>'
        '<li><b>See where you already fit.</b> Who each priority fits, with examples of what counts and what doesn\'t.</li>'
        '<li><b>Remember what you forgot you had.</b> Questions that help you find the moments and proof in your own life.</li>'
        '<li><b>Write your first 3 sentences tonight.</b> A step-by-step card for each priority: the moment, the proof, what you\'ll do there.</li>'
        '<li><b>Skip what everyone else writes.</b> The lines readers at this college have seen 100 times.</li></ul>'
        + tq("yinka") + unlock + '</section>')
    if not c:
        cards = "".join(f'<a class="btn ghost" href="/hidden-priorities/{x["slug"]}/"><span>{x["name"]} · ready now</span><small>Due {x["deadline"]} · see 1 priority free</small></a>' for x in COLLEGES)
        out.append(f'<section id="colleges"><p class="kicker">Pick your college</p><h2>Which college?</h2>{cards}'
            f'<p class="fine">Next up: {", ".join(NEXT_UP)}. Need a different college? '
            f'<a href="{IG}" target="_blank" rel="noopener">DM me on Instagram</a> or email <a href="mailto:{EMAIL}">{EMAIL}</a> with the college.</p></section>')
    else:
        p = c["priorities"][0]
        out.append(f'<section><p class="kicker">See one: {c["name"]}</p><div class="card"><b>{e(c["name"])} cares about: {e(p["title"].lower())}</b>'
            f'<p class="fine" style="margin:6px 0 0">Found: {e(p["says"])}</p></div>'
            '<div class="card" style="background:#FFF3B0;border:0"><b>A made-up student\'s line:</b> "When I tested soil on my grandma\'s farm, the corn on the east side came up yellow…"</div>'
            '<p>I read applications as an admissions reader at UChicago and taught AP English. This is the research I could feel in the Why essays I fought for.</p></section>')
    lenses = [("U", "Up top", "what leaders say"), ("N", "News + money", "what it announces and pays for"),
              ("L", "Language it repeats", "prompts, mission, required classes"), ("O", "Outcomes", "where grads go"),
              ("C", "Campus + community", "what students, parents and alumni see"), ("K", "Key numbers", "who it admits and how")]
    out.append('<section><p class="kicker">How I find them: the UNLOCK method</p><h2>Dozens of sources. 6 lenses. Your 3 to 5 priorities.</h2>'
        '<img class="photo half" src="/assets/hp/amanda-highlighting.jpg" alt="Ms Sweeney highlighting admissions criteria on a printout" width="640" height="828" loading="lazy">'
        '<p class="cap">Every line, highlighted. Every college.</p>'
        '<p>I read everything a college puts out, on its own site and across the internet, through 6 lenses:</p>'
        + "".join(f'<div class="letter"><b class="l">{a}</b><div><b>{b}:</b> {d}</div></div>' for a, b, d in lenses) +
        '<p>Then I bring only the most important, most useful priorities to the front, ranked, with the proof linked. '
        'A priority makes your page only if it shows up through at least 2 lenses, it\'s current this year, and you can actually write about it.</p></section>')
    out.append('<section id="options"><p class="kicker">After you unlock it</p><h2>Want it done right? Work with me.</h2>'
        '<div class="rec"><span class="badge">MY RECOMMENDATION</span><h3 style="margin:10px 0 4px;color:#fff;font-size:24px">Work with me · $249</h3>'
        '<p style="color:#fff">Writing now or already have a draft: this is the one.</p><ol>'
        '<li>I research your college\'s hidden priorities.</li>'
        '<li>I study your student: resume, Common App essay, activities list, brag sheet. Anything you have.</li>'
        '<li>I tell them exactly what to write: which moments from their life to use, and which to leave out.</li>'
        '<li>They write it in their own words. (Already have a draft? I tell you what to keep and what to swap.)</li>'
        '<li>I review every line in Google Doc comments: what to change, and what not to change.</li></ol>'
        f'<a class="btn" href="{PAY_249}" target="_blank" rel="noopener"><span>Work with me · $249</span><small>1 to 5 colleges in one checkout</small></a>'
        f'<p style="color:#fff;font-size:14px;margin:0">Bought the $27 unlock first? Email me when you book and I\'ll credit the $27 back.</p>'
        + tq("nina2") + tq("azuree") + '</div>'
        '<table><tr><th></th><th>Unlock<br>$27</th><th>Supplement read<br>$99</th><th class="win">Work with me<br>$249</th></tr>'
        '<tr><td>Your college\'s hidden priorities</td><td>✓</td><td>✕</td><td class="win">✓</td></tr>'
        '<tr><td>I study your student\'s whole file</td><td>✕</td><td>✕</td><td class="win">✓</td></tr>'
        '<tr><td>A plan for exactly what to write</td><td>✕</td><td>✕</td><td class="win">✓</td></tr>'
        '<tr><td>Feedback on the draft</td><td>✕</td><td>Top 3 fixes</td><td class="win">Every line</td></tr>'
        '<tr><td>What NOT to change</td><td>✕</td><td>✕</td><td class="win">✓</td></tr></table>'
        + tq("nina1") + '<p class="fine">Write it yourself: the fill-in page comes with your $27 unlock.</p>'
        f'<p class="fine"><b>Supplement read · $99:</b> already wrote it? I read every supplement for this college (up to 3 short responses), rank the 3 biggest fixes and mark it Ready to submit, Needs a fix or Needs a rethink. Reading only: no college research and no matching to your student\'s activities. <a href="{PAY_99}" target="_blank" rel="noopener">Book a Supplement read →</a></p></section>')
    any_college = (f"Each college gets its own research before it goes on sale. Ready now: {', '.join(x['name'] for x in COLLEGES)}. "
                   f"Next up: {', '.join(NEXT_UP)}. Need a different one? Email {EMAIL}.")
    faqs = [("Does it work for any college?", any_college),
            ("How fast does it come?", "Right away. After you pay, PayPal sends you straight to your college's page. Bookmark it. I also email you the link, and if you ever lose it, email me and I'll resend it."),
            ("Will you write the essay?", "No. The student writes it. I never do. With Work with me, I tell them exactly what to write about and review every line."),
            ("Can we use AI with it?", "Use it to check spelling, not to write. AI drafts come out generic, and generic is the opposite of what this page is for."),
            ("More than one college?", "Unlock each college on its own page. Or choose Work with me, which covers 1 to 5 colleges in one checkout."),
            ("Is this the same as your free cheat sheet?", "No. The free cheat sheet shows the basics. This is the full research: every priority, ranked and linked, with a step-by-step card for each one.")]
    out.append('<section><p class="kicker">Questions</p>' + "".join(f'<details><summary>{e(q)}</summary><p style="margin:8px 0 0">{e(a)}</p></details>' for q, a in faqs) + '</section>')
    out.append('<section><img class="photo" src="/assets/hp/amanda-writing.jpg" alt="Ms Sweeney writing notes outside" width="720" height="720" loading="lazy">'
        '<h2>Stop guessing what your college wants. Unlock it.</h2>' + unlock + work +
        '<button class="copy" data-note type="button">Student? Copy a note for your parents</button></section>')
    return "\n".join(out)

def footer():
    return (f'<footer><div class="wrap"><p>Ms Sweeney Says · Former UChicago admissions reader and AP English teacher · '
            f'<a href="{IG}" target="_blank" rel="noopener">@mssweeneysays</a> · <a href="mailto:{EMAIL}">{EMAIL}</a></p>'
            '<p>Not affiliated with any college. Every priority links to the college\'s own words. Made-up student examples.</p></div></footer>')

def evergreen():
    url = BASE + "hidden-priorities/"
    h = head("Hidden Priorities, Unlocked · Ms Sweeney Says",
             "Every college has hidden priorities. I find them for your college, ranked and linked, with a step-by-step page to start writing tonight. $27.", url)
    hero = ('<section><p class="kicker">Hidden Priorities, Unlocked · $27 per college</p>'
            '<h1>You have a supplement due. Your college wants something it <span class="hl">never says out loud.</span></h1>'
            '<p>A Why Us essay only works when it matches what that one college cares about most. Pick the college. I find what it cares about, so you write to it instead of guessing.</p>'
            '<p>Feel like every supplement has hidden expectations? You\'re right. Every college has hidden priorities: the kinds of students it wants more of this year. Your job is to show you\'re one of them, using only the parts of your story that fit.</p>'
            '<a class="btn" href="#colleges"><span>Unlock my college\'s priorities · $27</span><small>Pick your college below</small></a>'
            f'<a class="btn second" href="{PAY_249}" target="_blank" rel="noopener"><span>Work with me · $249</span><small>Research + exactly what to write + my feedback</small></a>'
            '<p class="fine"><a href="#options">Already have a draft? See your options ↓</a></p>' + BIO + '</section>')
    return h + '<main class="wrap">' + hero + evergreen_body(None) + '</main>' + footer() + parent_note_js(url) + "</body></html>\n"

def college_sales(c):
    url = f"{BASE}hidden-priorities/{c['slug']}/"
    n = len(c["priorities"]); p = c["priorities"][0]
    h = head(f"{c['name']}'s hidden priorities · Ms Sweeney Says",
             f"{c['name']} wants something it never says out loud. Here's 1 of its {n} hidden priorities free, with the proof. Unlock all {n} for $27.", url)
    srcs = " · ".join(f'<a href="{s}" target="_blank" rel="noopener">{e(t)} 🔗</a>' for t, s in p["sources"][:1])
    locks = "".join(f'<div class="lock">🔒 Priority {i+2} of {n}: <span>{e(q["title"])}</span></div>' for i, q in enumerate(c["priorities"][1:]))
    hero = (f'<section><p class="kicker">🎁 Your free {e(c["name"])} priority</p>'
            f'<h1>{e(c["name"])} wants something it <span class="hl">never says out loud.</span> Here\'s 1 of {n}.</h1>'
            f'<div class="free"><span class="tag">PRIORITY 1 OF {n}</span><h2 style="margin:10px 0 8px">{e(p["title"])}</h2>'
            f'<p><b>Where {e(c["name"])} says it:</b> {e(p["says"])}</p><p class="fine">{srcs}</p>'
            f'<p><b>What it tells you:</b> {e(p["tells"])}</p>'
            f'<p><b>Who fits:</b> you, if {e(p["fit"])} Extra strong for {e(p["extra"])}</p>'
            f'<div class="starter"><b>Try it tonight:</b> "When I ___, I noticed ___. So I ___. At {e(c["name"])}, I\'ll ___."</div></div>'
            f'<p style="margin-top:16px"><b>That\'s 1 of {n}.</b> Your full {e(c["name"])} research has the other {n-1}, each with a step-by-step card, plus what to leave out and your fill-in page.</p>'
            + locks +
            f'<a class="btn" href="{c["pay27"]}" target="_blank" rel="noopener"><span>Unlock all of {e(c["name"])}\'s priorities · $27</span><small>Instant: you go straight to your page after you pay</small></a>'
            f'<a class="btn second" href="{PAY_249}" target="_blank" rel="noopener"><span>Want me to match them to your student? Work with me · $249</span><small>Research + exactly what to write + my feedback</small></a>'
            f'<p class="fine">{e(c["name"])} is due {e(c["deadline"])}. <a href="#options">Already have a draft? See your options ↓</a></p>' + BIO + '</section>')
    return h + '<main class="wrap">' + hero + evergreen_body(c) + '</main>' + footer() + parent_note_js(url) + "</body></html>\n"

PRIORITY_CTA = [
  ("Have a moment, but not sure it's big enough?",
   "That's the call students get wrong most. I read your student's whole file and tell you if this moment is the one, and if not, which moment in their life is."),
  ("Not sure your proof is strong enough?",
   "Most students undersell themselves. I go through the activities list and find the number, the result or the detail they forgot they had."),
  ("Stuck on \"what you'll do there\"?",
   "I point your student to the real {name} program, class or group that fits their story, and check that it still exists this year."),
  ("Now you have up to {n3} sentences. Which ones go in?",
   "Choosing is the hard part. I tell your student which 2 or 3 matches to build the essay on, which to leave out, and how to tie them together."),
]

def cta(k, title, body):
    return ('<aside class="cta"><p class="k">' + e(k) + '</p><h3>' + e(title) + '</h3><p style="margin:0">' + e(body) + '</p>'
            f'<a class="btn second" href="{PAY_249}" target="_blank" rel="noopener"><span>Work with me · $249</span><small>Your $27 comes off: email me when you book</small></a></aside>')

def unlocked(c):
    url = f"{BASE}hidden-priorities/{c['slug']}/unlocked-{c['key']}/"
    n = len(c["priorities"])
    h = head(f"Your {c['name']} hidden priorities · Ms Sweeney Says", f"{c['name']}'s hidden priorities, unlocked.", url, noindex=True)
    o = ['<div class="banner">🔖 This page is yours. Bookmark it now. Your notes save on this device.</div><main class="wrap">']
    o.append(f'<section><p class="kicker">Hidden Priorities, Unlocked · {e(c["name"])}</p>'
             f'<h1>{e(c["name"])}\'s {n} hidden priorities, <span class="hl">unlocked.</span></h1>'
             f'<p>Here\'s what {e(c["name"])} cares about most this year, in plain words, with the proof linked. Use it in 3 steps:</p>'
             '<ol class="list"><li><b>Read what the essay really asks</b> (2 minutes).</li>'
             '<li><b>Find your matches</b> on the fill-in page (15 minutes). Check the priorities you really have.</li>'
             '<li><b>Write 3 sentences</b> on the card for each match. That\'s the core of your essay.</li></ol>'
             '<nav class="toc card"><b>Jump to</b>'
             '<a href="#asks">What the essay really asks</a><a href="#fill">The fill-in page: find your matches</a>'
             + "".join(f'<a href="#p{i+1}">Priority {i+1}: {e(p["title"])}</a>' for i, p in enumerate(c["priorities"])) +
             '<a href="#mine">Your sentences, all together</a><a href="#skip">What to leave out</a><a href="#next">Want help? Next steps</a></nav></section>')
    o.append(f'<section id="asks"><p class="kicker">Step 1</p><h2>What the essay really asks</h2><p>{e(c["prompt_note"])}</p>'
             f'<div class="starter"><b>Do this first:</b> {e(c["homework"])}</div>'
             + cta("Next step, with me", f"Not sure which {c['name']} college fits, or what its essay really wants?",
                   f"That's the first thing I settle with your student: which college inside {c['name']} to write for, what its prompt is really asking, and which priority to lead with.")
             + '</section>')
    rows = []
    for i, p in enumerate(c["priorities"]):
        yes = "".join(f'<div class="good">✔ {e(x)}</div>' for x in p["act_yes"])
        bul = "".join(f'<li>{e(x)}</li>' for x in p["bulbs"])
        rows.append(f'<div class="row"><div class="left"><p class="kicker" style="color:var(--green)">Priority {i+1} · what {e(c["name"])} cares about</p>'
            f'<h3>{e(p["title"])}</h3><p><b>The gist:</b> {e(p["tells"])}</p>'
            f'<div class="card" style="margin:8px 0"><b>The 1 thing your essay must get across:</b><br>"{e(p["one"])}"</div></div>'
            f'<div class="right"><p class="kicker">From your activities list</p><p><b>Look for</b> {e(p["act_look"])}</p>'
            f'<div class="card" style="margin:8px 0;padding:12px"><b>Counts as a match:</b>{yes}<div class="bad"><b>✘ Not a match yet:</b> {e(p["act_no"])}</div></div>'
            f'<p class="kicker" style="margin-top:10px">From your Common App essay</p><p><b>Reread it and look for</b> {e(p["ess_look"])}</p>'
            f'<div class="bulb"><b>💡 Questions to jog your memory</b><ul class="list">{bul}</ul></div>'
            f'<label class="check"><input type="checkbox" data-k="have{i}"> I have this.</label>'
            f'<input type="text" data-k="match{i}" placeholder="My match (an activity, a moment, a job)…" aria-label="My match for priority {i+1}">'
            f'<p class="fine" style="margin:8px 0 0">Nothing true comes to mind? Skip this one. Never invent a match.</p></div></div>')
    o.append('<section id="fill"><p class="kicker">Step 2</p><h2>The fill-in page: find your matches</h2>'
             '<p>Left: what the college cares about. Right: where to look in your own life. Go row by row. The goal is the "oh wait, I DO have that" moment.</p>'
             + "".join(rows) +
             '<div class="card" style="background:var(--yellow);border:2px solid var(--ink)"><b>Your score:</b> 2 or 3 checks = you have your essay. Take each match to its card below. '
             '1 check = build the whole essay on it. 0 checks = <a href="#next">that\'s what Work with me is for</a>.</div>'
             + cta("Next step, with me", "0 checks? Or so many you can't choose?",
                   "Students can't see their own best matches. I read your student's resume, activities list and Common App essay, find the matches they missed, and tell them exactly which 2 or 3 to use.")
             + '</section>')
    for i, p in enumerate(c["priorities"]):
        srcs = "".join(f'<div>🔗 <a href="{s}" target="_blank" rel="noopener">{e(t)}</a></div>' for t, s in p["sources"])
        def step(k, num, t, helper, starter, ex, key):
            return (f'<div class="step"><h3><span class="n">{num}</span>{t}</h3><p class="fine">{helper}</p>'
                    f'<div class="starter"><b>Start with:</b> {starter}</div>'
                    f'<p><b class="good">✔ Like this:</b> "{e(ex[0])}"</p><p><b class="bad">✘ Too vague:</b> "{e(ex[1])}"</p>'
                    f'<textarea data-k="{key}" placeholder="Write your sentence here…" aria-label="{t}"></textarea></div>')
        o.append(f'<section id="p{i+1}"><p class="kicker">Step 3 · Priority {i+1} of {n} · found through {e(p["lenses"])}</p>'
            f'<div class="pcard"><h2>{e(p["title"])}</h2>'
            f'<p><b>🏫 What {e(c["name"])} says:</b> {e(p["says"])}</p><div class="src">{srcs}</div>'
            f'<p style="margin-top:12px"><b>💭 What it tells you:</b> {e(p["tells"])} Your essay has to say: <i>"{e(p["one"])}"</i></p>'
            f'<div class="fitbox"><b>Does this fit you? (30 seconds)</b><br>✔ <b>Strong fit</b> if {e(p["fit"])}<br>'
            f'✔ <b>Extra strong</b> for {e(p["extra"])}<br>✘ <b>Skip it</b> if {e(p["skipif"])} Move to the next card.</div>'
            + step(i, 1, "The moment: when it started",
                   "Pick a day, not a year. A moment has a place, a person, and something you noticed. Not sure it's big enough? If it made you DO something, it is.",
                   "\"When I ___ (what you were doing, where, with who), I noticed ___.\"", p["moment"], f"m{i}")
            + step(i, 2, "The proof: what you did about it",
                   "Add a number: how many, how long, how often, or what changed. Numbers make readers believe you. A small number is fine. A made-up one is not.",
                   "\"So I ___ (action verb) ___ (number), and ___ (what changed).\"", p["proof"], f"p{i}")
            + step(i, 3, "What you'll do there: take it further",
                   f"Name 1 real thing at {e(c['name'])} (a program, lab, class or group from your college's own pages). Then say who it helps and how it's bigger than what you did before.",
                   f"\"At {e(c['name'])}, I'll ___ (real program or class) because I really care about ___. I want to take it further: ___, so that ___.\"", p["there"], f"t{i}")
            + '<div class="card" style="background:#EDEDED;border:0"><b>Check before you move on</b>'
            + "".join(f'<label class="check"><input type="checkbox" data-k="c{i}{j}"> {t}</label>' for j, t in enumerate(
                ["Only I could have written this.", "It has at least 1 number.", f"It names something real at {c['name']}.", "Nothing is made up."]))
            + '</div></div>'
            + cta("Next step, with me", *[x.format(name=c["name"], n3=3 * n) for x in PRIORITY_CTA[min(i, len(PRIORITY_CTA) - 1)]])
            + '</section>')
    o.append('<section id="mine"><p class="kicker">Step 4</p><h2>Your sentences, all together</h2>'
             '<p>Everything you wrote above, in one place. Copy it into your draft, then write the essay in your own words around it.</p>'
             '<div class="card" id="all" style="white-space:pre-wrap;min-height:60px" aria-live="polite"></div>'
             '<button class="copy" id="copyall" type="button">Copy all my sentences</button>'
             + cta("Next step, with me", "Turned these into a draft?",
                   f"I review every line in Google Doc comments: what to change, and what NOT to change, so it still sounds like your student. Due {c['deadline']}.")
             + '</section>')
    o.append('<section id="skip"><p class="kicker">What to leave out</p><h2>Lines readers have seen 100 times</h2>'
             + "".join(f'<div class="fix">❌ {e(x)}</div>' for x in c["skip"]) + '</section>')
    o.append(f'<section id="next"><p class="kicker">Want help?</p><h2>Want me to match this to your student?</h2>' + BIO +
             '<div class="rec"><span class="badge">MY RECOMMENDATION</span><h3 style="margin:10px 0 4px;color:#fff;font-size:22px">Work with me · $249</h3>'
             '<p style="color:#fff">I study your student\'s whole file, tell them exactly what to write, and review every line in Google Doc comments, including what NOT to change. '
             'You already paid $27 for this page: email me when you book and I\'ll credit it back.</p>'
             f'<a class="btn" href="{PAY_249}" target="_blank" rel="noopener"><span>Work with me · $249</span><small>1 to 5 colleges in one checkout</small></a></div>'
             f'<p class="fine"><b>Already wrote it?</b> A Supplement read ($99) is reading only: the 3 biggest fixes and a label, Ready to submit, Needs a fix or Needs a rethink. <a href="{PAY_99}" target="_blank" rel="noopener">Book a Supplement read →</a></p>'
             f'<p class="fine">Lost this page? Email <a href="mailto:{EMAIL}">{EMAIL}</a> and I\'ll resend the link. Please keep it to your family.</p>'
             f'<p class="fine">Researched for the 2026-27 application year. Colleges change their pages, so open each link the week you submit.</p></section>')
    titles = json.dumps([p["title"] for p in c["priorities"]])
    js = ("<script>(function(){var K='msw-hp-" + c["slug"] + "-v1',S={};"
          "try{S=JSON.parse(localStorage.getItem(K)||'{}')}catch(x){S={}}"
          "function save(){try{localStorage.setItem(K,JSON.stringify(S))}catch(x){}}"
          "var T=" + titles + ";"
          "function all(){var o=[];T.forEach(function(t,i){var a=[S['m'+i],S['p'+i],S['t'+i]].filter(Boolean);if(a.length)o.push(t.toUpperCase()+'\\n'+a.join(' '))});"
          "document.getElementById('all').textContent=o.length?o.join('\\n\\n'):'Your sentences will show up here as you write them.'}"
          "document.querySelectorAll('[data-k]').forEach(function(el){var k=el.getAttribute('data-k');"
          "if(el.type==='checkbox'){el.checked=!!S[k];el.addEventListener('change',function(){S[k]=el.checked;save()})}"
          "else{el.value=S[k]||'';el.addEventListener('input',function(){S[k]=el.value;all();save()})}});"
          "addEventListener('pagehide',save);document.addEventListener('visibilitychange',function(){if(document.visibilityState==='hidden')save()});all();"
          "document.getElementById('copyall').addEventListener('click',function(){var t=document.getElementById('all').textContent,b=this;"
          "function d(){b.textContent='Copied!'}if(navigator.clipboard){navigator.clipboard.writeText(t).then(d,function(){prompt('Copy this:',t)})}else{prompt('Copy this:',t)}})})();</script>")
    return h + "\n".join(o) + '</main>' + footer() + js + "</body></html>\n"

def write(path, text):
    p = ROOT / path
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text)
    print("wrote", path)

if __name__ == "__main__":
    write("hidden-priorities/index.html", evergreen())
    for c in COLLEGES:
        write(f"hidden-priorities/{c['slug']}/index.html", college_sales(c))
        write(f"hidden-priorities/{c['slug']}/unlocked-{c['key']}/index.html", unlocked(c))
