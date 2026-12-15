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
    """Matches Favour's Klaviyo build: VG2 Post-purchase - 30-day supply journey."""
    c = Chart(3.2, 30, "Post-purchase flow · 30-day supply journey", "VitaGlow · as built in Klaviyo by Favour Odion")
    c.n("T", "trigger", 1, 0, ["TRIGGER · Joins post-purchase segment"], 300)
    c.n("F", "filter", 1, 1, ["FLOW FILTER", "Refund not requested"], 260)
    c.n("D0", "delay", 1, 2.2, ["Wait 1 day · 10 AM"], 170)
    c.n("S1", "split", 1, 3.0, ["SPLIT · Open support ticket?"], 250)
    c.n("PPH", "email", 2.15, 4.0, ["PPH · We saw your message", "No offers until it is fixed"], 250)
    c.n("X1", "exit", 2.15, 5.2, ["Exit"], 120)
    c.n("PP1", "email", 1, 4.0, ["PP1 · Welcome to your 30 days", "Day 1 · three things that help it work"], 290)
    c.n("D1", "delay", 1, 5.3, ["Wait 2 days"], 150)
    c.n("PP2", "email", 1, 6.1, ["PP2 · What to expect in week one", "Day 3 · product-aware tips"], 290)
    c.n("D2", "delay", 1, 7.4, ["Wait 4 days"], 150)
    c.n("PP3", "email", 1, 8.2, ["PP3 · How is week one going?", "Day 7 · one question, one tap"], 290)
    c.n("D3", "delay", 1, 9.5, ["Wait 2 days"], 150)
    c.n("S2", "split", 1, 10.3, ["SPLIT · Clicked an email", "since starting this flow?"], 260)
    c.n("PP3a", "email", 0.3, 11.6, ["PP3a · Review ask (engaged)", "Day 9 · would you share what works?"], 270)
    c.n("PP3b", "email", 1.7, 11.6, ["PP3b · Tips (quiet)", "Day 9 · three ways to get more from it"], 270)
    c.n("D4", "delay", 1, 13.0, ["Wait 5 days"], 150)
    c.n("S3", "split", 1, 13.8, ["SPLIT · Open support ticket?"], 250)
    c.n("X2", "exit", 2.15, 14.9, ["Exit · no offers while", "a ticket is open"], 200)
    c.n("PP4", "email", 1, 15.0, ["PP4 · What pairs well with your order", "Day 14 · cross-sell"], 300, True)
    c.n("D5", "delay", 1, 16.3, ["Wait 10 days"], 150)
    c.n("S4", "split", 1, 17.1, ["SPLIT · Ordered again?", "order_count more than 1"], 250)
    c.n("X3", "exit", 2.15, 18.2, ["Exit · already reordered"], 200)
    c.n("AB", "ab", 1, 18.4, ["A/B TEST · reorder reminder", "50/50 · winner picked by unique clicks"], 300)
    c.n("PP5A", "email", 0.3, 19.7, ["PP5 A · You have about 6 days left", "Day 24 · no gap in your routine"], 280)
    c.n("PP5B", "email", 1.7, 19.7, ["PP5 B · Order today, keep it going", "Day 24 · delivery 2 to 4 days in Lagos"], 280)
    c.n("D6", "delay", 1, 21.1, ["Wait 6 days"], 150)
    c.n("S5", "split", 1, 21.9, ["SPLIT · Ordered again?", "order_count more than 1"], 250)
    c.n("X4", "exit", 2.15, 23.0, ["Exit · already reordered"], 200)
    c.n("PP6", "email", 1, 23.2, ["PP6 · Thank you for staying with us", "Day 30 · 30 days done + Circle"], 300)
    c.n("X5", "exit", 1, 24.6, ["End of flow"], 140)
    c.chain(["T", "F", "D0", "S1"]); c.e("S1", "PPH", "Yes", "right"); c.e("PPH", "X1"); c.e("S1", "PP1", "No")
    c.chain(["PP1", "D1", "PP2", "D2", "PP3", "D3", "S2"])
    c.e("S2", "PP3a", "Yes"); c.e("S2", "PP3b", "No"); c.e("PP3a", "D4"); c.e("PP3b", "D4")
    c.e("D4", "S3"); c.e("S3", "X2", "Yes", "right"); c.e("S3", "PP4", "No")
    c.chain(["PP4", "D5", "S4"]); c.e("S4", "X3", "Yes", "right"); c.e("S4", "AB", "No")
    c.e("AB", "PP5A", "A"); c.e("AB", "PP5B", "B"); c.e("PP5A", "D6"); c.e("PP5B", "D6")
    c.e("D6", "S5"); c.e("S5", "X4", "Yes", "right"); c.e("S5", "PP6", "No"); c.e("PP6", "X5")
    c.save("post-purchase-flow", [
        "Starts the day after the customer joins the post-purchase segment. Anyone with an open support ticket gets a support email and no offers.",
        "Days 1 to 7 teach and check in. On day 9, people who clicked get a review ask and quiet people get tips. The cross-sell waits until day 14.",
        "Day 24: a reorder reminder about 6 days before a 30-day supply runs out, A/B tested. People who already reordered leave the flow. Gold bar = email with an offer."])

if __name__ == "__main__":
    order(); post(); print("ok")
