"""The two VitaGlow flows: order status (transactional) and post-purchase (marketing)."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import chart
chart.OUT = os.path.join(os.path.dirname(__file__), "..", "flowcharts")
from chart import Chart

SUB = "VitaGlow · rebuilt in Klaviyo by Favour Odion · illustrative build"

def order():
    c = Chart(3, 16, "Order status flow · confirmed, shipped, delivered", SUB)
    c.n("T", "trigger", 1, 0, ["TRIGGER · Placed Order", "Transactional: goes to every buyer"], 280)
    c.n("O1", "email", 1, 1.2, ["O1 · Your order has been confirmed", "Straight away · order details + FAQ", "A/B test T1: with vs without FAQ block"], 300)
    c.n("D1", "delay", 1, 2.6, ["Wait 1 day"], 150)
    c.n("S1", "split", 1, 3.4, ["SPLIT · Fulfilled Order", "since starting this flow?"], 250)
    c.n("D1b", "delay", 0, 3.5, ["Wait 1 more day"], 160)
    c.n("S1b", "split", 0, 4.2, ["SPLIT · Shipped yet?"], 200)
    c.n("Z1", "action", 0, 5.4, ["Zendesk ticket: order not", "shipped after 2 days"], 220)
    c.n("X1", "exit", 0, 6.4, ["Exit · support contacts", "the customer"], 200)
    c.n("A1", "action", 1, 4.6, ["Profile update: carrier,", "tracking link, arrival date"], 240)
    c.n("O2", "email", 1, 5.8, ["O2 · Your order is On The Way!", "Carrier, arrival date, Track Shipment", "VIP block only for VIP profiles"], 300)
    c.n("M1", "sms", 1, 7.2, ["S1 · SMS: on the way + tracking", "SMS-consented profiles only"], 260)
    c.n("D2", "delay", 1, 8.4, ["Wait 2 days"], 150)
    c.n("S2", "split", 1, 9.2, ["SPLIT · Delivered Shipment", "since starting this flow?"], 250)
    c.n("D2b", "delay", 2, 9.3, ["Wait 2 more days"], 170)
    c.n("S2b", "split", 2, 9.95, ["SPLIT · Delivered yet?"], 210)
    c.n("Z2", "action", 2, 11.2, ["Zendesk ticket: delivery", "check with the carrier"], 220)
    c.n("O3", "email", 1, 10.4, ["O3 · Your Order has Arrived", "Review ask + code THANKYOU10", "A/B test T2: with vs without the code"], 300, True)
    c.n("M2", "sms", 1, 11.8, ["S2 · SMS: arrived + how to start", "SMS-consented profiles only"], 260)
    c.n("X2", "exit", 1, 13, ["Exit · post-purchase flow", "runs alongside"], 220)
    c.chain(["T", "O1", "D1", "S1"]); c.e("S1", "A1", "Yes"); c.e("S1", "D1b", "No", "left")
    c.chain(["D1b", "S1b"]); c.e("S1b", "A1", "Yes", "right"); c.e("S1b", "Z1", "No"); c.e("Z1", "X1")
    c.chain(["A1", "O2", "M1", "D2", "S2"]); c.e("S2", "O3", "Yes"); c.e("S2", "D2b", "No", "right")
    c.chain(["D2b", "S2b"]); c.e("S2b", "O3", "Yes", "left"); c.e("S2b", "Z2", "No")
    c.chain(["O3", "M2", "X2"])
    c.save("order-flow", [
        "One flow tells the whole order story. Shipping details are saved on the profile when the order ships, so O2 and O3 can show them.",
        "If an order hasn't shipped or arrived on time, a Zendesk ticket opens so support reaches out first. Gold bar = email with a code.",
        "Live option: Shopify's Fulfilled Order and Delivered events can each start their own small flow instead. Same emails, same timing."])

def post():
    c = Chart(3, 30, "Post-purchase flow · runs beside the order flow", SUB)
    c.n("T", "trigger", 1, 0, ["TRIGGER · Placed Order"], 240)
    c.n("F", "filter", 1, 1, ["FLOW FILTERS", "Can receive email marketing · not in this flow in the last 90 days"], 440)
    c.n("S0", "split", 1, 2.3, ["SPLIT · First order ever?"], 230)
    c.n("Da", "delay", 0.3, 3.3, ["Wait 2 hours"], 150); c.n("Db", "delay", 1.7, 3.3, ["Wait 2 hours"], 150)
    c.n("P1", "email", 0.3, 4.1, ["P1 · Thank you for being awesome", "Brand welcome · Discover our story"], 270)
    c.n("P2", "email", 1.7, 4.1, ["P2 · Welcome back & your glow awaits", "Product care tips"], 270)
    c.n("D3", "delay", 1, 5.4, ["Wait 12 days (day 14)"], 200)
    c.n("S3", "split", 1, 6.2, ["SPLIT · Left a review", "since starting this flow?"], 240)
    c.n("P3", "email", 0.3, 7.4, ["P3 · See the glow difference", "Review ask · tap Dull, Dry or Patchy", "Tap saves skin_goal on the profile"], 270)
    c.n("D4", "delay", 1, 8.8, ["Wait 7 days (day 21)"], 200)
    c.n("S4", "split", 1, 9.6, ["SPLIT · VIP?", "2+ orders or $150+ spent"], 230)
    c.n("P4", "email", 0.3, 10.8, ["P4 · You've unlocked the Glow Lounge", "VIP early access: 50% off serum set"], 280, True)
    c.n("P5", "email", 1.7, 10.8, ["P5 · Glow Essential Kit", "$90 value · 20% off · cross-sell"], 260, True)
    c.band(0.3, 12.2, 1.7, 21, "REPLENISHMENT BRANCH · TIMED BY USE, NOT BY CALENDAR", "#f6efe2")
    c.n("AB4", "ab", 1, 12.4, ["A/B TEST T4 · random 50/50", "A: day 30 for all · B: timed by bottle"], 300)
    c.n("S5", "split", 1.7, 13.6, ["TRIGGER SPLIT · bottle bought", "supply_days on the order"], 250)
    c.n("Dfix", "delay", 0.3, 13.6, ["Wait until day 30"], 170)
    c.n("D5a", "delay", 1.2, 14.8, ["30-day bottle", "wait until day 23"], 170)
    c.n("D5b", "delay", 2.2, 14.8, ["60-day bottle", "wait until day 53"], 170)
    c.n("R1", "email", 1, 16.1, ["R1 · Runs out in ~7 days + what to add next", "Next product = the skin goal they tapped in P3", "No goal yet: Glow Essential Kit"], 330)
    c.n("D6", "delay", 1, 17.5, ["Wait 4 days"], 150)
    c.n("S6", "split", 1, 18.3, ["SPLIT · Ordered again", "since starting this flow?"], 240)
    c.n("M3", "sms", 0.3, 19.5, ["S3 · SMS: runs out in ~3 days", "SMS-consented profiles only"], 260)
    c.n("D7", "delay", 0.3, 20.5, ["Wait 2 days"], 150)
    c.n("P6", "email", 0.3, 21.3, ["P6 · We miss you · code GLOWBACK", "A/B test T3: two subject lines"], 290, True)
    c.n("D8", "delay", 1, 22.7, ["Wait until day 90", "(delay set per branch)"], 210)
    c.n("R2", "email", 1, 23.7, ["R2 · How's your skin after 90 days?", "One tap: It's better / Not yet", "Tap saves skin_check on the profile"], 300)
    c.n("D9", "delay", 1, 25.1, ["Wait 3 days"], 150)
    c.n("S7", "split", 1, 25.9, ["SPLIT · skin_check answer"], 230)
    c.n("R3", "email", 0, 27.1, ["R3 · Your glow is working!", "Auto-refill + review"], 230)
    c.n("R4", "email", 1, 27.1, ["R4 · Let's find what works", "3 questions · new recommendation"], 240)
    c.n("X2", "exit", 2, 27.1, ["No answer · exit", "stays in main segments"], 200)
    c.n("SEG", "action", 0.5, 28.3, ["Answers update segments:", "Improved → loyalty · Not yet → requalify"], 320)
    c.chain(["T", "F", "S0"]); c.e("S0", "Da", "Yes"); c.e("S0", "Db", "No")
    c.e("Da", "P1"); c.e("Db", "P2"); c.e("P1", "D3"); c.e("P2", "D3")
    c.e("D3", "S3"); c.e("S3", "P3", "No"); c.e("S3", "D4", "Yes"); c.e("P3", "D4")
    c.e("D4", "S4"); c.e("S4", "P4", "Yes"); c.e("S4", "P5", "No"); c.e("P4", "AB4"); c.e("P5", "AB4")
    c.e("AB4", "Dfix", "A"); c.e("AB4", "S5", "B"); c.e("S5", "D5a", "30 days"); c.e("S5", "D5b", "60 days")
    c.e("Dfix", "R1"); c.e("D5a", "R1"); c.e("D5b", "R1")
    c.chain(["R1", "D6", "S6"]); c.e("S6", "M3", "No"); c.e("S6", "D8", "Yes"); c.chain(["M3", "D7", "P6"]); c.e("P6", "D8")
    c.chain(["D8", "R2", "D9", "S7"]); c.e("S7", "R3", "Better"); c.e("S7", "R4", "Not yet"); c.e("S7", "X2", "No answer")
    c.e("R3", "SEG"); c.e("R4", "SEG")
    c.save("post-purchase-flow", [
        "First-time buyers get the brand welcome; repeat buyers get product care tips. People who already reviewed skip the review email.",
        "Replenishment branch: the reorder email fires 7 days before the bottle they bought runs out, and suggests the product for the skin goal they tapped in P3. Test T4 checks this against a flat day 30.",
        "Day 90: a one-tap check-in. Better goes to auto-refill and a review ask; Not yet gets 3 questions and a new recommendation. Answers feed Klaviyo segments. Gold bar = email with an offer."])

if __name__ == "__main__":
    order(); post(); print("ok")
