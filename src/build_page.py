"""Builds the VitaGlow case study page (index.html) and stages the site folder."""
import html, json, os, shutil, sys
sys.path.insert(0, os.path.dirname(__file__))
from emails import EMAILS, SMS, FIXES, PV, fill
from abtests import run as run_tests

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SITE = "/home/user/vg2-site"
H = json.load(open(f"{ROOT}/emails/heights.json"))
TESTS = {t["id"]: t for t in run_tests()}
E = lambda s: html.escape(s, quote=False)

STRAT = {
 "order": [
  ("One journey, three moments", "Confirmed, shipped and arrived each answer the question the customer has at that moment: did it work, where is it, what now."),
  ("Support before the customer asks", "The first email answers delivery, dosage and returns. If an order hasn't shipped in 2 days or arrived on time, a Zendesk ticket opens so support reaches out first."),
  ("SMS only where speed matters", "Two texts: when it ships and when it arrives. Nothing promotional by SMS in this flow."),
  ("Keep receipts clean", "Promotion stays small: a VIP-only block when it ships and a review ask with THANKYOU10 when it arrives."),
 ],
 "post": [
  ("Trust before selling", "Thank, teach and prove results first. Offers come after day 21, once the customer has used the product."),
  ("Behaviour decides the path", "First order or repeat order, reviewed or not, VIP or not, reordered or not. Each split changes what the customer gets next."),
  ("Timing follows use", "Day 14 matches 'results after two weeks'. The reorder email fires 7 days before the bottle they bought runs out, not on a blanket day 30."),
  ("Cross-sell as the next step", "The reorder email adds the product for the skin goal they tapped in P3 (Dull, Dry or Patchy), so it feels like progress, not a sale."),
  ("Day 90 keeps them in", "A one-tap check-in. Better goes to auto-refill and a review; Not yet gets new questions and a different product instead of leaving quietly."),
  ("Protect the discount", "VIPs get early access, others get a kit cross-sell, and GLOWBACK only goes to people who still haven't reordered."),
 ]}

def email_card(e):
    h = H[e["id"]]
    orig = (f'<figure><figcaption>My Figma design</figcaption><img src="originals/{e["original"]}.jpg" alt="Original {E(e["title"])} design" loading="lazy"></figure>'
            if e["original"] else '<figure class="newnote"><figcaption>New for this case study</figcaption><p>No Figma version. Coded straight in HTML in the same VitaGlow style, using my replenishment method.</p></figure>')
    return f'''<div class="ecard"><div class="ehead"><span class="eid">{e["id"]}</span><div><b>{E(e["title"])}</b><div class="muted">{E(e["when"])}</div></div></div>
<div class="pair">{orig}
<figure><figcaption>Coded HTML email</figcaption><div class="frame" style="height:{h//2}px"><iframe src="emails/preview/{e["id"]}.html" style="height:{h}px" loading="lazy" title="{E(e["title"])}"></iframe></div></figure></div>
<p class="subj"><b>Subject:</b> {E(fill(e["subject"], PV))}<br><b>Preview text:</b> {E(e["pre"])}</p><p>{E(e["why"])}</p></div>'''

def sms_cards(flow):
    out = ""
    for s in SMS:
        if s["flow"] != flow: continue
        out += f'<div class="sms"><div class="muted"><b>{s["id"]} · SMS</b> · {E(s["when"])}</div><div class="bubble">{E(fill(s["text"], PV))}</div></div>'
    return out

def ab_card(t):
    lb = "Lower is better" if t["lower_better"] else "Higher is better"
    w = max(t["pa"], t["pb"])
    bar = lambda p, lab, win: f'<div class="abrow"><span>{lab}</span><div class="track"><div class="fill{" win" if win else ""}" style="width:{p/w*100:.0f}%"></div></div><b>{p:.1%}</b></div>'
    bwin = t["significant"] and ((t["pb"] < t["pa"]) if t["lower_better"] else (t["pb"] > t["pa"]))
    return f'''<div class="ab"><div class="abtop"><b>{t["id"]} · {E(t["email"])}</b><span class="tag">illustrative</span></div>
<p class="muted">Testing: {E(t["variable"])} · {E(t["metric"])} ({lb})</p>
{bar(t["pa"], "A · " + E(fill(t["a"], PV)), False)}{bar(t["pb"], "B · " + E(fill(t["b"], PV)), bwin)}
<p class="muted">{t["n"][0]:,} vs {t["n"][1]:,} people · z = {t["z"]} · p = {t["p"]}</p><p><b>{E(t["result"])}</b></p><p class="muted">{E(t["why"])}</p></div>'''

REPL = """<div class="repl"><div class="kicker">Replenishment branch</div><h4>Replenishment at day 30 is a guess</h4>
<p>This branch uses my replenishment method. The bottle a customer buys tells you when they run out, so the reorder email fires 7 days before that. It suggests the product for the change they said they want, so the cross-sell feels like the next step in their routine. At day 90 a one-tap check-in sorts them into improved or not yet, and both answers feed Klaviyo segments.</p></div>"""

def section(flow, num, title, intro, chart, tests):
    emails = "".join(email_card(e) for e in EMAILS if e["flow"] == flow and not e["id"].startswith("R"))
    if flow == "post":
        emails += "</div>" + REPL + '<div class="egrid">' + "".join(email_card(e) for e in EMAILS if e["id"].startswith("R"))
    strat = "".join(f"<li><b>{E(a)}.</b> {E(b)}</li>" for a, b in STRAT[flow])
    return f'''<section id="{flow}"><div class="kicker">Flow {num}</div><h2>{E(title)}</h2><p class="lead">{E(intro)}</p>
<h3><span class="step">1</span> The flow</h3><div class="chart"><img src="flowcharts/{chart}.svg" alt="{E(title)} flowchart"></div>
<h3><span class="step">2</span> The emails and texts</h3><div class="egrid">{emails}</div><div class="smsrow">{sms_cards(flow)}</div>
<h3><span class="step">3</span> The strategy</h3><ul class="strat">{strat}</ul>
<div class="abgrid">{"".join(ab_card(TESTS[t]) for t in tests)}</div></section>'''

CSS = """
:root{--p:#7b1a8c;--pink:#f08ff0;--gold:#b08a4f;--plum:#5e3768;--ink:#1f1a21;--mut:#6b6470;--bg:#fbf8fc;--line:#eadfee}
*{box-sizing:border-box}body{margin:0;font:16px/1.6 "Poppins",system-ui,-apple-system,Segoe UI,Arial,sans-serif;color:var(--ink);background:var(--bg)}
.wrap{max-width:1180px;margin:0 auto;padding:0 22px}
header{background:var(--p);color:#fff;padding:54px 0 42px;border-bottom:10px solid var(--pink)}
header .brand{font:24px Georgia,serif;color:#e8cf9f}header h1{font-size:clamp(28px,4vw,44px);line-height:1.15;margin:10px 0 12px;max-width:820px}
header p{max-width:760px;margin:0 0 8px;opacity:.93}
nav{display:flex;gap:10px;flex-wrap:wrap;margin-top:22px}nav a{color:#fff;border:1px solid #ffffff66;border-radius:20px;padding:6px 16px;text-decoration:none;font-size:14px}
.results{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:14px;margin:-30px 0 10px}
.stat{background:#fff;border:1px solid var(--line);border-top:4px solid var(--gold);border-radius:10px;padding:16px}
.stat b{display:block;font-size:30px;color:var(--p);line-height:1.1}.stat span{font-size:13px;color:var(--mut)}
.note{background:#fff;border-left:4px solid var(--pink);padding:12px 16px;margin:18px 0;border-radius:6px;font-size:14px;color:var(--mut)}
section{padding:46px 0;border-bottom:1px solid var(--line)}.kicker{color:var(--gold);font-weight:700;letter-spacing:2px;text-transform:uppercase;font-size:13px}
h2{font-size:32px;margin:4px 0 8px;color:var(--p)}h3{font-size:21px;margin:34px 0 14px;display:flex;align-items:center;gap:10px}
.step{display:inline-grid;place-items:center;width:30px;height:30px;border-radius:50%;background:var(--p);color:#fff;font-size:15px}
.lead{max-width:800px;color:var(--mut)}.muted{color:var(--mut);font-size:13px}
.chart{background:#fff;border:1px solid var(--line);border-radius:12px;padding:10px;overflow:auto}.chart img{display:block;max-width:100%;height:auto;margin:0 auto}
.egrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(560px,1fr));gap:20px}
@media(max-width:640px){.egrid{grid-template-columns:1fr}}
.ecard{background:#fff;border:1px solid var(--line);border-radius:12px;padding:16px}
.ehead{display:flex;gap:12px;align-items:center;margin-bottom:12px}.eid{background:var(--pink);color:var(--plum);font-weight:700;border-radius:8px;padding:6px 10px}
.pair{display:flex;gap:14px;flex-wrap:wrap}.pair figure{margin:0;flex:1 1 240px}figcaption{font-size:12px;font-weight:700;color:var(--gold);text-transform:uppercase;letter-spacing:1px;margin-bottom:6px}
.pair img{width:100%;max-width:300px;border-radius:6px;border:1px solid var(--line);display:block}
.frame{width:300px;max-width:100%;overflow:hidden;border:1px solid var(--line);border-radius:6px;position:relative}
.frame iframe{width:600px;border:0;transform:scale(.5);transform-origin:0 0;position:absolute;top:0;left:0}
.subj{font-size:14px;background:var(--bg);padding:8px 10px;border-radius:6px}
.smsrow{display:flex;gap:16px;flex-wrap:wrap;margin-top:18px}.repl{background:#fff;border:1px solid var(--line);border-left:5px solid var(--gold);border-radius:12px;padding:18px 20px;margin:22px 0 18px}.repl h4{margin:4px 0 6px;font-size:20px;color:var(--p)}.repl p{margin:0;max-width:860px}
.newnote{background:var(--bg);border-radius:6px;padding:12px;font-size:14px;color:var(--mut)}
.sms{flex:1 1 300px;background:#fff;border:1px solid var(--line);border-radius:12px;padding:14px}
.bubble{background:#e9e4ec;border-radius:16px 16px 16px 4px;padding:10px 14px;margin-top:8px;font-size:14px;max-width:420px}
.strat{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:14px;padding:0;list-style:none}
.strat li{background:#fff;border:1px solid var(--line);border-radius:10px;padding:14px;font-size:15px}.strat b{color:var(--p)}
.abgrid{display:grid;grid-template-columns:repeat(auto-fit,minmax(330px,1fr));gap:16px;margin-top:18px}
.ab{background:#fff;border:1px solid var(--line);border-radius:12px;padding:16px}.abtop{display:flex;justify-content:space-between;gap:8px}
.tag{font-size:11px;background:#f6efe2;color:#7a5d2c;border-radius:10px;padding:2px 8px;height:fit-content}
.abrow{display:grid;grid-template-columns:1fr 120px 52px;gap:8px;align-items:center;font-size:13px;margin:6px 0}
.track{background:#f0e8f2;border-radius:6px;height:12px}.fill{background:#c9b3cf;height:12px;border-radius:6px}.fill.win{background:var(--p)}
.setup{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:16px}.box{background:#fff;border:1px solid var(--line);border-radius:12px;padding:16px;font-size:14px}
.box h4{margin:0 0 8px;color:var(--p)}code{background:#f3ecf5;padding:1px 5px;border-radius:4px;font-size:13px}
footer{padding:30px 0 50px;color:var(--mut);font-size:13px}
"""

def page():
    from collections import Counter
    C = Counter(e["metric"] for e in json.load(open(f"{ROOT}/data/events.json")))
    fixes = "".join(f"<li>{E(f)}</li>" for f in FIXES)
    return f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>VitaGlow order and post-purchase emails · Favour Odion</title><style>{CSS}</style></head><body>
<header><div class="wrap"><div class="brand">VitaGlow</div>
<h1>Order and post-purchase emails, rebuilt in Klaviyo</h1>
<p>VitaGlow is a skin-wellness brand selling glow capsules and skincare. I ran its CRM and customer support across email and SMS. This case study rebuilds the order status emails and the post-purchase series I designed, as Klaviyo flows with HTML emails.</p>
<p>For each flow: the flowchart first, then each email (my Figma design beside the coded HTML), then the strategy and the A/B tests.</p>
<nav><a href="#order">Flow 1 · Order status</a><a href="#post">Flow 2 · Post-purchase</a><a href="#setup">Klaviyo setup</a></nav></div></header>
<main class="wrap">
<div class="results">
<div class="stat"><b>26%</b><span>repeat purchases within 30 days</span></div>
<div class="stat"><b>45%</b><span>open rate, order status emails</span></div>
<div class="stat"><b>28%</b><span>click rate, order status emails</span></div>
<div class="stat"><b>38%</b><span>engagement, post-purchase series</span></div>
<div class="stat"><b>4.5/5</b><span>customer rating, quality above 90%</span></div></div>
<div class="note">The five numbers above are my results at VitaGlow. Everything else on this page (test profiles, A/B test numbers, order details) is made-up data, so no customer or company data is shown.</div>
{section("order", 1, "Order status flow", "Three transactional emails in one flow: order confirmed, shipped and delivered, plus two SMS. It goes to every buyer, because these are service messages.", "order-flow", ["T1", "T2"])}
{section("post", 2, "Post-purchase flow", "My six post-purchase emails plus a replenishment branch (four more emails and one SMS) that runs beside the order flow. Behaviour picks which emails each customer gets, so nobody gets all of them.", "post-purchase-flow", ["T3", "T4"])}
<section id="setup"><div class="kicker">Build</div><h2>Klaviyo setup</h2>
<div class="setup">
<div class="box"><h4>Events</h4><code>Placed Order</code> starts both flows. <code>Fulfilled Order</code> and <code>Delivered Shipment</code> drive the order splits. <code>Submitted Review</code> skips the review email.</div>
<div class="box"><h4>Profile properties</h4><code>total_orders</code>, <code>lifetime_spend</code> and <code>vip</code> drive the VIP split. <code>skin_goal</code> (tapped in P3) picks the next product in R1, and <code>skin_check</code> (tapped in R2) picks R3 or R4. <code>supply_days</code> on each order item sets the reorder timing. <code>last_carrier</code>, <code>last_tracking_url</code> and <code>last_eta</code> fill the shipping emails. <code>sms_consent</code> gates every text.</div>
<div class="box"><h4>Test data</h4>200 test profiles (all @example.com) with {C['Placed Order']} orders, {C['Fulfilled Order']} shipments, {C['Delivered Shipment']} deliveries and {C['Submitted Review']} reviews, on 30-day and 60-day bottles, sized for a free Klaviyo account. Nothing goes to a real person.</div>
<div class="box"><h4>Rules</h4>Smart sending on for marketing emails. Every SMS has an opt-out. Discount codes: THANKYOU10 (review), GLOWBACK (reorder). VIP offer is early access to the Radiance Serum Set.</div>
<div class="box"><h4>Small fixes from my designs</h4><ul style="margin:0;padding-left:18px">{fixes}</ul></div>
</div></section></main>
<footer class="wrap">Favour Odion · CRM and lifecycle marketing · Case study built for portfolio review.</footer></body></html>'''

def stage():
    if os.path.exists(SITE): shutil.rmtree(SITE)
    os.makedirs(f"{SITE}/emails/preview"); os.makedirs(f"{SITE}/originals"); os.makedirs(f"{SITE}/flowcharts")
    shutil.copytree(f"{ROOT}/images", f"{SITE}/images")
    for e in EMAILS:
        shutil.copy(f"{ROOT}/emails/preview/{e['id']}.html", f"{SITE}/emails/preview/")
        if e["original"]: shutil.copy(f"{ROOT}/originals/{e['original']}.jpg", f"{SITE}/originals/")
    for c in ["order-flow", "post-purchase-flow"]: shutil.copy(f"{ROOT}/flowcharts/{c}.svg", f"{SITE}/flowcharts/")
    open(f"{SITE}/index.html", "w").write(page()); shutil.copy(f"{SITE}/index.html", f"{ROOT}/index.html")
    print("staged", sum(len(f) for _, _, f in os.walk(SITE)), "files")

if __name__ == "__main__":
    stage()
