"""Builds the website into docs/. Run: python build.py   (standard library only)

1. Replace the values in DETAILS (delete a key from PLACEHOLDERS once its value is real).
2. When PLACEHOLDERS is empty, set LIVE = True. That removes the draft bar and lets Google index the site.
"""
import html
import json
import re
from datetime import date
from pathlib import Path

LIVE = False
SITE_URL = "https://jvdwest.github.io/dr-cobus-moolman"  # no trailing slash

OPENS, CLOSES = "08:00", "16:30"
DETAILS = {
    "phone": "021 000 0000",
    "email": "rooms@example.com",
    "hospital": "Example Hospital",
    "street": "Suite 000, 1 Example Street",
    "suburb": "Cape Town",
    "postcode": "8001",
    "hours": f"Monday to Friday, {OPENS} to {CLOSES}",
    "degrees": "Degrees and fellowships to be confirmed",
    "hpcsa": "MP 0000000",
    "practice_no": "0000000",
}
PLACEHOLDERS = {*DETAILS, "photo", "site_url"}
PHOTO = "doctor-placeholder.webp"
REVIEWED = "Not yet reviewed by Dr Moolman"  # e.g. "Reviewed by Dr Moolman, January 2027"

OUT = Path(__file__).parent / "docs"
NAME, FULL = "Dr Cobus Moolman", "Dr Willem Jacobus (Cobus) Moolman"
PAPER = "https://doi.org/10.2106/JBJS.19.00664"
if LIVE and PLACEHOLDERS:
    raise SystemExit(f"Not building a live site: these are still placeholders: {sorted(PLACEHOLDERS)}")


def d(key):
    v = html.escape(DETAILS[key])
    return f'<span class="ph" title="Placeholder">{v}</span>' if key in PLACEHOLDERS else v


TEL = "tel:+27" + re.sub(r"\D", "", DETAILS["phone"])[1:]
MAILTO = "mailto:" + DETAILS["email"]
ADDRESS = f"{DETAILS['hospital']}, {DETAILS['street']}, {DETAILS['suburb']}, {DETAILS['postcode']}"
MAP = "https://www.google.com/maps/search/?api=1&amp;query=" + re.sub(r"[ ,]+", "+", ADDRESS)

PRACTICE = {
    "@type": ["Physician", "MedicalBusiness"], "@id": f"{SITE_URL}/#practice", "name": f"{NAME}, Orthopaedic Surgeon",
    "url": f"{SITE_URL}/", "image": f"{SITE_URL}/assets/share.jpg", "telephone": TEL[4:], "email": DETAILS["email"],
    "medicalSpecialty": ["https://schema.org/Musculoskeletal", "https://schema.org/Surgical"],
    "address": {"@type": "PostalAddress", "streetAddress": f"{DETAILS['hospital']}, {DETAILS['street']}",
                "addressLocality": DETAILS["suburb"], "addressRegion": "Western Cape",
                "postalCode": DETAILS["postcode"], "addressCountry": "ZA"},
    "areaServed": {"@type": "City", "name": "Cape Town"},
    "openingHoursSpecification": {"@type": "OpeningHoursSpecification", "opens": OPENS, "closes": CLOSES,
                                  "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]},
    "employee": {"@id": f"{SITE_URL}/#surgeon"},
}
SURGEON = {
    "@type": "Person", "@id": f"{SITE_URL}/#surgeon", "name": NAME, "honorificPrefix": "Dr",
    "givenName": "Willem Jacobus", "familyName": "Moolman",
    "alternateName": ["Willem Jacobus Moolman", "Cobus Moolman", "Dr WJ Moolman"], "jobTitle": "Orthopaedic surgeon",
    "url": f"{SITE_URL}/about/", "worksFor": {"@id": f"{SITE_URL}/#practice"},
    "knowsAbout": ["Hip replacement", "Knee replacement", "Femur fractures", "ACL and meniscus injuries"],
}
WEBSITE = {"@type": "WebSite", "@id": f"{SITE_URL}/#website", "url": f"{SITE_URL}/", "name": NAME, "inLanguage": "en-ZA"}

BUTTONS = f'<div class="actions"><a class="btn" href="{TEL}">Call the rooms</a><a class="btn quiet" href="{{r}}contact/">Address and directions</a></div>'


def canvas(view, r, extra=""):
    return (f'<img class="poster" src="{r}assets/leg-{view}.webp" alt="" width="1600" height="900" loading="lazy">'
            f'<canvas data-view="{view}" data-src="{r}assets/leg.bin" aria-hidden="true"></canvas>'
            f'<button id="motion" type="button" hidden>Pause animation</button>{extra}')


def visit(r, heading="Make an appointment"):
    return f"""<section class="visit band" aria-labelledby="visit"><img src="{r}assets/cape-town.webp" alt="Table Mountain seen across the bay in evening light" width="1800" height="900" loading="lazy">
<h2 id="visit">{heading}</h2>
<p>Call the rooms on {d("phone")} during office hours. If a doctor has referred you, have the referral letter and any X-rays or scans with you when you call.</p>
{BUTTONS.format(r=r)}</section>"""


# ---------------------------------------------------------------- pages
def sections(*items):
    return '<div class="band article">' + "".join(
        f"<section><h2>{h}</h2><div>{b}</div></section>" for h, b in items) + "</div>"


def faq(*qa):
    return "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in qa)


CONDITIONS = {
    "hip-replacement": dict(
        view="hip", nav="Hip", crumb="Hip replacement", kind="MedicalProcedure", thing="Hip replacement surgery",
        title="Hip Replacement Surgeon in Cape Town | Dr Cobus Moolman",
        desc="Hip pain and hip replacement in Cape Town: when surgery helps, what happens in theatre, recovery week by week and how long a new hip lasts.",
        h1="Hip pain and hip replacement in Cape Town",
        intro="Hip arthritis usually shows itself as pain in the groin, stiffness when you put on socks, and a limp by the end of the day. Many people manage it without surgery for years.",
        body=sections(
            ("Is it really the hip?", "<p>True hip joint pain is mostly felt in the groin or the front of the thigh, and sometimes only in the knee. Pain over the outside of the hip often comes from tendons, and pain in the buttock often comes from the lower back. An examination and a standing X-ray usually tell these apart.</p>"),
            ("Before surgery is considered", "<ul><li>Strength and mobility exercises, ideally guided by a physiotherapist</li><li>Losing weight, if you carry extra</li><li>Pain relief or anti-inflammatories that are safe for you</li><li>A walking stick, held in the hand opposite the sore hip</li><li>In selected cases, an injection into the joint</li></ul><p>A replacement becomes worth discussing when pain wakes you at night or keeps you from ordinary things despite these steps.</p>"),
            ("What happens in the operation", "<p>The worn ball at the top of the femur is removed and replaced with a metal or ceramic ball on a stem that sits inside the bone. The socket is lined with a new cup. The parts are fixed with bone cement, or have a rough surface that bone grows onto.</p><p>It usually takes one to two hours under a spinal or general anaesthetic.</p>"),
            ("Recovery", "<h3>First days</h3><p>Most people stand and walk with support on the day of surgery or the day after, and go home within a few days.</p><h3>First six weeks</h3><p>You move from crutches to a stick and then to walking unaided. Driving often resumes at around six weeks, once you can brake hard safely and are off strong painkillers.</p><h3>Three months and beyond</h3><p>Most daily activities are comfortable by three months. Strength can keep improving for a year.</p>"),
            ("Risks to weigh up", "<p>Hip replacement is a common operation, but it is a major one. Possible complications include infection, blood clots, dislocation, a difference in leg length, fracture, nerve injury, and wear or loosening that needs another operation later. Your own risk depends on your health, and should be discussed before you decide.</p>"),
            ("Common questions", faq(
                ("How long does a hip replacement last?", 'A 2019 review in The Lancet estimated that about 58% of hip replacements last 25 years. <a href="https://doi.org/10.1016/S0140-6736(18)31665-9">Read the study</a>.'),
                ("Am I too young or too old?", "There is no fixed age limit. Younger people are more likely to need a second operation in their lifetime. In older people, general health matters more than age."),
                ("Can I play sport afterwards?", "Walking, swimming, cycling and golf are usually fine. Ask before returning to running or contact sport.")))),
    ),
    "knee-replacement": dict(
        view="knee", nav="Knee", crumb="Knee replacement", kind="MedicalProcedure", thing="Knee replacement surgery",
        title="Knee Replacement Surgeon in Cape Town | Dr Cobus Moolman",
        desc="Knee arthritis and knee replacement in Cape Town: total and partial replacement, what to try first, recovery, risks and how long a new knee lasts.",
        h1="Knee arthritis and knee replacement in Cape Town",
        intro="A worn knee aches on stairs, swells after a long day and stiffens when you sit. Treatment starts with the simplest thing likely to help.",
        body=sections(
            ("What wears out", "<p>The ends of the femur and tibia are covered in smooth cartilage, with two menisci acting as cushions between them. In osteoarthritis the cartilage thins, the joint becomes inflamed, and the leg may slowly bow inwards or outwards.</p>"),
            ("What to try first", "<ul><li>Regular thigh and hip strengthening, which has good evidence behind it</li><li>Weight loss, because each kilogram you lose takes several off the knee with every step</li><li>Anti-inflammatory gel or tablets, if they are safe for you</li><li>A brace or walking stick</li><li>A steroid injection for a flare-up, for short-term relief</li></ul>"),
            ("Total or partial replacement", "<p><strong>Total replacement</strong> resurfaces the end of the femur and the top of the tibia, with a plastic bearing between them. The back of the kneecap is sometimes resurfaced too.</p><p><strong>Partial replacement</strong> resurfaces only one side. It suits people whose wear is limited to one compartment and whose ligaments are sound. Recovery is often quicker, but the chance of needing another operation later is higher.</p>"),
            ("Recovery", "<h3>First two weeks</h3><p>You walk with support from the first day or two. Swelling is normal. Getting the knee fully straight is as important as getting it to bend.</p><h3>Six weeks</h3><p>Many people walk without aids, bend to around 90° or more, and are getting ready to drive.</p><h3>Three to twelve months</h3><p>The knee keeps settling for up to a year. Kneeling can stay uncomfortable even when everything else feels good.</p>"),
            ("Risks to weigh up", "<p>Possible complications include infection, blood clots, stiffness, numb skin beside the scar, ongoing pain, and loosening or wear. Some people remain dissatisfied after a technically sound operation, so it helps to be clear beforehand about what you expect it to change.</p>"),
            ("Common questions", faq(
                ("How long does a knee replacement last?", 'A 2019 review in The Lancet estimated that about 82% of total knee replacements and 70% of partial replacements last 25 years. <a href="https://doi.org/10.1016/S0140-6736(18)32531-5">Read the study</a>.'),
                ("Should both knees be done together?", "Sometimes, in fit patients. More often they are done months apart, which is easier on the heart and lungs."),
                ("When can I go back to work?", "Desk work is often possible at around six weeks. Physical work can take three months or longer.")))),
    ),
    "acl-meniscus-injuries": dict(
        view="knee", nav="ACL", crumb="ACL and meniscus injuries", kind="MedicalCondition", thing="ACL and meniscus injuries",
        title="ACL & Meniscus Tear Treatment, Cape Town | Dr Cobus Moolman",
        desc="Twisted your knee? Signs of an ACL or meniscus tear, when to have a scan, whether you need surgery and when you can safely return to sport.",
        h1="ACL and meniscus injuries",
        intro="A pop, quick swelling and a knee that gives way suggest a ligament injury. Pain along the joint line, with catching or locking, points to the meniscus.",
        body=sections(
            ("In the first few days", '<p>Rest the knee, use ice and compression, and keep it raised. Use crutches if walking hurts.</p><p class="urgent">Get the knee seen promptly if you can’t put weight on it, can’t straighten it, or it swelled up within hours. A cold, pale or numb foot after a knee injury is an emergency.</p>'),
            ("Finding out what is torn", "<p>Examination gives most of the answer. An X-ray checks for a fracture, and an MRI scan shows the ligaments and menisci when the result would change the treatment.</p>"),
            ("Does an ACL tear need surgery?", "<p>Not always. Some people do well with structured rehabilitation, especially if they don’t play sport that involves pivoting. Reconstruction is considered when the knee keeps giving way, when other structures are injured too, or when you want to return to sport such as rugby, football or netball.</p><p>The torn ligament is replaced with a graft, usually taken from your own hamstring, patellar or quadriceps tendon.</p>"),
            ("Treating a meniscus tear", "<p>Age-related tears often settle with exercise. A fresh tear in a part of the meniscus with a good blood supply can sometimes be stitched. Where surgery is needed, the aim is to keep as much meniscus as possible, because it protects the joint.</p>"),
            ("Getting back to sport", "<ol><li>Settle the swelling and get the knee fully straight.</li><li>Rebuild thigh strength and balance.</li><li>Return to running, usually from about three to four months after reconstruction.</li><li>Return to pivoting sport after passing strength and hop tests, and generally not before nine months.</li></ol>"),
            ("Common questions", faq(
                ("Can I walk on a torn ACL?", "Often, yes, once the swelling settles. Being able to walk doesn’t rule out a tear."),
                ("My knee is locked. Is that urgent?", "If it physically won’t straighten, a piece of torn meniscus may be caught in the joint. Arrange to be seen within days."),
                ("Will I get arthritis?", "The risk is higher after an ACL or meniscus injury, with or without surgery. Staying strong and at a healthy weight helps protect the knee.")))),
    ),
    "femur-fractures": dict(
        view="femur", nav="Femur", crumb="Femur fractures", kind="MedicalCondition", thing="Femur fracture",
        title="Femur & Hip Fracture Surgeon, Cape Town | Dr Cobus Moolman",
        desc="How a broken femur or hip is treated: nails, plates, screws or replacement, when you can walk again, and what helps the bone to heal.",
        h1="Femur and hip fractures",
        intro="The femur is the longest and strongest bone in the body. It takes great force to break in a healthy adult, but only a simple fall if the bone is thin.",
        body=sections(
            ("If it has just happened", '<p class="urgent">Don’t try to stand, and don’t move the leg. Call an ambulance on <a href="tel:10177">10177</a>, or <a href="tel:112">112</a> from a cellphone. Don’t eat or drink, in case surgery is needed.</p>'),
            ("Where it breaks decides how it is fixed", "<h3>Near the hip</h3><p>Fractures of the femoral neck may be held with screws, or treated with a partial or total hip replacement if the blood supply to the ball is at risk. Breaks just below the neck are usually fixed with a nail, or a plate and sliding screw.</p><h3>The shaft</h3><p>Most adult shaft fractures are fixed with a metal rod down the hollow centre of the bone, locked with screws at each end.</p><h3>Near the knee</h3><p>Breaks here often need a shaped plate, a nail, or both, and careful alignment if the joint surface is involved.</p>"),
            ("Why timing matters", "<p>For older people with a hip fracture, surgery within a day or two is linked to fewer complications. It relieves pain and gets them out of bed sooner, which lowers the risk of pneumonia, clots and pressure sores.</p>"),
            ("Healing and walking", "<p>How much weight you may put on the leg depends on the fracture and how it was fixed. After many hip fracture operations people are encouraged to stand the next day. A shaft fracture typically takes three to six months to unite, and follow-up X-rays show how it is progressing.</p><p>Smoking slows bone healing. Stopping is one of the most useful things you can do.</p>"),
            ("Preventing the next fracture", "<p>If your femur broke after a minor fall, ask about osteoporosis. A bone density scan, vitamin D, medication and a check for trip hazards at home can all lower the risk of another break.</p>"),
            ("Common questions", faq(
                ("Does the metal have to come out?", "Usually not. It is only removed if it causes trouble, once the bone has healed."),
                ("What if the bone hasn’t healed?", "Delayed or failed healing can be treated, often by changing the fixation, adding bone graft, or treating an infection. Bring all your X-rays and theatre notes to the consultation."),
                ("Can a femur break around a hip or knee replacement?", "Yes. These are called periprosthetic fractures. Treatment depends on whether the implant is still firmly fixed.")))),
    ),
}


def condition(slug):
    c = CONDITIONS[slug]
    others = "".join(f'<li><a href="../{s}/">{o["crumb"]}<span>Read more</span></a></li>' for s, o in CONDITIONS.items() if s != slug)
    body = f"""<div class="scene banner">{canvas(c["view"], "../")}<div class="in">{crumbs(c["crumb"])}
<h1>{c["h1"]}</h1><p>{c["intro"]}</p>{BUTTONS.format(r="../")}</div></div>
{c["body"]}
<div class="band mist split"><div><h2>Related pages</h2><p class="review">{REVIEWED}. This is general information. It doesn’t replace a consultation.</p></div><ul class="finder">{others}</ul></div>
{visit("../")}"""
    about = {"@type": c["kind"], "name": c["thing"]}
    if c["kind"] == "MedicalProcedure":
        about["procedureType"] = "https://schema.org/SurgicalProcedure"
    page = {"@type": "MedicalWebPage", "name": c["h1"], "description": c["desc"], "url": f"{SITE_URL}/{slug}/", "about": about,
            "inLanguage": "en-ZA", "isPartOf": {"@id": f"{SITE_URL}/#website"}, "publisher": {"@id": f"{SITE_URL}/#practice"}}
    return dict(title=c["title"], desc=c["desc"], body=body, graph=[page, PRACTICE, SURGEON], crumb=c["crumb"], leg=True)


def crumbs(name):
    return f'<nav class="crumbs" aria-label="Breadcrumb"><ol><li><a href="../">Home</a></li><li aria-current="page">{name}</li></ol></nav>'


CAPTION = "<figcaption>Stock photo of a model, not Dr Moolman. To be replaced.</figcaption>" if "photo" in PLACEHOLDERS else ""
ALT = "Placeholder portrait: a male doctor with a stethoscope" if "photo" in PLACEHOLDERS else f"{NAME}, orthopaedic surgeon in Cape Town"


def portrait(r):
    return f'<figure class="portrait"><img src="{r}assets/{PHOTO}" alt="{ALT}" width="900" height="1100" loading="lazy">{CAPTION}</figure>'


HOME = dict(
    title="Dr Cobus Moolman | Orthopaedic Surgeon in Cape Town",
    desc="Dr Cobus Moolman is an orthopaedic surgeon in Cape Town for hip and knee replacement, ACL and meniscus injuries, and femur fractures. Call to book.",
    graph=[WEBSITE, PRACTICE, SURGEON], leg=True,
    body=f"""<div class="scene journey"><div class="stage">{canvas("leg", "")}</div>
<div class="steps">
<section class="step" data-step="leg"><h1>Hip, knee and femur surgeon in Cape Town</h1>
<p>{NAME} is an orthopaedic surgeon who treats worn joints, sports injuries and broken thigh bones.</p>
{BUTTONS.format(r="")}
<ul class="joints"><li><a href="#hip"><strong>Hip</strong>Arthritis and replacement</a></li><li><a href="#femur"><strong>Femur</strong>Fractures and healing</a></li><li><a href="#knee"><strong>Knee</strong>Wear, ACL and meniscus</a></li></ul></section>
<section class="step" data-step="hip" id="hip"><h2>The hip carries you</h2>
<p>A ball at the top of the femur turns inside a socket in the pelvis. When the smooth lining wears away you feel it in the groin, on stairs and when you put on your shoes.</p>
<div class="actions"><a class="btn" href="hip-replacement/">Hip pain and replacement</a></div></section>
<section class="step" data-step="femur" id="femur"><h2>The femur takes the load</h2>
<p>It is the longest and strongest bone you have. When it breaks, the position of the break decides whether it needs a nail, a plate or a new joint.</p>
<div class="actions"><a class="btn" href="femur-fractures/">Femur and hip fractures</a></div></section>
<section class="step" data-step="knee" id="knee"><h2>The knee does the bending</h2>
<p>Cartilage, two menisci and four main ligaments keep it smooth and steady. Injury or wear to any of them changes how it moves.</p>
<div class="bend" hidden><label for="bend">Bend the knee <output id="bend-value" for="bend">60°</output></label><input id="bend" type="range" min="0" max="130" value="60"><small>Walking needs roughly 65°, stairs about 90°, and getting up from a low chair a little more.</small></div>
<div class="actions"><a class="btn" href="knee-replacement/">Knee arthritis</a><a class="btn quiet" href="acl-meniscus-injuries/">ACL and meniscus</a></div></section>
</div></div>
<section class="band split"><div><h2>What is bothering you?</h2><p>Start with what you feel. Each page explains the likely causes, what to try first and when surgery is worth discussing.</p></div>
<ul class="finder">
<li><a href="hip-replacement/">My groin aches and my hip is stiff<span>Hip arthritis and replacement</span></a></li>
<li><a href="knee-replacement/">My knee hurts on stairs and swells<span>Knee arthritis and replacement</span></a></li>
<li><a href="acl-meniscus-injuries/">I twisted my knee and it gives way<span>ACL and meniscus injuries</span></a></li>
<li><a href="femur-fractures/">I broke my thigh bone or hip<span>Femur and hip fractures</span></a></li>
</ul></section>
<section class="band mist split">{portrait("")}<div><h2>About {NAME}</h2>
<p>Dr Willem Jacobus Moolman, known as Cobus, is an orthopaedic surgeon in Cape Town. His work centres on the hip, the knee and the femur that joins them.</p>
<p>A first consultation covers your history, an examination and your X-rays or scans. You should leave knowing what is wrong, what your options are, and what happens if you choose to wait.</p>
<dl class="facts"><div><dt>Qualifications</dt><dd>{d("degrees")}</dd></div><div><dt>Rooms</dt><dd>{d("hospital")}, {d("suburb")}</dd></div></dl>
<p style="margin-top:1.5rem"><a href="about/">More about Dr Moolman</a></p></div></section>
<section class="band split"><div><h2>Your first visit</h2><p>Good information saves you a second trip. Bring what you have, even if it is old.</p></div>
<div class="article"><ul><li>Referral letter, if a GP, physiotherapist or other specialist sent you</li><li>X-rays, MRI or CT scans, and their reports</li><li>A list of your medicines and allergies, including blood thinners</li><li>Theatre notes from any earlier surgery on that leg</li><li>ID and medical aid card</li><li>Shorts, so that the hip and knee can be examined</li></ul></div></section>
{visit("")}""")

ABOUT = dict(
    title="About Dr Cobus Moolman | Orthopaedic Surgeon, Cape Town", crumb="About",
    desc="Meet Dr Willem Jacobus (Cobus) Moolman, an orthopaedic surgeon in Cape Town who focuses on hips, knees and femur fractures.",
    graph=[{"@type": "ProfilePage", "url": f"{SITE_URL}/about/", "mainEntity": {"@id": f"{SITE_URL}/#surgeon"}, "isPartOf": {"@id": f"{SITE_URL}/#website"}}, SURGEON, PRACTICE],
    body=f"""<div class="scene banner plain"><div class="in">{crumbs("About")}<h1>{FULL}</h1><p>Orthopaedic surgeon in Cape Town, treating hips, knees and femurs.</p></div></div>
<div class="band split">{portrait("../")}<div>
<h2>Hips, knees and the bone between</h2>
<p>The hip and knee share one bone, the femur, so a problem at one end often shows up at the other. Dr Moolman’s practice covers that whole length: arthritis, sports injuries and fractures.</p>
<p>Surgery is one option among several. For many people, exercise, medication or time will do the job, and the consultation is there to work out which applies to you.</p>
<dl class="facts"><div><dt>Qualifications</dt><dd>{d("degrees")}</dd></div><div><dt>HPCSA number</dt><dd>{d("hpcsa")}</dd></div><div><dt>Practice number</dt><dd>{d("practice_no")}</dd></div><div><dt>Rooms</dt><dd>{d("hospital")}, {d("suburb")}</dd></div></dl>
<h2 style="margin-top:3.5rem">Research contribution</h2>
<p>Cobus Moolman is listed as a collaborator on a study of what medical students in southern Africa should learn about bone, joint and muscle care. Orthopaedic surgeons from seven countries took part.</p>
<p>Held M, Laubscher M, Graham SM, et al. <a href="{PAPER}">Topics, Skills, and Cases for an Undergraduate Musculoskeletal Curriculum in Southern Africa</a>. J Bone Joint Surg Am. 2020;102(3):e10.</p>
</div></div>{visit("../")}""")

CONTACT = dict(
    title="Contact Dr Cobus Moolman | Orthopaedic Rooms, Cape Town", crumb="Contact",
    desc="Phone, email, address and hours for Dr Cobus Moolman’s orthopaedic rooms in Cape Town, plus what to bring and what to do in an emergency.",
    graph=[{"@type": "ContactPage", "url": f"{SITE_URL}/contact/", "about": {"@id": f"{SITE_URL}/#practice"}, "isPartOf": {"@id": f"{SITE_URL}/#website"}}, PRACTICE, SURGEON],
    body=f"""<div class="scene banner plain"><div class="in">{crumbs("Contact")}<h1>Contact the rooms</h1><p>Call or email to make an appointment, or to send a referral.</p>
<div class="actions"><a class="btn" href="{TEL}">Call the rooms</a><a class="btn quiet" href="{MAILTO}">Email the rooms</a><a class="btn quiet" href="{MAP}">Open in Google Maps</a></div></div></div>
<div class="band split"><div><h2>Where and when</h2></div><dl class="facts" style="margin-top:0"><div><dt>Phone</dt><dd><a href="{TEL}">{d("phone")}</a></dd></div><div><dt>Email</dt><dd><a href="{MAILTO}">{d("email")}</a></dd></div><div><dt>Address</dt><dd>{d("hospital")}
{d("street")}
{d("suburb")}, {d("postcode")}</dd></div><div><dt>Hours</dt><dd>{d("hours")}</dd></div></dl></div>
<div class="band mist article"><section><h2>In an emergency</h2><div><p class="urgent">Don’t wait for an appointment or send an email. Call an ambulance on <a href="tel:10177">10177</a>, or <a href="tel:112">112</a> from a cellphone, or go to the nearest emergency centre.</p></div></section>
<section><h2>After an operation</h2><div><p>Call the rooms, or go to an emergency centre after hours, if you have:</p><ul><li>a fever, or a wound that is red, hot or leaking</li><li>a swollen, painful calf</li><li>chest pain or shortness of breath, which needs an ambulance</li><li>sudden severe pain, or a leg you can no longer put weight on</li></ul></div></section>
<section><h2>For referring doctors</h2><div><p>Please include the patient’s contact details, relevant history, current medication and recent imaging. For an acute fracture, phone the rooms instead of emailing.</p></div></section></div>""")

PAGES = {"": HOME, "about": ABOUT, **{s: condition(s) for s in CONDITIONS}, "contact": CONTACT}


# ---------------------------------------------------------------- layout
def render(slug, p):
    r = "../" if slug else ""
    url = f"{SITE_URL}/{slug + '/' if slug else ''}"
    graph = list(p["graph"])
    if slug:
        graph.append({"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{SITE_URL}/"},
            {"@type": "ListItem", "position": 2, "name": p["crumb"], "item": url}]})
    ld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False).replace("</", "<\\/")
    links = [("about", "About"), *((s, c["nav"]) for s, c in CONDITIONS.items()), ("contact", "Contact")]
    nav = "".join(f'<li><a href="{r}{s}/"{" aria-current=page" if s == slug else ""}>{n}</a></li>' for s, n in links)
    t, ds = html.escape(p["title"]), html.escape(p["desc"])
    return f"""<!DOCTYPE html>
<html lang="en-ZA">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{t}</title>
<meta name="description" content="{ds}">
<meta name="robots" content="{'index, follow, max-image-preview:large' if LIVE else 'noindex'}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website"><meta property="og:locale" content="en_ZA"><meta property="og:site_name" content="{NAME}">
<meta property="og:title" content="{t}"><meta property="og:description" content="{ds}"><meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE_URL}/assets/share.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="Glowing illustration of the hip, femur and knee">
<meta name="twitter:card" content="summary_large_image"><meta name="theme-color" content="#10131f">
<link rel="icon" href="{r}assets/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Host+Grotesk:wght@400..600&amp;display=swap">
<link rel="stylesheet" href="{r}assets/style.css">
{f'<script src="{r}assets/leg.js" defer></script><noscript><style>.poster{{display:block}}</style></noscript>' if p.get("leg") else ''}
<script type="application/ld+json">{ld}</script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
{'' if LIVE else '<div class="draft"><p><strong>Draft site.</strong> The photo is a stock model, and the contact details and underlined values are placeholders. Hidden from search engines.</p></div>'}
<header class="top"><a class="name" href="{r or './'}">{NAME}</a><nav aria-label="Main"><ul>{nav}</ul></nav><a class="btn" href="{TEL}">Call the rooms</a></header>
<main id="main">{p["body"]}</main>
<footer><div class="cols"><div><h2>{FULL}</h2><p>Orthopaedic surgeon, Cape Town<br>{d("hospital")}, {d("street")}, {d("suburb")}, {d("postcode")}</p></div>
<div><h2>Contact</h2><ul><li><a href="{TEL}">{d("phone")}</a></li><li><a href="{MAILTO}">{d("email")}</a></li><li>{d("hours")}</li></ul></div>
<div><h2>Pages</h2><ul>{"".join(f'<li><a href="{r}{s}/">{c["crumb"]}</a></li>' for s, c in CONDITIONS.items())}<li><a href="{r}about/">About</a></li></ul></div></div>
<p class="small">The information on this site is general and doesn’t replace advice from a doctor who has examined you.</p></footer>
</body>
</html>
"""


def check():
    """Fails the build on the mistakes that quietly hurt ranking or break links."""
    titles, descs = set(), set()
    for slug in PAGES:
        f = OUT / slug / "index.html"
        s = f.read_text("utf-8")
        t, ds = PAGES[slug]["title"], PAGES[slug]["desc"]
        assert len(t) <= 62, f"{slug}: title is {len(t)} characters"
        assert 110 <= len(ds) <= 160, f"{slug}: description is {len(ds)} characters"
        assert t not in titles and ds not in descs, f"{slug}: duplicate title or description"
        titles.add(t), descs.add(ds)
        assert len(re.findall(r"<h1[ >]", s)) == 1, f"{slug}: needs exactly one h1"
        json.loads(re.search(r'ld\+json">(.*?)</script>', s, re.S)[1])
        ids = re.findall(r'\bid="([^"]+)"', s)
        assert len(ids) == len(set(ids)), f"{slug}: duplicate id"
        for link in re.findall(r'(?:href|src)="([^"]+)"', s):
            if re.match(r"[a-z]+:", link):
                continue
            path, _, frag = link.partition("#")
            target = (f.parent / path).resolve() if path else f
            assert (target / "index.html" if target.is_dir() else target).is_file(), f"{slug}: broken link {link}"
            assert not frag or frag in ids, f"{slug}: missing anchor {link}"


if __name__ == "__main__":
    for slug, p in PAGES.items():
        (OUT / slug).mkdir(parents=True, exist_ok=True)
        (OUT / slug / "index.html").write_text(render(slug, p), "utf-8", newline="\n")
    urls = "".join(f"<url><loc>{SITE_URL}/{s + '/' if s else ''}</loc><lastmod>{date.today()}</lastmod></url>" for s in PAGES)
    (OUT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n', "utf-8")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}/sitemap.xml\n", "utf-8")
    (OUT / ".nojekyll").touch()
    (OUT / "404.html").write_text(f"""<!DOCTYPE html><html lang="en-ZA"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex"><title>Page not found | {NAME}</title>
<style>body{{margin:0;min-height:100vh;display:grid;place-content:center;padding:2rem;font:1.1rem/1.6 system-ui,sans-serif;background:#10131f;color:#fff}}a{{color:#ffe3c2}}</style>
<h1>This page doesn’t exist</h1><p>It may have moved. <a href="{SITE_URL}/">Go to the home page</a> or <a href="{SITE_URL}/contact/">contact the rooms</a>.</p></html>""", "utf-8")
    check()
    print(f"Built {len(PAGES)} pages into docs/", "(LIVE)" if LIVE else "(draft, hidden from search engines)")
