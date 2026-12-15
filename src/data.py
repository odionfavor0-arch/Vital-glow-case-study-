"""200 made-up VitaGlow test profiles and their order events, sized for a free Klaviyo account.
Emails are @example.com, so nothing can reach a real person."""
import json, os, random
from datetime import datetime, timedelta, timezone
random.seed(7)
FIRST = ["Amaka","Laura","Tolu","Grace","Ify","Kemi","Sade","Chioma","Zainab","Ada","Maya","Nia","Ruth","Esther","Bisi","Joy","Funmi","Halima","Ngozi","Temi"]
LAST = ["Obi","Williams","Adeyemi","Okafor","Bello","Johnson","Eze","Musa","Brown","Okoro"]
CAPS = [("CAPS30","VitaGlow Glow Capsules, 30-day bottle",50.0,30),("CAPS60","VitaGlow Glow Capsules, 60-day bottle",90.0,60)]
CAT = [("CAPS30","VitaGlow Glow Capsules, 30-day bottle",50.0),("MASK","Brightening Mask",28.0),("EYE","Dark Circle Treatment",32.0),("BOOST","Boosts Skin Health",35.0),("KIT","Glow Essential Kit",72.0)]
NOW = datetime(2026, 12, 15, 12, tzinfo=timezone.utc)
def iso(d): return d.strftime("%Y-%m-%dT%H:%M:%S+00:00")
profiles, events = [], []
for i in range(1, 201):
    fn, ln = random.choice(FIRST), random.choice(LAST)
    email = f"test+vg{i:03d}@example.com"
    n_orders = random.choices([1, 2, 3], [70, 22, 8])[0]
    start = NOW - timedelta(days=random.randint(5, 130))
    spent = 0; reviewed = False; on = 0
    for k in range(n_orders):
        t = start + timedelta(days=k*random.randint(26, 40))
        if t > NOW: break
        cap = random.choices(CAPS, [75, 25])[0]
        items = [cap[:3]] + random.sample(CAT[1:], random.choice([0, 0, 1]))
        value = sum(p for _, _, p in items); spent += value; on += 1
        oid = f"62{i:03d}{k}"
        events.append(dict(metric="Placed Order", email=email, time=iso(t), value=value, unique_id=f"po-{oid}",
            properties=dict(OrderNumber=f"#{oid}", OrderDate=t.strftime("%b %d, %Y"),
                            Items=[dict(SKU=s, ProductName=n, Quantity=1, ItemPrice=p, SupplyDays=(cap[3] if s == cap[0] else None)) for s, n, p in items], ItemCount=len(items), SupplyDays=cap[3])))
        ship = t + timedelta(days=random.choice([1, 1, 1, 2, 3]))
        if ship < NOW:
            events.append(dict(metric="Fulfilled Order", email=email, time=iso(ship), value=value, unique_id=f"fo-{oid}",
                properties=dict(OrderNumber=f"#{oid}", Carrier="USPS Priority Mail", TrackingURL=f"https://example.com/track/{oid}",
                                EstimatedDelivery=(ship+timedelta(days=3)).strftime("%A, %b %d"))))
            dl = ship + timedelta(days=random.choice([2, 3, 3, 4, 6]))
            if dl < NOW:
                events.append(dict(metric="Delivered Shipment", email=email, time=iso(dl), unique_id=f"ds-{oid}", properties=dict(OrderNumber=f"#{oid}")))
                if not reviewed and random.random() < 0.09 and dl + timedelta(days=5) < NOW:
                    reviewed = True
                    events.append(dict(metric="Submitted Review", email=email, time=iso(dl+timedelta(days=random.randint(1, 12))), unique_id=f"rv-{oid}",
                                       properties=dict(Rating=random.choice([4, 5, 5, 5]), ProductName="VitaGlow Glow Capsules")))
    profiles.append(dict(email=email, first_name=fn, last_name=ln, properties=dict(
        test_profile=True, total_orders=on, lifetime_spend=round(spent, 2), vip=(on >= 2 or spent >= 150),
        ship_name=f"{fn} {ln}", ship_address="600 Montgomery St, San Francisco, CA 94111",
        last_carrier="USPS Priority Mail", last_tracking_url="https://example.com/track", last_eta="in 3 days",
        sms_consent=random.random() < 0.45,
        skin_goal=random.choices(["glow", "even", "smooth", None], [30, 20, 20, 30])[0],
        skin_check=(random.choice(["improved", "improved", "not_yet"]) if (NOW - start).days >= 90 and random.random() < 0.4 else None))))
root = os.path.join(os.path.dirname(__file__), "..", "data")
json.dump(profiles, open(f"{root}/profiles.json", "w"), indent=1)
json.dump(events, open(f"{root}/events.json", "w"), indent=1)
from collections import Counter
print(len(profiles), "profiles", Counter(e["metric"] for e in events), "vip", sum(p["properties"]["vip"] for p in profiles))
