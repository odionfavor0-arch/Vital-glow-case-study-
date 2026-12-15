"""Illustrative A/B tests for the two VitaGlow flows. Made-up numbers, real maths."""
import json, math, os
def z_test(n1, x1, n2, x2):
    p1, p2 = x1/n1, x2/n2; p = (x1+x2)/(n1+n2)
    z = (p2-p1)/math.sqrt(p*(1-p)*(1/n1+1/n2))
    pv = math.erfc(abs(z)/math.sqrt(2))
    return p1, p2, z, pv
def n_needed(p1, p2, za=1.96, zb=0.8416):
    pb = (p1+p2)/2
    return math.ceil(((za*math.sqrt(2*pb*(1-pb)) + zb*math.sqrt(p1*(1-p1)+p2*(1-p2)))**2)/(p2-p1)**2)
TESTS = [
 dict(id="T1", email="O1 Order confirmed", flow="order", variable="FAQ block (delivery, dosage, returns)",
      a="No FAQ block", b="With FAQ block", metric="Orders that led to a support ticket within 7 days", lower_better=True,
      n=(2400, 2400), x=(101, 62), why="Most tickets after an order ask where it is or how to take the capsules. Answering that in the first email should cut tickets."),
 dict(id="T2", email="O3 Order delivered", flow="order", variable="Review incentive",
      a="Review ask, no code", b="Review ask + THANKYOU10 (10% off)", metric="Reviews left within 14 days", lower_better=False,
      n=(2400, 2400), x=(139, 218), why="Reviews feed the proof in P3 and on the product page. The test checks whether 10% off is worth giving."),
 dict(id="T3", email="P6 We miss you", flow="post", variable="Subject line",
      a="{first}, we miss you (20% off inside)", b="Running low? 20% off your next bottle", metric="Reorders within 7 days", lower_better=False,
      n=(1100, 1100), x=(70, 84), why="Tests a feeling-led subject against a practical refill reminder. Offer and send time stay the same."),
 dict(id="T4", email="R1 Replenishment", flow="post", variable="When the reorder email fires",
      a="Day 30 for everyone", b="7 days before their bottle runs out", metric="Reorders before the bottle ran out", lower_better=False,
      n=(1200, 1200), x=(138, 196), why="Day 30 is a guess. The bottle they bought tells you when they run out, so the reminder can land when it's useful."),
]
def run():
    out = []
    for t in TESTS:
        p1, p2, z, pv = z_test(t["n"][0], t["x"][0], t["n"][1], t["x"][1])
        sig = pv < 0.05
        better = (p2 < p1) if t["lower_better"] else (p2 > p1)
        if sig and better: res = f"B wins ({p2:.1%} vs {p1:.1%}). Roll out B."
        elif sig: res = f"A wins ({p1:.1%} vs {p2:.1%}). Keep A."
        else: res = f"No clear winner yet ({p2:.1%} vs {p1:.1%}). Needs about {n_needed(p1, p2):,} per version."
        out.append(dict(t, pa=round(p1, 4), pb=round(p2, 4), z=round(z, 2), p=round(pv, 4), significant=sig, result=res,
                        lift=round((p2-p1)/p1*100, 1)))
    root = os.path.join(os.path.dirname(__file__), "..")
    os.makedirs(f"{root}/ab-tests", exist_ok=True)
    json.dump(out, open(f"{root}/ab-tests/ab-tests.json", "w"), indent=1)
    with open(f"{root}/ab-tests/ab-test-reports.md", "w") as f:
        f.write("# VitaGlow A/B tests (illustrative numbers)\n\nTwo-sided two-proportion z-test, 95% confidence. One change per test. Numbers are made up for the case study.\n\n")
        for r in out:
            f.write(f"## {r['id']} · {r['email']} · {r['variable']}\n- A: {r['a']} · {r['x'][0]}/{r['n'][0]} = {r['pa']:.1%}\n- B: {r['b']} · {r['x'][1]}/{r['n'][1]} = {r['pb']:.1%}\n- Metric: {r['metric']}\n- z = {r['z']}, p = {r['p']}\n- Result: {r['result']}\n- Why test it: {r['why']}\n\n")
    return out
if __name__ == "__main__":
    for r in run(): print(r["id"], r["pa"], r["pb"], r["z"], r["p"], r["result"])
