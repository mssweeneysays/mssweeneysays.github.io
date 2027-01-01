#!/usr/bin/env python3
"""Build the Hidden Priorities, Unlocked pages (the $27 per-college research offer).

  hidden-priorities/index.html                      evergreen sales page (pick a college)
  hidden-priorities/<slug>/index.html               college sales page: free priority on top, evergreen below
  hidden-priorities/<slug>/unlocked-<key>/index.html  the paid page PayPal returns buyers to (noindex)

Add a college: research it with the hidden-priorities skill, add a dict to COLLEGES, make its
$27 PayPal link (return URL = its unlocked page, required note "Student's first name",
shipping OFF), paste the link into "pay27", run  python3 build_hidden_priorities.py
  PayPal link checklist (Amanda, Dec 11):
  - Item name exactly "Hidden Priorities, Unlocked: <School>" (the delivery email script matches on it;
    then add the school's unlocked URL to SCHOOLS in hidden-priorities-delivery.gs).
  - Description must include: "After you pay, you'll land on your page right away. I'll also email you
    the link within 15 minutes. If it's not there, check spam or Promotions."
  - The paid page's top save bar already carries the same 15-minute email line (save_bar()).

Rules: every priority links to where the college said it. Made-up students only.
No politics, no rankings, admit rates or money troubles in essay advice. "I," not "we".
"""
import datetime, html, urllib.parse, json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent
BASE = "https://mssweeneysays.github.io/"
PAY_249 = "https://www.paypal.com/ncp/payment/VQQDWBLYADDTL"   # College Plan: $249 first college, $149 each added, up to 5
PAY_CUSTOM = "https://www.paypal.com/ncp/payment/PLB-Y5SWL5EP4TQL"  # Custom School, $27, note "Which college do you need?", hand-delivered within 24h
EMAIL = "MsSweeneySays@gmail.com"
IG = "https://www.instagram.com/mssweeneysays/"
e = html.escape

def due_date(c):
    return datetime.datetime.strptime(c["deadline"] + " 2027", "%b %d %Y").date()

def plan_note(c):
    """College Plan price by date (price book version 4). assets/hp/plan-dates.js changes it as the deadline gets close."""
    d = due_date(c); f = lambda k: (lambda x: f"{x:%b} {x.day}")(d - datetime.timedelta(k))
    return (f"$249 if you book by {f(6)}. $349 from {f(5)}, with the rush for the {f(0)} deadline. You get the game plan within 48 hours of sending your student's materials, "
            f"and comments within 24 hours of sending the draft. I take 3 families at a time. Booking after {f(4)}? Message me first so I can check there's time.")

def dated(h, c):
    """Tell the page which deadline it follows."""
    return h.replace("<body>", f'<body data-college="{e(c["name"])}" data-due="{due_date(c)}">', 1)

PLAN_JS = '<script src="/assets/hp/plan-dates.js"></script>'
HUB_NOTE = ("$249 for your first college, $149 for each added one. Booking within 5 days of the deadline? The first college is $349, with the rush. For January deadlines, you get the game plan within 48 hours of sending your student's materials, and comments within 24 hours of sending the draft. 3 days or less? Message me first.")

COLLEGES = [
dict(
  slug="cornell", name="Cornell", key="f9546a7f", deadline="Jan 2",
  pay27="https://www.paypal.com/ncp/payment/PLB-FG8ACL82KWRZ",
  prompt_note=("Cornell asks for 1 essay, written for the college inside Cornell you're applying to "
               "(Engineering asks more than one short question). That college reads it against its own mission, "
               "not \"Cornell.\" So every priority below works best when you tie it to your college."),
  # C7 ratings, checked against the school's CDS table (section C7). Adds the "why your essay matters" section.
  c7=dict(year="2025-26", url="https://irp.cornell.edu/wp-content/uploads/2026/06/CDS-Cornell-2025-2026-v2.xlsx",
          very=["Application essay", "Rigor of high school classes", "Recommendations", "Extracurricular activities",
                "Talent and ability", "Character and personal qualities"],
          important=["Academic GPA", "Class rank"],
          considered=["Test scores", "Interview", "First-generation status", "Alumni relation (legacy)", "Where you live",
                      "State residency", "Volunteer work", "Work experience"],
          not_considered=["Level of interest", "Religious affiliation"],
          why=("The essay every Cornell applicant used to write is gone this year. So what you write for your own college "
               "inside Cornell is the only Cornell-specific writing they'll read.")),
  homework=("Open your college's own mission page and highlight the 3 words it repeats most. "
            "Those words tell you which priority below to lead with."),
  free_good=("When I fixed the Wi-Fi and phones for 3 older neighbors, I noticed they all called me about the same 2 problems. "
             "So I wrote a 1-page guide in big print and taught them to fix both on their own. "
             "At Cornell, I'll join research that turns what real people need into tools they can actually use."),
  free_vague=("When I volunteered, I noticed my community needs help. So I became passionate about giving back. "
              "At Cornell, I'll take advantage of amazing research opportunities."),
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
dict(
  slug="uchicago", name="UChicago", key="d4e803f0", deadline="Jan 4",
  pay27="https://www.paypal.com/ncp/payment/PLB-B4VGYSQWQ8WS",
  prompt_note=("UChicago asks for 2 essays, both uploaded, with no word limit. The Why UChicago question asks: "
               "\"How does the University of Chicago, as you know it now, satisfy your desire for a particular kind of learning, community, and future? "
               "Please address with some specificity your own wishes and how they relate to UChicago.\" That's 3 parts: learning, community and future. "
               "Most drafts answer 1 or 2. The priorities below are for this essay, not the extended essay."),
  homework=("Print the Why UChicago question and highlight learning, community and future in 3 colors. "
            "Every priority below fits at least 1 color. Make sure your draft has all 3."),
  free_good=("When my calculator's line said more homework meant lower grades, I noticed 3 survey answers were throwing it off. "
             "So I checked all 120 by hand and showed my class why the answer was wrong. "
             "At UChicago, I'll take a data science class so I keep questioning numbers, not just running them."),
  free_vague=("When I learned about AI, I noticed it's changing the world. So I got really interested in technology. "
              "At UChicago, I'll explore my passion for AI."),
  asks_cta_title="Not sure which of the 3 parts your draft is skipping?",
  asks_cta_body=("That's the first thing I settle with your student: what learning, community and future each really ask for, "
                 "and which priority to lead with."),
  skip=["\"The life of the mind\" or \"where fun goes to die.\" Every applicant says them.",
        "The Scavenger Hunt as your main reason.",
        "Listing the Core, small classes and the city back to them with no personal reason for each.",
        "Rankings, Nobel counts, admit rates or financial aid. Readers don't want to hear it.",
        "Naming a professor whose work you've never read."],
  priorities=[
    dict(title="Thinking with machines, and without them", lenses="U (Up top) + N (News + money)",
      says=("UChicago's president says students should become excellent at \"thinking with machines and at thinking without them.\" "
            "In May 2026, UChicago's biggest-ever campaign named AI across every field a priority, with a $50 million gift for new AI faculty."),
      sources=[("UChicago President: Update on faculty-led efforts on AI", "https://president.uchicago.edu/from-the-president/announcements/update-on-faculty-led-efforts-on-ai"),
               ("UChicago News: the Chicago Minds campaign launches (May 2026)", "https://news.uchicago.edu/story/university-chicago-launches-ambitious-campaign-chicago-minds")],
      tells="UChicago wants students who use new tools boldly, question what they say, and can still think a problem through on their own.",
      one="I push new tools hard, I question what they tell me, and I can still think it through myself.",
      fit="you used a tool (AI, code, a calculator, a spreadsheet) and caught it being wrong, or chose to work something out by hand first.",
      extra="math, computer science, economics, data science and any field where you'd work with data.",
      skipif="your only link is \"I'm interested in AI.\"",
      act_look="coding, robotics, math team, research, debate prep, a job or club where you used tech, or any project where you checked a tool's work.",
      act_yes=["Wrote code for my chem lab's data, then caught the 2 rows it got wrong", "Math team: solve it by hand first, then check it with software"],
      act_no="\"Uses AI for homework.\" Using a tool isn't the match. Questioning it, or thinking without it, is.",
      ess_look="a time you didn't trust an easy answer, argued with a source, or figured something out the slow way and learned more.",
      bulbs=["When did a tool, app or AI give you an answer you didn't believe?", "What do you still like to work out by hand, and why?",
             "What question have you asked that no search could answer?"],
      moment=("In AP Stats, my calculator's line said more homework meant lower grades.", "I'm fascinated by technology and the future of AI."),
      proof=("I went back through all 120 survey answers by hand, found 3 that threw off the whole line, and showed my class why the answer was wrong.", "I've learned so much about computers."),
      there=("At UChicago, I'll take a data science class because I care when numbers mislead people. I want to take it further: help others question data, not just run it.",
             "UChicago is a great place to study AI.")),
    dict(title="Testing your future while you're there", lenses="C (Campus + community) + N (News + money)",
      says=("UChicago students received more than 4,500 paid Metcalf internships in the 2024-25 school year. "
            "The standard stipend for a full-time one is $4,000. And the Why UChicago question asks about your \"future\" by name."),
      sources=[("UChicago Career Advancement: Jeff Metcalf Internship Program", "https://careeradvancement.uchicago.edu/student-opportunities/month-long-programs/jeff-metcalf-internship-program/")],
      tells="UChicago wants students who will test their future in the real world, not just dream about it.",
      one="I know what I want to test about my future, and UChicago is where I'll test it.",
      fit="you've already tried out a field: a job, shadowing, an internship, a research project or a small business.",
      extra="pre-med, law, business, journalism and public policy. It's also the \"future\" part of your Why UChicago.",
      skipif="your only future is \"I want to change the world.\"",
      act_look="a job, shadowing, an internship, a research project, a side business, or a summer program where you tried a career on.",
      act_yes=["Shadowed a nurse at the county clinic for 40 hours", "Ran an online shop and learned I love the numbers more than the art"],
      act_no="\"Future doctor\" with nothing tried yet. A goal isn't a match until you've tested a piece of it.",
      ess_look="a time you tried something to see if it was for you, and what surprised you.",
      bulbs=["What job have you tried that changed your mind, even a little?", "What career are you curious about but haven't tested yet?",
             "If someone paid you to try any job for a summer, what would you pick?"],
      moment=("My first day shadowing at the county clinic, a patient asked me to translate her prescription.", "I've always wanted to be a doctor."),
      proof=("I translated for 30 patients that summer and made a 1-page Spanish guide the front desk still hands out.", "I'm very passionate about medicine."),
      there=("At UChicago, I'll apply for a Metcalf internship in public health because I care that patients understand their care. I want to take it further: test whether I'm meant for medicine or for health policy.",
             "UChicago's career resources will help me succeed.")),
    dict(title="Arguing to understand, not to win", lenses="U (Up top) + N (News + money)",
      says=("Free inquiry is one of the named priorities of UChicago's May 2026 campaign, backed by a $100 million gift to its "
            "Chicago Forum for Free Inquiry and Expression for new courses, programs and fellowships."),
      sources=[("UChicago News: $100 million gift for free expression", "https://news.uchicago.edu/story/100-million-gift-advance-uchicagos-commitment-to-free-expression"),
               ("UChicago News: the Chicago Minds campaign launches (May 2026)", "https://news.uchicago.edu/story/university-chicago-launches-ambitious-campaign-chicago-minds")],
      tells="UChicago wants students who can hear an idea they disagree with, test it, and still sit at the same table.",
      one="I go looking for the best argument against my own view, and I'm better for it.",
      fit="you changed your mind after a real argument, or helped people who disagreed hear each other.",
      extra="economics, political science, philosophy, law and anyone who loved a discussion-based class.",
      skipif="your only example is a hot-button political fight. Pick something smaller and real.",
      act_look="debate, Mock Trial, Model UN, a book club, student government, the school paper, or a family that argues at dinner.",
      act_yes=["Debate: argued the side I disagreed with at 6 tournaments", "Started a book club of 12 where we switch sides every week"],
      act_no="\"Debate team member\" alone. A title isn't a match. A time you changed your mind, or helped others hear each other, is.",
      ess_look="a time someone's argument changed your mind, or you defended an idea you weren't sure of to see if it held up.",
      bulbs=["When did someone change your mind, and how?", "What do you love to argue about that isn't politics?",
             "When did you defend the side you disagreed with?"],
      moment=("At my 3rd debate tournament, I drew the side I thought was wrong, and I won.", "I'm very open-minded and respect all opinions."),
      proof=("Since then I've argued the side I disagree with at 6 tournaments, and I started a book club of 12 where we switch sides every week.", "I always listen to other people."),
      there=("At UChicago, I'll take a Core social sciences sequence because I want to argue about big ideas with people who see them differently. I want to take it further: get better at changing my mind for good reasons.",
             "UChicago values free speech.")),
    dict(title="Solving climate problems with science and economics", lenses="N (News + money) + U (Up top)",
      says=("UChicago launched a new Climate and Sustainable Growth major and minor in fall 2025. Its May 2026 campaign names climate as a priority, "
            "with more than $125 million in gifts already behind it."),
      sources=[("The College: 2 new majors and 4 new minors (Sept 2025)", "https://college.uchicago.edu/news/college-launches-two-new-majors-four-new-minors-fall"),
               ("UChicago News: the Chicago Minds campaign launches (May 2026)", "https://news.uchicago.edu/story/university-chicago-launches-ambitious-campaign-chicago-minds")],
      tells="UChicago wants students who mix science with economics and policy to solve real climate problems for real people.",
      one="I want to solve a real environmental problem with both the data and the people in mind.",
      fit="you measured, studied or fixed something about the environment where you live.",
      extra="environmental science, economics, engineering and public policy.",
      skipif="your only link is \"I care about the planet.\"",
      act_look="science fair, an environmental club, a garden or recycling project, a job outdoors, or research with real data.",
      act_yes=["Tested water at 4 spots on our creek every month for a year", "Got my school to switch to reusable lunch trays"],
      act_no="\"Environmental Club member.\" Caring isn't the match. A time you measured or changed something is.",
      ess_look="a time an environmental problem showed up in your own life: heat, storms, power, water, a job or your family's business.",
      bulbs=["What changed in your town's weather or land that you noticed?", "If you had a lab, what would you measure first?",
             "Who in your life pays the price when the weather gets worse?"],
      moment=("The summer our power went out for 3 days in a heat wave, my grandpa couldn't run his oxygen machine.", "I'm passionate about saving the environment."),
      proof=("I mapped every cooling center within 5 miles, shared the map with 200 neighbors, and asked the city to add one more. It did.", "I recycle and try to be green."),
      there=("At UChicago, I'll major in Climate and Sustainable Growth because I care who gets hurt first when it's hot. I want to take it further: use data to help cities plan for heat waves.",
             "UChicago has amazing climate research.")),
  ]),dict(
  slug="columbia", name="Columbia", key="e8178166", deadline="Jan 1",
  pay27="https://www.paypal.com/ncp/payment/PLB-JC4C6KUH9NGX",
  prompt_note=("Columbia asks 6 short questions, most at 150 words. The Why Columbia question asks: "
               "\"Why are you interested in attending Columbia University?\" and tells you to consider "
               "\"the aspect(s) that you find unique and compelling about Columbia.\" 150 words is about 6 sentences, so every one has to be about Columbia, not any big school. "
               "The priorities below also fit the area of study question and the \"time you did not agree with someone\" question."),
  homework=("Read your Why Columbia draft and swap in the name of another big-city school. "
            "Circle every sentence that's still true. Those are the sentences to rewrite first."),
  free_good=("When I translate rent letters for my neighbors every Saturday, I noticed most of them had the same 2 questions. "
             "So I wrote a 1-page guide in Spanish that our building manager now hands out. "
             "At Columbia, I'll volunteer with Community Impact's English classes and keep helping families read the letters that run their lives."),
  free_vague=("When I visited New York, I noticed there's so much to do. So I knew I wanted to live in a big city. "
              "At Columbia, I'll take advantage of everything New York has to offer."),
  asks_cta_title="Not sure your 150 words sound like Columbia and not any big-city school?",
  asks_cta_body=("That's the first thing I settle with your student: which priority fits their life, which of the 6 questions it belongs in, "
                 "and how to say it in 150 words."),
  skip=["\"New York has everything\" or a list of city sights. The city isn't the reason. What you'd do in it is.",
        "Naming the Core Curriculum with no reason it fits you.",
        "Low Library, the steps, or a campus tour moment.",
        "Rankings, admit rates, financial aid, or campus politics and protests.",
        "Naming a professor whose work you've never read."],
  priorities=[
    dict(title="Being Columbia in New York, not just near it", lenses="U (Up top) + C (Campus + community)",
      says=("In her first welcome letter, Columbia's new president asked: \"What does, and what should, it mean to be Columbia University in the City of New York?\" "
            "The College's own goals include using \"our New York City location\" and growing service-learning so students become \"active and engaged citizens.\""),
      sources=[("Columbia President: Welcome to the New Academic Year (Sept 8, 2026)", "https://president.columbia.edu/node/1402"),
               ("Columbia College: priorities", "https://www.college.columbia.edu/node/14702")],
      tells="Columbia wants students who will use the city and give back to it, not just live in it.",
      one="I already show up for my own community, and I'll keep showing up in Columbia's.",
      fit="you do something real for your neighborhood, town, family business or a local group, week after week.",
      extra="any major. It's the strongest answer to Why Columbia, and it also fits the lived experience question.",
      skipif="your only link is \"I love New York.\"",
      act_look="tutoring, translating, a job, a religious or community group, a local newspaper, a food pantry, or anything you do for neighbors.",
      act_yes=["Translate housing letters for 6 families in my building every week", "Tutor at the public library 2 afternoons a week"],
      act_no="\"Visited NYC 3 times.\" Visiting isn't the match. Showing up for a community is.",
      ess_look="a time you noticed what your neighborhood needed and did something about it.",
      bulbs=["What do you do every week that someone would miss if you stopped?", "What does your neighborhood need that nobody's fixing?",
             "Where in your town do you feel most useful?"],
      moment=("Every Saturday, my neighbor knocks with a new letter from the landlord.", "I've always dreamed of living in New York City."),
      proof=("I've translated for 6 families in my building for 2 years and wrote a 1-page guide to the 2 questions everyone asks.", "I love the energy and diversity of the city."),
      there=("At Columbia, I'll volunteer with Community Impact's English classes because I care that families can read the letters that run their lives. I want to take it further: study how housing rules get explained to the people they affect.",
             "Columbia's location gives me endless opportunities.")),
    dict(title="Human-first, AI-aware", lenses="U (Up top) + N (News + money)",
      says=("Columbia's president asked how Columbia should respond to \"the disruption, opportunity, and challenge AI poses.\" "
            "A College faculty group now calls the Core \"a rare space to practice critical thought\" and the approach \"human-first, AI-aware.\" "
            "Columbia Engineering added an AI minor for engineering students outside computer science in November 2025."),
      sources=[("Columbia President: Welcome to the New Academic Year (Sept 8, 2026)", "https://president.columbia.edu/node/1402"),
               ("Columbia College: Navigating AI and the Core Curriculum", "https://www.college.columbia.edu/news/2026-07-06/navigating-ai-and-core-curriculum"),
               ("Columbia Engineering: New AI minor (Nov 2025)", "https://www.engineering.columbia.edu/about/news/new-ai-minor-broadens-access-artificial-intelligence-education")],
      tells="Columbia wants students who think for themselves first and use AI with their eyes open.",
      one="I use new tools, but I do my own thinking first, and I know where the tool falls short.",
      fit="you chose to think something through yourself before (or instead of) asking a tool, or you caught a tool being wrong.",
      extra="the area of study question, for engineering, computer science, and humanities students who care about AI.",
      skipif="your only link is \"I'm interested in AI.\"",
      act_look="coding, research, writing, debate, art, or any class or job where you worked with or against a tool.",
      act_yes=["Built an app, then rewrote the part the AI got wrong for blind users", "Wrote my history paper from library sources first, then checked an AI summary against them"],
      act_no="\"Uses ChatGPT.\" Using AI isn't the match. Thinking first, and judging it, is.",
      ess_look="a time you trusted your own reading or judgment over an easy answer, and it mattered.",
      bulbs=["What did you figure out that an AI or search got wrong?", "What book or idea did you have to wrestle with on your own?",
             "What part of your work would you never hand to a machine?"],
      moment=("The AI summary said my grandmother's village was in the wrong country.", "Technology is changing everything about our world."),
      proof=("I went to the library, found the 1950 map, and rewrote my history paper around why the border moved.", "I've used AI to help with many projects."),
      there=("At Columbia, I'll take Contemporary Civilization because I want to read the hard texts myself before any tool explains them. I want to take it further: study how AI changes the way we learn history.",
             "Columbia has great AI programs.")),
    dict(title="Disagreeing and staying connected", lenses="U (Up top) + C (Campus + community)",
      says=("Columbia's president wants to build \"greater connection across our University,\" and says the pull between agreeing and disagreeing "
            "\"is essential to our intellectual life.\" Columbia also asks every applicant to describe \"a time when you did not agree with someone.\""),
      sources=[("Columbia President: Welcome to the New Academic Year (Sept 8, 2026)", "https://president.columbia.edu/node/1402"),
               ("Columbia Admissions: 2026-2027 Columbia questions", "https://undergrad.admissions.columbia.edu/apply/process/columbia-questions")],
      tells="Columbia wants students who can disagree out loud and still keep the relationship.",
      one="I can disagree with someone and still be the person they call next.",
      fit="you disagreed with a friend, teammate, family member or teacher, kept listening, and stayed close.",
      extra="the disagreement question first. It also fits Why Columbia if you mention the Core's discussion seminars.",
      skipif="your only example is a political fight online. Pick something smaller and real.",
      act_look="debate, Model UN, student government, a team captain role, a club you led, or a family that argues at dinner.",
      act_yes=["Team captain who settled a fight over playing time with a vote both sides wrote", "Student council: got 2 clubs that wanted the same room to share it"],
      act_no="\"Debate team member\" alone. Winning arguments isn't the match. Staying connected after one is.",
      ess_look="a time you didn't agree with someone you care about, and what you did next.",
      bulbs=["Who do you disagree with that you still love?", "When did you change your mind, even a little?",
             "When did you keep a group together after a fight?"],
      moment=("My best friend and I wanted opposite things for our robotics team's last $300.", "I'm open-minded and respect everyone's opinions."),
      proof=("We each made the other's case to the team, and the plan we picked used half of each idea. We're still co-captains.", "I always try to see both sides."),
      there=("At Columbia, I'll argue over the same books in a small Literature Humanities seminar because I learn more from people who see things differently. I want to take it further: get better at disagreeing without losing people.",
             "Columbia is a diverse community.")),
    dict(title="Seeing your future through people a few steps ahead", lenses="C (Campus + community) + U (Up top)",
      says=("Columbia College's goals include more mentoring \"so that students can see their futures through the lives of alumni,\" "
            "more faculty mentoring and advising, and better career advising, with a focus on fields and places students don't usually reach."),
      sources=[("Columbia College: priorities", "https://www.college.columbia.edu/node/14702")],
      tells="Columbia wants students who seek out mentors and learn from the people ahead of them.",
      one="I find the people a few steps ahead of me, ask good questions, and use what they tell me.",
      fit="you found a mentor, asked for advice and used it, or you've mentored someone younger.",
      extra="pre-med, business, law, journalism and anyone headed for a field their family doesn't know yet.",
      skipif="your only future is \"I want to change the world.\"",
      act_look="a job, an internship, shadowing, a coach or teacher you sought out, or a younger student you mentor.",
      act_yes=["Emailed 12 local engineers; 2 let me shadow them for a week", "Mentor 3 freshmen in my school's first-gen club"],
      act_no="\"Networking\" or a famous relative. A contact isn't the match. What you asked and learned is.",
      ess_look="a time someone ahead of you changed what you thought your future could be.",
      bulbs=["Who's the first person you've seen doing the job you want?", "What advice did you get that you actually used?",
             "Who younger than you asks you for help?"],
      moment=("I was the first person in my family to email a stranger for advice.", "Columbia's alumni network is very strong."),
      proof=("I wrote to 12 civil engineers in my county. 2 wrote back, and I shadowed one on a bridge inspection for a week.", "I've always wanted to be successful."),
      there=("At Columbia, I'll look for an alumni mentor in civil engineering because I didn't grow up around anyone who does this work. I want to take it further: be that person for the next first-gen student.",
             "Columbia will help me network and get a great job.")),
  ]),dict(
  slug="princeton", name="Princeton", key="f6fc1ed6", deadline="Jan 1",
  pay27="https://www.paypal.com/ncp/payment/PLB-W2HBZGFM6SWF",
  prompt_note=("Princeton has no Why Princeton essay. Instead, it asks an academic question (250 words) about what you'd study and how Princeton's programs fit, "
               "a 250-word question that starts \"Princeton has a longstanding commitment to understanding our responsibility to society,\" "
               "a 400-500 word \"Your Voice\" essay, and 3 short answers. It also asks for a graded paper. "
               "The priorities below show you which essay each one belongs in."),
  homework=("Write the name of each Princeton essay at the top of a page. Under each, write 1 thing you've done that fits it. "
            "If 1 thing shows up on 2 pages, pick 1. Princeton wants to meet you 4 different ways."),
  free_good=("When the only pharmacy in my town closed, I noticed 40 seniors in my building had no way to get refills. "
             "So I set up a weekly ride list with 6 drivers and tracked every trip. "
             "At Princeton, I'll take a community-engaged course and study why small-town pharmacies close."),
  free_vague=("When I volunteered at a food bank, I noticed how many people need help. So I realized I want to give back. "
              "At Princeton, I'll continue serving my community."),
  asks_cta_title="Not sure which Princeton essay each story belongs in?",
  asks_cta_body=("That's the first thing I settle with your student: which of their stories fits the academic question, "
                 "the service question and the Your Voice essay, so nothing repeats."),
  skip=["Quoting the motto back to them. Show it with something you did.",
        "Wintersession. Princeton ended it in 2025.",
        "Eating clubs, Nassau Hall, or Einstein.",
        "Rankings, Nobel counts, admit rates, financial aid, or the university's budget.",
        "Naming a professor whose work you've never read."],
  priorities=[
    dict(title="Service that grows out of what you study", lenses="U (Up top) + L (Language it repeats)",
      says=("Princeton calls service \"central to the mission of Princeton as a liberal arts university,\" and says "
            "\"Opportunities for engagement arise in classes and research.\" Its own essay question opens with "
            "\"our responsibility to society.\""),
      sources=[("Princeton: In Service of Humanity", "https://www.princeton.edu/meet-princeton/service-humanity"),
               ("Princeton Admission: Princeton-specific questions", "https://admission.princeton.edu/apply/princeton-specific-questions")],
      tells="Princeton wants students whose service and schoolwork feed each other, not service as a list of hours.",
      one="When I see a problem in my community, I study it and then do something about it.",
      fit="you helped with a real problem and then learned more about why it happened.",
      extra="the 250-word service question first. It also fits the academic question if you link service to a subject.",
      skipif="your only service is required hours you don't care about.",
      act_look="tutoring, a job, a family responsibility, a community group, research on a local problem, or anything you started.",
      act_yes=["Ran a weekly ride list for 40 seniors after our pharmacy closed", "Surveyed 100 bus riders and sent the results to the city"],
      act_no="\"100 hours at the food bank\" alone. Hours aren't the match. What you learned and changed is.",
      ess_look="a time you noticed a problem close to home, learned why it happened, and did something.",
      bulbs=["What problem in your town do you understand better than most adults?", "When did helping someone make you want to study something?",
             "What would you research if it could fix 1 thing at home?"],
      moment=("The week our town's only pharmacy closed, my neighbor rationed her heart pills.", "I've always loved helping others."),
      proof=("I set up a ride list with 6 drivers, tracked 200 trips, and showed the numbers to our county board.", "I've volunteered over 100 hours."),
      there=("At Princeton, I'll take a community-engaged course because I want to understand why small-town pharmacies close. I want to take it further: study health policy so fewer towns lose theirs.",
             "Princeton's motto inspires me to serve.")),
    dict(title="Doing real research from your first year", lenses="C (Campus + community) + U (Up top)",
      says=("Princeton runs paid, graduate-mentored summer research for first-year students and sophomores, and its research office lists 35 summer programs. "
            "Princeton also asks every applicant for a graded paper."),
      sources=[("Princeton Undergraduate Research: Summer programs", "https://undergraduateresearch.princeton.edu/programs/summer-programs"),
               ("Princeton Admission: Princeton-specific questions", "https://admission.princeton.edu/apply/princeton-specific-questions")],
      tells="Princeton wants students who ask their own questions and do the slow work to answer them.",
      one="I don't just learn answers. I go find them, and I can show my work.",
      fit="you've done a project where you asked your own question: a science fair, a long paper, a survey, a build or a lab.",
      extra="the academic question, for any major. Pick your graded paper with this in mind too.",
      skipif="your only research is a summer program you paid for and can't explain.",
      act_look="science fair, a long history or English paper, a lab, an app or build, a survey, or a question you chased on your own.",
      act_yes=["Spent 6 months testing why my town's tap water tasted different", "Wrote a 20-page paper on my great-grandfather's union"],
      act_no="\"Attended a summer research program.\" Being there isn't the match. Your own question is.",
      ess_look="a question you couldn't stop asking, and how far you went to answer it.",
      bulbs=["What question did you chase longer than anyone asked you to?", "What did you find out that surprised you?",
             "What would you study if no one graded it?"],
      moment=("My town's tap water started tasting like pennies, and nobody knew why.", "I'm very curious and love to learn."),
      proof=("I tested water from 12 houses for 6 months and found the copper came from old pipes in 3 streets.", "I've always done well in science."),
      there=("At Princeton, I'll apply for summer research in my first year because I want to keep asking my own questions. I want to take it further: test water in towns like mine.",
             "Princeton offers many research opportunities.")),
    dict(title="Computing and AI in every field", lenses="N (News + money) + U (Up top)",
      says=("Princeton now offers 5 undergraduate certificates and a minor in Statistics and Machine Learning tied to AI, and it's building "
            "Eric and Wendy Schmidt Hall for computer science. Its research office says Princeton views AI work "
            "\"through the lens of serving humanity.\""),
      sources=[("Princeton CPUC: Princeton's approach to AI (March 2026)", "https://cpuc.princeton.edu/sites/g/files/toruqf1221/files/documents/CPUC-AI-March2026.pdf"),
               ("Princeton President: State of the University letter (Feb 2026)", "https://www.princeton.edu/news/2026/02/02/president-eisgrubers-state-university-letter-2026"),
               ("Princeton Research: AI at Princeton", "https://research.princeton.edu/news/ai-princeton-pushing-limits-accelerating-discovery-and-serving-humanity")],
      tells="Princeton wants students who use computing and AI to help people in fields far beyond computer science.",
      one="I use code and data to help people, not just to build things.",
      fit="you used code, data or a tool to answer a question in another subject: health, history, music, sports or your town.",
      extra="the academic question, for engineering (B.S.E.), computer science, economics, biology and the humanities.",
      skipif="your only link is \"I'm interested in AI.\"",
      act_look="coding, robotics, data projects, apps, research, or any class where you used numbers to answer a question.",
      act_yes=["Built a tool that matched 300 tutors with students at my school", "Used census data to map where my county has no grocery store"],
      act_no="\"Coding club member.\" Knowing how to code isn't the match. Who your code helped is.",
      ess_look="a time you used tech to help someone, and what you learned about the people, not just the tool.",
      bulbs=["Who did your code or data help, by name?", "What problem outside tech would you solve with code?",
             "When did a tool get it wrong for real people?"],
      moment=("My county's map said everyone lived near a grocery store. My grandma's bus ride said otherwise.", "I'm passionate about computer science and AI."),
      proof=("I used census data to map 4 neighborhoods with no store within a mile and sent it to our county planner.", "I've taught myself 3 coding languages."),
      there=("At Princeton, I'll work toward the Statistics and Machine Learning minor because I care when data leaves people out. I want to take it further: use data to plan where food goes.",
             "Princeton is a leader in AI research.")),
    dict(title="Bringing your voice into the conversation", lenses="U (Up top) + L (Language it repeats)",
      says=("Princeton's president wrote in February 2026 that \"Free speech and academic freedom are complementary principles; both are essential to the life of a great university.\" "
            "Its longest essay asks how your lived experiences will shape conversations at Princeton."),
      sources=[("Princeton President: State of the University letter (Feb 2026)", "https://www.princeton.edu/news/2026/02/02/president-eisgrubers-state-university-letter-2026"),
               ("Princeton Admission: Princeton-specific questions", "https://admission.princeton.edu/apply/princeton-specific-questions")],
      tells="Princeton wants students who bring a real point of view and can share it, and hear others', with care.",
      one="My life taught me something my classmates haven't heard yet, and I know how to say it and listen back.",
      fit="your life gave you a lesson or a view that's different from the people around you, and you've shared it.",
      extra="the 400-500 word Your Voice essay first.",
      skipif="your only example is a political fight online. Pick something closer to home.",
      act_look="a family role, a job, a culture or language at home, debate, writing, a club you led, or a hard conversation you started.",
      act_yes=["Translated at my dad's shop since age 10", "Started a lunch group where students who disagree switch seats"],
      act_no="\"I'm a good listener.\" A trait isn't the match. A real conversation you shaped is.",
      ess_look="a lesson your life taught you that your classmates would learn from you.",
      bulbs=["What do you know because of your family that your friends don't?", "When did you say something in class nobody else would?",
             "What would your classmates learn from a day in your life?"],
      moment=("At 10, I learned to say \"we're out of that\" in 3 languages at my dad's shop.", "I have a unique perspective to share."),
      proof=("I've translated for customers for 7 years, and I learned that most arguments start with words people don't share.", "I'm a great communicator."),
      there=("At Princeton, I'll bring that to my seminars because I care how people talk across languages. I want to take it further: study how translation changes what people hear.",
             "Princeton values diverse voices.")),
  ]),
dict(
  slug="duke", name="Duke", key="3c497638", deadline="Jan 4",
  pay27="https://www.paypal.com/ncp/payment/PLB-K9WG3ANCWFDW",
  prompt_note=("Duke asks 1 required essay of 250 words: \"What is your impression of Duke as a university and community, and why do you believe it is a good match\" "
               "for your goals, values and interests. Notice it says university AND community. Most drafts only talk about classes. "
               "Duke also offers optional 250-word essays, including a difference of opinion with someone you care about."),
  homework=("Draw a line down the middle of a page. On the left, list what you'd do in Duke's classes. On the right, what you'd do in its community. "
            "If the right side is empty, your Why Duke is only half done."),
  free_good=("When my soccer team split over who should be captain, I noticed both sides wanted the same thing: more playing time for younger players. "
             "So I set up a meeting where each side argued the other's case, and we picked co-captains. "
             "At Duke, I'll live in a quad where I can keep learning from people who see things differently."),
  free_vague=("When I disagreed with my friend, I noticed we both had good points. So I learned to respect other opinions. "
              "At Duke, I'll be part of a diverse and welcoming community."),
  asks_cta_title="Not sure your Why Duke covers the community half?",
  asks_cta_body=("That's the first thing I settle with your student: what Duke means by community, which priority fits their life, "
                 "and whether to write the optional essay too."),
  skip=["Basketball, Cameron Indoor or K-ville as your main reason.",
        "The Chapel or the Gardens as a tour moment.",
        "\"Work hard, play hard\" or \"the Southern Ivy.\"",
        "Rankings, admit rates, financial aid, or the medical center's size.",
        "Naming a professor whose work you've never read."],
  priorities=[
    dict(title="Living with people who disagree with you", lenses="U (Up top) + C (Campus + community)",
      says=("Duke's QuadEx living and learning model supports \"a community where people embrace difference, learn from disagreements, and embrace civil debate.\" "
            "Duke's president says it's now fully in place and is \"fostering belonging and well-being.\""),
      sources=[("Duke Today: President Price on Duke's priorities (March 2026)", "https://www.today.duke.edu/2026/03/president-price-duke-moving-forward-focusing-priorities"),
               ("Duke President: Annual address to the faculty (March 2026)", "https://president.duke.edu/2026/03/19/annual-address-to-the-faculty-duke-is-made-for-this/")],
      tells="Duke wants students who can disagree at dinner and still be friends at breakfast.",
      one="I can disagree with people I live with and still make the group stronger.",
      fit="you disagreed with a friend, teammate or family member, kept listening, and stayed close.",
      extra="the community half of Why Duke. It also fits the optional difference of opinion essay.",
      skipif="your only example is a political fight online. Pick something closer to home.",
      act_look="a team, a club you led, a job, a shared bedroom, a family business, student government, or a group project.",
      act_yes=["Team captain who got 2 sides to agree on new practice rules", "Shared a room with 2 cousins for 4 years and set the house rules"],
      act_no="\"Good listener\" or \"open-minded.\" A trait isn't the match. A real disagreement you worked through is.",
      ess_look="a time you lived or worked closely with someone who saw things differently, and what you learned.",
      bulbs=["Who do you disagree with that you still love?", "When did a group you were in almost fall apart, and what did you do?",
             "What house rule did you help change?"],
      moment=("My team split down the middle over who should be captain.", "I'm open-minded and respect everyone's opinions."),
      proof=("I had each side argue the other's case, and we chose co-captains. We won 9 of our last 11 games.", "I always try to see both sides."),
      there=("At Duke, I'll live in a quad where people who disagree share meals and space, because that's where I learn the most. I want to take it further: lead my quad's council.",
             "Duke has a welcoming community.")),
    dict(title="Using AI to go deeper, not just faster", lenses="U (Up top) + N (News + money)",
      says=("Duke's president says the question is \"how to use AI and other tools to expand inquiry, rather than erode it.\" "
            "A March 2026 Duke AI report calls for \"expanded student research opportunities\" and AI that will \"keep humans at the forefront of innovation.\""),
      sources=[("Duke Today: President Price on Duke's priorities (March 2026)", "https://www.today.duke.edu/2026/03/president-price-duke-moving-forward-focusing-priorities"),
               ("Duke Today: Report outlines a framework for AI (March 2026)", "https://today.duke.edu/2026/03/report-outlines-framework-universitys-engagement-ai")],
      tells="Duke wants students who use AI to dig deeper into a question, not to skip the thinking.",
      one="I use tools to go further into a question, and I still do the thinking myself.",
      fit="you used a tool to go deeper into something, or chose to do the slow work because it mattered.",
      extra="computer science, engineering, public policy and any field where you'd work with data.",
      skipif="your only link is \"I'm interested in AI.\"",
      act_look="research, coding, writing, debate, art, or any project where you checked a tool's work or went past its answer.",
      act_yes=["Used AI to sort 500 survey answers, then read every one it flagged", "Tested 3 chatbots on my state's history and caught 9 errors"],
      act_no="\"Uses ChatGPT for school.\" Using AI isn't the match. Going deeper because of it is.",
      ess_look="a time a fast answer wasn't enough, and you kept digging.",
      bulbs=["When did an easy answer make you more curious, not less?", "What did you check that a tool got wrong?",
             "What question are you still chasing?"],
      moment=("The chatbot gave me 3 different answers about my town's founding.", "Technology is changing everything about our world."),
      proof=("I spent 2 weekends in the county archive, found the 1871 deed, and wrote it up for our library's website.", "I'm very tech-savvy."),
      there=("At Duke, I'll join a Data+ project because I want to use tools to answer questions about real places. I want to take it further: help my town tell its history right.",
             "Duke has great AI resources.")),
    dict(title="Learning by working on real problems in teams", lenses="C (Campus + community) + U (Up top)",
      says=("Duke's president calls Bass Connections and DukeEngage the programs Duke is known for. "
            "Duke's Data+ program has supported 140 student projects in the past 5 years, and nearly a third were in the humanities."),
      sources=[("Duke President: Annual address to the faculty (March 2026)", "https://president.duke.edu/2026/03/19/annual-address-to-the-faculty-duke-is-made-for-this/")],
      tells="Duke wants students who learn by doing, side by side with people from other fields.",
      one="I learn best when I'm working on a real problem with a team that knows things I don't.",
      fit="you worked on a real project with a team: a build, a business, a campaign, a research project or an event.",
      extra="any major. It's the strongest \"classes\" half of Why Duke.",
      skipif="your only team is a class group project you didn't choose.",
      act_look="robotics, a business, a campaign, a play, a research team, a job, or any project with real people depending on it.",
      act_yes=["Led a 5-person team that built a ramp for our church", "Ran the numbers for a student group that raised $4,000"],
      act_no="\"Member of 6 clubs.\" Being in a group isn't the match. Solving a real problem with one is.",
      ess_look="a time a team you were on solved something real, and what you brought that others didn't.",
      bulbs=["What did your team build or fix that people actually used?", "What did a teammate know that you didn't?",
             "What role do you always end up playing on a team?"],
      moment=("Our church's only entrance had 6 steps, and Mr. Ruiz had stopped coming.", "I'm a great team player."),
      proof=("I led 5 friends who drew it, priced it and built a ramp in 3 weekends. Mr. Ruiz was back the next Sunday.", "I've been on many teams."),
      there=("At Duke, I'll join a Bass Connections team because I want to work on real problems with people outside my major. I want to take it further: study design for people with disabilities.",
             "Duke offers many hands-on opportunities.")),
    dict(title="Showing up for Durham", lenses="N (News + money) + C (Campus + community)",
      says=("Duke's HomeGrown plan is \"a $203 million investment in Durham and the broader Triangle over the next three years,\" "
            "for housing, hiring and buying locally. Duke's president also pointed to Durham's new Early College of Health Sciences, which welcomed its first ninth graders in August 2025."),
      sources=[("Duke Today: President Price on Duke's priorities (March 2026)", "https://www.today.duke.edu/2026/03/president-price-duke-moving-forward-focusing-priorities"),
               ("Duke President: Annual address to the faculty (March 2026)", "https://president.duke.edu/2026/03/19/annual-address-to-the-faculty-duke-is-made-for-this/")],
      tells="Duke wants students who see Durham as home, not just the place around campus.",
      one="Wherever I live, I learn the place and find a way to help it.",
      fit="you've done something for your own town: a job, tutoring, a local business, a community group or a local project.",
      extra="the community half of Why Duke, for public policy, health, education and business.",
      skipif="your only link is \"Durham seems like a cool city.\"",
      act_look="a local job, tutoring, a community group, a family business, a local campaign, or anything you do for your town.",
      act_yes=["Tutored 8 middle schoolers at my town's rec center for 2 years", "Worked 15 hours a week at my aunt's corner store"],
      act_no="\"Visited Durham on a tour.\" Visiting isn't the match. Investing in a place is.",
      ess_look="a time you learned what your town needed and did something about it.",
      bulbs=["What do you know about your town that a tourist never would?", "Where in your town do people count on you?",
             "What local business or group would you start, if you could?"],
      moment=("At my aunt's corner store, I learned which customers paid in cash because the bank was 6 miles away.", "I love giving back to my community."),
      proof=("I helped her add a free bill-pay service, and 40 neighbors used it the first month.", "I've volunteered at many events."),
      there=("At Duke, I'll volunteer with a small-business group in Durham because I care about neighborhoods banks skip. I want to take it further: study how small businesses keep towns going.",
             "Durham is a great place to live.")),
  ]),
dict(
  slug="penn", name="Penn", key="556c0169", deadline="Jan 5",
  pay27="https://www.paypal.com/ncp/payment/PLB-5U7WTNLJKH9S",
  prompt_note=("Penn asks 3 short essays, 50 to 200 words each: a thank-you note, \"How will you explore community at Penn?\" "
               "and a question for your undergraduate school (the College, Wharton, Engineering or Nursing). "
               "The community question also says: \"Consider how Penn will help shape your perspective, and how your experiences and perspective will help shape Penn.\" "
               "That's 2 directions. Most drafts only cover the first."),
  homework=("Read your community essay and draw 2 arrows in the margin: Penn → you and you → Penn. "
            "Count the sentences for each arrow. If the you → Penn arrow has 0 sentences, start there."),
  free_good=("When I tutored 3rd graders at my library, I noticed half of them couldn't read the word problems, even when they could do the math. "
             "So I started reading each problem out loud first, and their scores went up by a full grade. "
             "At Penn, I'll take an Academically Based Community Service course and tutor in a West Philadelphia school."),
  free_vague=("When I volunteered, I noticed how good it feels to help others. So I want to keep making a difference. "
              "At Penn, I'll get involved in the community."),
  asks_cta_title="Not sure your community essay shows what your student gives Penn?",
  asks_cta_body=("That's the first thing I settle with your student: which priority fits their life, how it splits across the community "
                 "and school essays, and how to say it in 200 words."),
  skip=["Ben Franklin quotes.",
        "\"Penn Face\" or \"work hard, play hard.\"",
        "Wharton's ranking, if you aren't applying to Wharton.",
        "Rankings, admit rates, financial aid, or campus politics.",
        "Naming a professor whose work you've never read."],
  priorities=[
    dict(title="Classes that work with West Philadelphia", lenses="C (Campus + community) + U (Up top)",
      says=("Penn's Netter Center runs 80 to 90 Academically Based Community Service courses a year, with over 1,800 students, "
            "pairing Penn classes with West Philadelphia schools and groups. Penn's April 2026 plan also calls for "
            "\"making it easier for nonprofits, government, and industry to engage with Penn.\""),
      sources=[("Penn Netter Center: ABCS courses", "https://www.nettercenter.upenn.edu/abcs-courses"),
               ("Penn Today: Penn Forward, turning vision into action (April 2026)", "https://penntoday.upenn.edu/news/penn-forward-turning-vision-action-jameson")],
      tells="Penn wants students whose learning and community work feed each other.",
      one="I learn the most when my schoolwork helps someone outside the classroom.",
      fit="you tutor, coach, translate, work or volunteer somewhere, and you've learned something real from it.",
      extra="the community essay first. It also fits the College, Nursing and Engineering questions.",
      skipif="your only service is required hours you don't care about.",
      act_look="tutoring, coaching, a job, a community group, a family responsibility, or a project you did with a local group.",
      act_yes=["Tutored 12 3rd graders in math at my library for 2 years", "Built a website for a food pantry that now gets 300 visits a month"],
      act_no="\"100 hours at the food bank\" alone. Hours aren't the match. What you learned and changed is.",
      ess_look="a time helping someone taught you something a class couldn't.",
      bulbs=["Who outside your school counts on you every week?", "What did a kid you helped teach you?",
             "Which of your classes would you take into your community, if you could?"],
      moment=("My 3rd grader could do the math. She just couldn't read the problem.", "I'm passionate about giving back."),
      proof=("I started reading each problem out loud first, and my group's scores went up a full grade by May.", "I've volunteered over 100 hours."),
      there=("At Penn, I'll take an ABCS course and tutor in a West Philadelphia school because I care how kids learn to read math. I want to take it further: study education so more teachers can do this.",
             "Penn has a vibrant community.")),
    dict(title="Hands-on learning and networks for everyone", lenses="U (Up top) + N (News + money)",
      says=("In April 2026, Penn named \"Penn Experience\" one of 9 top initiatives: \"expanded experiential learning,\" "
            "\"stronger networks within and beyond Penn,\" and \"new programs that level the playing field for learning and career advancement.\""),
      sources=[("Penn Today: Penn Forward, turning vision into action (April 2026)", "https://penntoday.upenn.edu/news/penn-forward-turning-vision-action-jameson")],
      tells="Penn wants students who learn by doing and who'll use every door Penn opens, even if no one in their family has opened one before.",
      one="I learn by doing, and I go find the doors no one opened for me.",
      fit="you've learned by doing: a job, an internship, a business, a build, research or a family business.",
      extra="the school essay, especially Wharton, Nursing and Engineering.",
      skipif="your only link is \"Penn has a great alumni network.\"",
      act_look="a job, an internship, shadowing, a business, research, a family business or anything you learned on the job.",
      act_yes=["Worked 20 hours a week at my family's restaurant and redid its menu prices", "Cold-emailed 15 nurses and shadowed 2 of them"],
      act_no="\"Interested in business.\" Interest isn't the match. Something you tried is.",
      ess_look="a time you learned more by doing something than you ever did in class.",
      bulbs=["What did a job teach you that school never did?", "Who did you reach out to first, without anyone telling you to?",
             "What door would you open for the next kid like you?"],
      moment=("At 15, I found out my family's restaurant lost money on its best seller.", "I've always been interested in business."),
      proof=("I priced every ingredient, changed 6 menu prices, and we made $900 more the next month.", "I'm a hard worker and a fast learner."),
      there=("At Wharton, I'll study how small restaurants price food because I've seen what one bad number costs a family. I want to take it further: help family businesses like ours grow.",
             "Penn will give me a great network.")),
    dict(title="AI that serves people", lenses="N (News + money) + U (Up top)",
      says=("\"Penn AI\" is one of Penn's 9 top initiatives, meant to make Penn \"a national leader in this space.\" "
            "Penn Engineering launched the first Ivy League undergraduate degree in AI, with courses on \"how to align AI with our social values.\""),
      sources=[("Penn Today: Penn Forward, turning vision into action (April 2026)", "https://penntoday.upenn.edu/news/penn-forward-turning-vision-action-jameson"),
               ("Penn Today: First Ivy League undergraduate degree in AI (Feb 2024)", "https://penntoday.upenn.edu/news/penn-engineering-launches-first-ivy-league-undergraduate-degree-artificial-intelligence")],
      tells="Penn wants students who build or use AI to help real people, and who care whether it's fair.",
      one="I use technology to help people, and I care whether it treats them fairly.",
      fit="you used code, data or a tool to help someone, or you caught a tool treating people unfairly.",
      extra="the Engineering question, and the College or Wharton question if your interest crosses into tech.",
      skipif="your only link is \"I'm interested in AI.\"",
      act_look="coding, robotics, data projects, apps, research, or any project where you tested a tool on real people.",
      act_yes=["Built an app that reads bus times out loud for my grandpa", "Tested 3 face filters and found 2 failed on darker skin"],
      act_no="\"Coding club member.\" Knowing how to code isn't the match. Who it helped, or who it failed, is.",
      ess_look="a time a tool worked for some people and not others, and what you did about it.",
      bulbs=["Who did your code or project help, by name?", "When did a tool or app fail someone you know?",
             "What would you build if it had to work for your grandparents?"],
      moment=("My grandpa missed 3 buses in a week because he couldn't read the app.", "I'm passionate about AI and technology."),
      proof=("I built a simple app that reads the next bus time out loud. 20 people at his senior center use it now.", "I've taught myself 3 coding languages."),
      there=("At Penn Engineering, I'll study AI because I want tools that work for people like my grandpa. I want to take it further: test new apps with older users before they launch.",
             "Penn has a great AI program.")),
    dict(title="Working with partners outside the university", lenses="U (Up top) + L (Language it repeats)",
      says=("Another of Penn's 9 initiatives, \"Penn Partners for Impact,\" is about \"making it easier for nonprofits, government, and industry to engage with Penn.\""),
      sources=[("Penn Today: Penn Forward, turning vision into action (April 2026)", "https://penntoday.upenn.edu/news/penn-forward-turning-vision-action-jameson")],
      tells="Penn wants students who can work with people outside school: a nonprofit, a city office or a company.",
      one="I already know how to work with grown-up partners outside school, and I get things done with them.",
      fit="you worked with a nonprofit, a city or town office, a business or a hospital on something real.",
      extra="the school essay for Wharton, the College and Nursing. It also fits the community essay.",
      skipif="your only partner is a school club.",
      act_look="a project with a nonprofit, a city council, a local business, a hospital, a museum or a library.",
      act_yes=["Got my town council to add 2 crosswalks after my traffic count", "Ran social media for a local nonprofit; signups up 40%"],
      act_no="\"Interned somewhere\" with no result. Being there isn't the match. What you got done together is.",
      ess_look="a time you worked with adults outside school to get something done.",
      bulbs=["What adult outside school did you work with as an equal?", "What did you get a city, business or nonprofit to change?",
             "Who would you pitch an idea to, if you could?"],
      moment=("I counted 412 cars in an hour outside my little brother's school.", "I want to make an impact on the world."),
      proof=("I brought the count to our town council twice. They added 2 crosswalks in the spring.", "I've always been a leader."),
      there=("At Penn, I'll study Urban Studies in the College because I want to keep working with cities on real problems. I want to take it further: help towns use data to keep kids safe.",
             "Penn has many partnerships.")),
  ]),
dict(
  slug="harvard", name="Harvard", key="e990a583", deadline="Jan 1",
  pay27="#pending",  # swap in the Harvard $27 PayPal link once Amanda creates it. Until then Harvard isn't built.
  prompt_note=("Harvard has no Why Harvard essay. Instead, it asks 5 short questions, 150 words at most each: "
               "how your life experiences will help you contribute to Harvard, a time you strongly disagreed with someone, "
               "the activities, jobs, travel or family responsibilities that shaped you, how you hope to use your Harvard education, "
               "and the top 3 things your roommates might like to know about you. "
               "The cards below help you write 3 sentences: a moment, a proof, and what you'll do at Harvard. "
               "Use the \"At Harvard, I'll\" sentence in question 1 or question 4. Leave it out of the other 3."),
  homework=("Write the numbers 1 to 5 down a page. Next to each, write 1 true story from your life. "
            "If the same story shows up twice, pick a new one. Harvard gives you 5 chances to show 5 sides of you."),
  free_good=("When my sister stopped driving Grandma to the doctor, I thought she was being lazy. "
             "So I asked, and she told me she was scared to drive at night. I took nights, and she took mornings. "
             "At Harvard, I'll ask one more question before I decide someone is wrong."),
  free_vague=("When I disagreed with my friend, I learned that everyone's opinion matters. "
              "At Harvard, I'll meet people from all over the world."),
  asks_cta_title="Not sure which story goes with which of Harvard's 5 questions?",
  asks_cta_body=("That's the first thing I settle with your student: 5 questions, 5 different stories, and which hidden priority each one should show."),
  skip=["\"Harvard is the best\" or anything about prestige or rankings.",
        "Widener Library, the Yard, \"Veritas\" or Legally Blonde.",
        "Famous alumni, or a professor whose work you've never read.",
        "Admit rates, financial aid, or Harvard in the news.",
        "A hot-button political fight, picked to look brave, for the disagreement question.",
        "3 jokes for your roommates with nothing true underneath."],
  priorities=[
    dict(title="Disagreeing well", lenses="L (Language it repeats) + K (Key numbers: who it admits and how)",
      says=("Harvard says it changed its admissions process to value students who can \"engage constructively with different perspectives, show empathy.\" "
            "Everyone on the Harvard College admissions committee took training on it in September 2025. And 1 of the 5 questions asks about a time you \"strongly disagreed with someone.\""),
      sources=[("Harvard: Admissions and early student experiences (updated Nov 2026)", "https://www.harvard.edu/task-force-on-antisemitism/admissions-and-early-student-experiences/"),
               ("Harvard College: Intellectual Vitality", "https://intellectualvitality.college.harvard.edu/"),
               ("Harvard's 2026-27 questions (PDF)", "https://college.harvard.edu/sites/default/files/2026-08/Harvard_FY_supplement_2026-2027.pdf")],
      tells="Harvard wants students who can disagree without trying to win.",
      one="I listened to someone I disagreed with, and something changed because I did.",
      fit="you changed your mind, even a little, or helped 2 sides get something done.",
      extra="question 2, the disagreement question. It can also fit question 1.",
      skipif="your story ends with you proving the other person wrong.",
      act_look="a team, a job, a group project, student government, debate, a shared bedroom, or a family decision.",
      act_yes=["Split driving Grandma with my sister after we argued about it", "Got 2 halves of the band to agree on 1 set list"],
      act_no="\"Debate team, 3 years.\" Winning an argument isn't the match. Learning from one is.",
      ess_look="a time you thought you were right, asked a question, and found out there was more to it.",
      bulbs=["Who do you argue with but still love?", "When did 1 question change how you saw someone?",
             "What did you used to believe that you don't anymore?"],
      moment=("My sister stopped driving Grandma to the doctor, and I thought she was being lazy.", "I've always respected other people's opinions."),
      proof=("I asked her why. She was scared to drive at night. So I took nights, she took mornings, and Grandma hasn't missed a visit in 8 months.", "I learned that everyone's opinion matters."),
      there=("At Harvard, I'll bring that habit to my first-year writing class: ask one more question before I decide someone is wrong. I want to take it further: help my dorm solve fights the way my sister and I did.",
             "Harvard's diverse community will open my mind.")),
    dict(title="Using AI, with your own judgment in charge", lenses="U (Up top) + N (News + money)",
      says=("On the first day of fall classes in 2026, Harvard's president talked about how fast AI is speeding up research. "
            "Harvard's own news site summed up his message: AI is a powerful tool, and human intelligence and values stay in charge. "
            "The student newspaper also reports that AI training became required in first-year writing classes in spring 2026."),
      sources=[("Harvard Gazette: Garber at Morning Prayers (Sept 2026)", "https://news.harvard.edu/gazette/story/2026/09/our-university-is-at-its-heart-an-affirmation-of-humanity/"),
               ("Harvard President: Remarks from Morning Prayers 2026", "https://www.harvard.edu/president/speeches/2026/remarks-from-morning-prayers-2026/"),
               ("The Harvard Crimson, student newspaper: AI training in first-year writing (April 2026)", "https://www.thecrimson.com/article/2026/4/23/expository-writing-ai/")],
      tells="Harvard wants students who use new tools and still think for themselves.",
      one="I use new tools, I check their work, and the thinking is mine.",
      fit="you used AI or another tool on something real and caught where it was wrong.",
      extra="question 4, how you'll use your education. It can also fit question 3 if it's a real activity.",
      skipif="your only link is \"AI will change the world.\"",
      act_look="coding, research, a club, a job, a small business, or any project where you checked a tool's work.",
      act_yes=["Checked a clinic's AI-translated flyers by hand and fixed 11 mistakes", "Built a schedule tool for my job, then kept the parts people did better"],
      act_no="\"Uses AI to study.\" Using it isn't the match. Catching it, or choosing not to use it, is.",
      ess_look="a time the fast answer was wrong, or a time you did something the slow way on purpose.",
      bulbs=["When did a tool get something wrong that you knew was right?", "What do you refuse to let a computer do for you?",
             "Who would get hurt if no one checked the answer?"],
      moment=("My aunt read \"once a day\" on her pills. In Spanish, \"once\" means 11.", "I'm fascinated by artificial intelligence."),
      proof=("Her clinic used AI to translate its flyers. I checked all 6 by hand, found 11 mistakes, and now 2 of us read every page before it prints.", "I'm very good with technology."),
      there=("At Harvard, I'll study computer science and language together because I care what happens when a machine gets 1 word wrong. I want to take it further: build health tools my aunt can trust.",
             "Harvard is a leader in AI.")),
    dict(title="Chasing a big science question", lenses="N (News + money)",
      says=("In September 2026, Harvard launched a $150 million research plan. It names neuroscience, immunology, quantum, artificial intelligence, and energy and climate. "
            "That money is for faculty, but students do research too: the Harvard College Research Program helps pay for undergraduate projects in every major."),
      sources=[("Harvard Gazette: $150 million research initiative (Sept 2026)", "https://news.harvard.edu/gazette/story/2026/09/harvard-launches-150-million-research-initiative/"),
               ("Harvard College Research Program", "https://uraf.harvard.edu/hcrp")],
      tells="If your student already chases questions in one of these fields, it lines up with where Harvard is putting its money right now.",
      one="I have a question I can't let go of, and I've already started on it.",
      fit="you asked your own question in one of these fields and did something to answer it.",
      extra="question 4. Put the project itself in your activities list or question 3.",
      skipif="you aren't into these fields. That's fine. Don't fake it. The other 5 priorities fit any major.",
      act_look="science fair, a lab, a long paper, a coding project, a garden, a weather log, or a health question in your family.",
      act_yes=["Logged my grandpa's sleep and memory for 90 days", "Measured how hot 14 bus stops get in July"],
      act_no="\"Attended a summer science program.\" Being there isn't the match. Your own question is.",
      ess_look="a question that started at home, at work or outside, and kept going after the assignment was over.",
      bulbs=["What question do you look up when no one assigned it?", "What's happening to someone you love that science can't explain yet?",
             "What have you measured, counted or tracked just to find out?"],
      moment=("My grandpa forgot my name on a Tuesday and remembered it on Wednesday. I wanted to know why.", "I've always loved science."),
      proof=("I logged his sleep and his memory for 90 days. His worst days came after his worst nights, and his doctor changed when he takes his medicine.", "I've taken every science class at my school."),
      there=("At Harvard, I'll study neuroscience and apply to the Harvard College Research Program because I want to keep asking about sleep and memory. I want to take it further: help families like mine know what to watch for.",
             "Harvard has world-class labs.")),
    dict(title="What you bring to the people you live with", lenses="L (Language it repeats) + C (Campus + community)",
      says=("2 of Harvard's 5 questions are about other people: how your life will help you \"contribute to Harvard,\" "
            "and the \"Top 3 things your roommates might like to know about you.\""),
      sources=[("Harvard's 2026-27 questions (PDF)", "https://college.harvard.edu/sites/default/files/2026-08/Harvard_FY_supplement_2026-2027.pdf")],
      tells="Harvard is picking roommates and neighbors, not just students.",
      one="Here's the specific way I make a place better for the people in it.",
      fit="there's 1 small thing you do that people would miss if you stopped.",
      extra="question 5, the roommate question, and question 1.",
      skipif="your only link is \"I'm a people person.\"",
      act_look="cooking, rides, a group chat you run, a house rule you made up, a team tradition, or taking care of family.",
      act_yes=["Make soup for 6 every Sunday, and anyone can come", "Run the group chat that actually gets plans made"],
      act_no="\"Friendly and outgoing.\" A trait isn't the match. A thing you do every week is.",
      ess_look="a habit, a joke, a food or a rule that only the people who live with you know about.",
      bulbs=["What would your family miss most the week after you leave?", "What do people always come to you for?",
             "What's a rule you made up that stuck?"],
      moment=("The first Sunday after my parents split up, no one knew what to do about dinner. So I made soup.", "I love being around people."),
      proof=("I've made it every Sunday for 2 years. It started with 3 bowls. Now it's 6, and 2 of them are neighbors.", "I'm a great friend and a good listener."),
      there=("At Harvard, I'll make soup for my floor on Sundays because I know what it's like when no one's sure where to sit. I want to take it further: make it the night anyone can knock.",
             "I can't wait to make lifelong friends at Harvard.")),
    dict(title="Leading where no one gives you a title", lenses="K (Key numbers: who it admits and how)",
      says=("In fall 2025, Harvard College updated its admissions process to say that leadership in a faith community is valued the same as other kinds of leadership. "
            "And question 3 puts jobs and family responsibilities right next to activities."),
      sources=[("Harvard: Admissions and early student experiences (updated Nov 2026)", "https://www.harvard.edu/task-force-on-antisemitism/admissions-and-early-student-experiences/"),
               ("Harvard's 2026-27 questions (PDF)", "https://college.harvard.edu/sites/default/files/2026-08/Harvard_FY_supplement_2026-2027.pdf")],
      tells="Leading at home, at work or in a faith community counts. You don't need to be president of a club.",
      one="People count on me, and something is different because I led.",
      fit="people depend on you somewhere that never shows up as a school title.",
      extra="question 3 and your activities list.",
      skipif="you'd only be listing titles you already have in your activities list.",
      act_look="a job, raising siblings, a family business, a church, mosque, temple or synagogue, translating, or coaching little kids.",
      act_yes=["Train every new hire at the grocery store, 9 so far", "Run the nursery at my church so 12 parents can sit in the service"],
      act_no="\"President of 3 clubs.\" A title isn't the match. What changed because of you is.",
      ess_look="a time someone handed you a job no one else wanted, and you made it work better.",
      bulbs=["Who would call you first if something went wrong?", "What do you run that no one voted you into?",
             "What works better now than before you got there?"],
      moment=("On my 3rd week at the grocery store, the new cashier cried in the break room.", "I've always been a natural leader."),
      proof=("I wrote her a 1-page cheat sheet. My manager now gives it to everyone, and I've trained 9 people with it.", "I've held many leadership positions."),
      there=("At Harvard, I'll look for the jobs that need someone to show up every week, because that's where I do my best work. I want to take it further: make the first month easier for whoever comes next.",
             "I will be a leader on campus.")),
    dict(title="Turning what you learn into service", lenses="C (Campus + community)",
      says=("Harvard College's Mindich Program offers courses that mix classwork with real community work. "
            "Harvard is also home to the Phillips Brooks House Association, a service group run by students."),
      sources=[("Harvard: Mindich Program in Engaged Scholarship", "https://engagedscholarship.fas.harvard.edu/about"),
               ("Harvard College: Public service", "https://publicservice.fas.harvard.edu/public-service-harvard-college")],
      tells="Harvard likes students who use what they learn to help real people.",
      one="I learned something, and I used it to help someone.",
      fit="you can name who you helped and what changed for them.",
      extra="question 4. It can also fit question 3.",
      skipif="your only service is required hours you don't care about.",
      act_look="tutoring, a community group, a job, helping neighbors, or a class project that left the classroom.",
      act_yes=["Used my statistics class to show the food bank its busiest hours", "Taught 5 neighbors to spot scam texts"],
      act_no="\"100 volunteer hours.\" Hours aren't the match. What changed is.",
      ess_look="a time something from school turned out to be useful to someone outside it.",
      bulbs=["Which class have you actually used outside school?", "Who is better off because you knew how to do something?",
             "What problem near you could a class help fix?"],
      moment=("At the food bank, 40 people stood in line on Tuesdays and no one came on Thursdays.", "I'm passionate about giving back."),
      proof=("I used what I learned in statistics to chart 10 weeks of visits. They moved 4 volunteers to Tuesdays, and the wait dropped from 50 minutes to 20.", "I've volunteered over 100 hours."),
      there=("At Harvard, I'll take a Mindich engaged scholarship course because I want my classes to leave the classroom. I want to take it further: help small food banks use their own numbers.",
             "Harvard will help me change the world.")),
  ]),
]

NEXT_UP = ["Harvard", "Northwestern", "Brown", "Syracuse", "USC", "Purdue", "Michigan"]
# Colleges without a real PayPal link aren't built or listed as ready yet.
PENDING = [c["name"] for c in COLLEGES if c["pay27"].startswith("#")]
COLLEGES = [c for c in COLLEGES if not c["pay27"].startswith("#")]
NEXT_UP = PENDING + [n for n in NEXT_UP if n not in PENDING]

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
.savebar{background:var(--yellow);color:var(--ink);border-bottom:3px solid var(--ink);padding:14px 16px;text-align:center}
.savebar p{margin:4px auto;max-width:640px}.savebar-t{font-weight:800;font-size:18px}.savebar-s{font-size:15px}
.savebar-b{display:flex;gap:10px;justify-content:center;flex-wrap:wrap;margin:10px 0 6px}
.savebtn{font:inherit;font-weight:800;font-size:16px;background:var(--cobalt);color:#fff;text-decoration:none;border:2px solid var(--ink);border-radius:12px;padding:10px 16px;box-shadow:3px 3px 0 var(--ink);cursor:pointer}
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
@media print{.banner,.savebar,.btn,.copy,nav{display:none}}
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
    work = f'<a class="btn second" data-plan href="{PAY_249}" target="_blank" rel="noopener"><span>College Plan · $249</span><small>Research + exactly what to write + my feedback</small></a>'
    if not c:
        work = '<a class="btn second" href="/essays/#cplan"><span>College Plan · from $249</span><small>Research + exactly what to write + my feedback</small></a>'
    plan_btn = (f'<a class="btn" data-plan href="{PAY_249}" target="_blank" rel="noopener"><span>College Plan · $249</span><small>First college, every essay included. $149 for each added one</small></a>' if c else
                '<a class="btn" href="/essays/#cplan"><span>College Plan · from $249</span><small>Pick your college and see your price</small></a>')
    note = f'<span data-plan-note>{plan_note(c)}</span></p><p style="color:#fff;font-size:14px;margin:0">' if c else HUB_NOTE + " "
    price = '<span data-plan-price>$249</span>' if c else 'from $249'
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
        custom = (f'<a class="btn yellow" href="{PAY_CUSTOM}" target="_blank" rel="noopener"><span>Need a different college? · $27</span>'
            '<small>Type the college at checkout. I\'ll get it done within 24 hours of payment.</small></a>')
        out.append(f'<section id="colleges"><p class="kicker">Pick your college</p><h2>Which college?</h2>{cards}{custom}'
            '<p class="fine"><b>1 priority free, full page not ready yet:</b> <a href="/hidden-priorities/harvard/">Harvard</a> (Jan 1) · <a href="/hidden-priorities/northwestern/">Northwestern</a> (Jan 4) · <a href="/hidden-priorities/brown/">Brown</a> (Jan 5)</p>'
            f'<p class="fine">Questions first? '
            f'<a href="{IG}" target="_blank" rel="noopener">DM me on Instagram</a> or email <a href="mailto:{EMAIL}">{EMAIL}</a>.</p></section>')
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
    out.append('<section id="options"><p class="kicker">After you unlock it</p><h2>Want it done right? Get a College Plan.</h2>'
        '<div class="rec"><span class="badge">MY RECOMMENDATION</span><h3 style="margin:10px 0 4px;color:#fff;font-size:24px">College Plan · ' + ('<span data-plan-price>$249</span>' if c else '$249') + '</h3>'
        '<p style="color:#fff">Writing now or already have a draft: this is the one.</p><ol>'
        '<li>I research your college\'s hidden priorities.</li>'
        '<li>I study your student: resume, Common App essay, activities list, brag sheet. Anything you have.</li>'
        '<li>I tell them exactly what to write: which moments from their life to use, and which to leave out.</li>'
        '<li>They write it in their own words. (Already have a draft? I tell you what to keep and what to swap.)</li>'
        '<li>I review every line in Google Doc comments, 1 full round: what to change, and what not to change.</li></ol>' + plan_btn +
        f'<p style="color:#fff;font-size:14px;margin:0">{note}Want a second look after they revise? Add a $79 Revision Check. Bought the $27 unlock first? Email me when you book and I\'ll credit the $27 back.</p>'
        + tq("nina2") + tq("azuree") + '</div>'
        '<table><tr><th></th><th>Unlock<br>$27</th><th>Feedback only<br>$49 an essay</th><th class="win">College Plan<br>' + price + '</th></tr>'
        '<tr><td>Your college\'s hidden priorities</td><td>✓</td><td>✕</td><td class="win">✓</td></tr>'
        '<tr><td>I study your student\'s whole file</td><td>✕</td><td>✕</td><td class="win">✓</td></tr>'
        '<tr><td>A plan for exactly what to write</td><td>✕</td><td>✕</td><td class="win">✓</td></tr>'
        '<tr><td>Feedback on the draft</td><td>✕</td><td>Top 3 fixes</td><td class="win">Every line</td></tr>'
        '<tr><td>What NOT to change</td><td>✕</td><td>✕</td><td class="win">✓</td></tr></table>'
        + tq("nina1") + '<p class="fine"><a href="/essays/sample/">See a sample College Plan first →</a> Jordan is a made-up student applying to Duke.</p><p class="fine">Write it yourself: the fill-in page comes with your $27 unlock.</p>'
        f'<p class="fine"><b>Feedback only · $49 an essay, $19 a short answer:</b> already wrote it? I read the draft, rank the 3 biggest fixes and mark it Ready to submit, Needs a fix or Needs a rethink. Never more than $149 per college. It does not include college research or matching to your student\'s activities. <a href="/essays/#fb">Get feedback only →</a></p></section>')
    any_college = (f"Each college gets its own research before it goes on sale. Ready now: {', '.join(x['name'] for x in COLLEGES)}. "
                   f"Free priorities are also up for Harvard, Northwestern and Brown. Need a different one? Order it for $27 under \"Which college?\" on the main Hidden Priorities page, type the college at checkout, and I'll get it done within 24 hours of payment.")
    faqs = [("Does it work for any college?", any_college),
            ("How fast does it come?", "Right away. After you pay, PayPal sends you straight to your college's page. Bookmark it. I also email you the link, and if you ever lose it, email me and I'll resend it."),
            ("Will you write the essay?", "No. The student writes it. I never do. With a College Plan, I tell them exactly what to write about and review every line."),
            ("Can we use AI with it?", "Use it to check spelling, not to write. AI drafts come out generic, and generic is the opposite of what this page is for."),
            ("More than one college?", "Unlock each college on its own page. Or choose a College Plan: $249 for your first college, then $149 for each one after that. Booking within 5 days of a deadline? The first college is $349, and message me before you add more. Every essay that college asks for is included, and you pick how many colleges at checkout. Special programs, like BS/MD or honors, may have extra essays. I'll tell you the price before you pay."),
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
            '<a class="btn second" href="/essays/#cplan"><span>College Plan · from $249</span><small>Research + exactly what to write + my feedback</small></a>'
            '<p class="fine"><a href="#options">Already have a draft? See your options ↓</a></p>' + BIO + '</section>')
    return h + '<main class="wrap">' + hero + evergreen_body(None) + '</main>' + footer() + parent_note_js(url) + "</body></html>\n"

C7_CSS = """<style>
.tiers{margin:14px 0}
.tier{border-radius:14px;padding:12px 14px;margin:8px 0;border:1px solid var(--line);background:var(--paper)}
.tier h3{font-size:16px;margin:0 0 8px}
.tier ul{list-style:none;margin:0;padding:0;display:flex;flex-wrap:wrap;gap:6px}
.tier li{background:#fff;border-radius:8px;padding:4px 10px;font-size:15px;font-weight:600}
.tier.very{background:#FFE98A;border:2px solid var(--ink)}
.tier.very li.star{flex-basis:100%;background:var(--ink);color:#fff;font-size:19px;font-weight:800;padding:8px 12px}
.tier.imp{background:#BFF0D5}.tier.con{background:#E0D8FF}
.tier.not li{color:var(--soft);text-decoration:line-through}
</style>"""

def c7_section(c):
    """How much the essay counts: the school's own CDS C7 ratings, in the highlighter colors from Amanda's printouts."""
    r = c.get("c7")
    if not r: return ""
    def tier(cls, label, items, star=None):
        chips = "".join(f'<li{" class=star" if i == star else ""}>{"✍️ " if i == star else ""}{e(i)}</li>' for i in items)
        return f'<div class="tier {cls}"><h3>{label}</h3><ul>{chips}</ul></div>'
    n = e(c["name"])
    return (f'<section id="essay">{C7_CSS}<p class="kicker">Why your essay matters</p>'
            f'<h2>{n} rates your essay <span class="hl">"very important."</span></h2>'
            f'<p>That\'s {n}\'s top rating. Your GPA is 1 level down.</p>'
            '<div class="tiers">' + tier("very", "Very important", r["very"], "Application essay") + tier("imp", "Important", r["important"])
            + tier("con", "Considered", r["considered"]) + tier("not", "Not considered", r["not_considered"]) + '</div>'
            f'<p class="fine">From the data: <a href="{r["url"]}" target="_blank" rel="noopener">{n} Common Data Set {r["year"]}, section C7 🔗</a></p>'
            f'<p><b>What it means for you:</b> {e(r["why"])} Start with the free priority at the top of this page.</p></section>')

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
            f'<div class="starter"><b>Try it tonight:</b> "When I ___, I noticed ___. So I ___. At {e(c["name"])}, I\'ll ___."</div>'
            + (f'<p style="margin-top:10px"><b class="good">✔ Like this:</b> "{e(c["free_good"])}"</p><p><b class="bad">✘ Too vague:</b> "{e(c["free_vague"])}"</p>' if c.get("free_good") else '')
            + '</div>'
            f'<p style="margin-top:16px"><b>That\'s 1 of {n}.</b> Your full {e(c["name"])} research has the other {n-1}, each with a step-by-step card, plus what to leave out and your fill-in page.</p>'
            + locks +
            f'<a class="btn" href="{c["pay27"]}" target="_blank" rel="noopener"><span>Unlock all of {e(c["name"])}\'s priorities · $27</span><small>Instant: you go straight to your page after you pay</small></a>'
            f'<a class="btn second" data-plan href="{PAY_249}" target="_blank" rel="noopener"><span>Want me to match them to your student? College Plan · $249</span><small>Research + exactly what to write + my feedback</small></a>'
            f'<p class="fine"><span data-due-line>{e(c["name"])} is due {e(c["deadline"])}.</span> <a href="#options">Already have a draft? See your options ↓</a></p>' + BIO + '</section>')
    return dated(h, c) + '<main class="wrap">' + hero + c7_section(c) + evergreen_body(c) + '</main>' + footer() + parent_note_js(url) + PLAN_JS + "</body></html>\n"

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
            f'<a class="btn second" data-plan href="{PAY_249}" target="_blank" rel="noopener"><span>College Plan · $249</span><small>Your $27 comes off: email me when you book</small></a></aside>')

def save_bar(url, name):
    """Top-of-page bar on every paid page: how to get back here later."""
    mail = ("mailto:?subject=" + urllib.parse.quote(f"My {name} Hidden Priorities page")
            + "&body=" + urllib.parse.quote("Here's my page: " + url))
    return ('<div class="savebar"><p class="savebar-t">🔖 Save this page now so you can come back to it anytime.</p>'
            '<p class="savebar-s">On a phone: tap Share, then <b>Add Bookmark</b> or <b>Add to Home Screen</b>. '
            'On a computer: press <b>Ctrl+D</b> (<b>Cmd+D</b> on a Mac).</p>'
            '<div class="savebar-b"><button type="button" class="savebtn" id="copylink">Copy my link</button>'
            f'<a class="savebtn" href="{e(mail)}">Email it to myself</a></div>'
            '<p class="savebar-s">I\'ll email you this link within 15 minutes. If it\'s not there, check spam or Promotions. Your notes save on this device only.</p></div>'
            "<script>(function(){var b=document.getElementById('copylink');if(!b)return;b.addEventListener('click',function(){"
            f"var u='{url}';function ok(){{b.textContent='Copied ✓';}}"
            "if(navigator.clipboard){navigator.clipboard.writeText(u).then(ok,function(){prompt('Copy your link:',u);});}"
            "else{prompt('Copy your link:',u);}});})();</script>")

def unlocked(c):
    url = f"{BASE}hidden-priorities/{c['slug']}/unlocked-{c['key']}/"
    n = len(c["priorities"])
    h = head(f"Your {c['name']} hidden priorities · Ms Sweeney Says", f"{c['name']}'s hidden priorities, unlocked.", url, noindex=True)
    o = [save_bar(url, c["name"]) + '<main class="wrap">']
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
             + cta("Next step, with me", c.get("asks_cta_title", f"Not sure which {c['name']} college fits, or what its essay really wants?"),
                   c.get("asks_cta_body", f"That's the first thing I settle with your student: which college inside {c['name']} to write for, what its prompt is really asking, and which priority to lead with."))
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
             '1 check = build the whole essay on it. 0 checks = <a href="#next">that\'s what a College Plan is for</a>.</div>'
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
            + cta("Next step, with me", *[x.format(name=c["name"], n3=3 * n) for x in PRIORITY_CTA[-1 if i == n - 1 else i % 3]])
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
             '<div class="rec"><span class="badge">MY RECOMMENDATION</span><h3 style="margin:10px 0 4px;color:#fff;font-size:22px">College Plan · $249</h3>'
             '<p style="color:#fff">I study your student\'s whole file, tell them exactly what to write, and review every line in Google Doc comments, including what NOT to change. '
             'You already paid $27 for this page: email me when you book and I\'ll credit it back.</p>'
             f'<a class="btn" data-plan href="{PAY_249}" target="_blank" rel="noopener"><span>College Plan · $249</span><small>First college, every essay included. $149 for each added one</small></a></div>'
             f'<p class="fine"><b>College Plan:</b> <span data-plan-note>{plan_note(c)}</span></p><p class="fine"><b>Already wrote it?</b> Feedback only is $49 an essay and $19 a short answer: the 3 biggest fixes and a label, Ready to submit, Needs a fix or Needs a rethink. It does not include college research or matching to your student. <a href="/essays/#fb">Get feedback only →</a></p>'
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
    return dated(h, c) + "\n".join(o) + '</main>' + footer() + js + PLAN_JS + "</body></html>\n"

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
