# VitaGlow A/B tests (illustrative numbers)

Two-sided two-proportion z-test, 95% confidence. One change per test. Numbers are made up for the case study.

## T1 · O1 Order confirmed · FAQ block (delivery, dosage, returns)
- A: No FAQ block · 101/2400 = 4.2%
- B: With FAQ block · 62/2400 = 2.6%
- Metric: Orders that led to a support ticket within 7 days
- z = -3.11, p = 0.0019
- Result: B wins (2.6% vs 4.2%). Roll out B.
- Why test it: Most tickets after an order ask where it is or how to take the capsules. Answering that in the first email should cut tickets.

## T2 · O3 Order delivered · Review incentive
- A: Review ask, no code · 139/2400 = 5.8%
- B: Review ask + THANKYOU10 (10% off) · 218/2400 = 9.1%
- Metric: Reviews left within 14 days
- z = 4.35, p = 0.0
- Result: B wins (9.1% vs 5.8%). Roll out B.
- Why test it: Reviews feed the proof in P3 and on the product page. The test checks whether 10% off is worth giving.

## T3 · P6 We miss you · Subject line
- A: {first}, we miss you (20% off inside) · 70/1100 = 6.4%
- B: Running low? 20% off your next bottle · 84/1100 = 7.6%
- Metric: Reorders within 7 days
- z = 1.17, p = 0.2421
- Result: No clear winner yet (7.6% vs 6.4%). Needs about 6,308 per version.
- Why test it: Tests a feeling-led subject against a practical refill reminder. Offer and send time stay the same.

## T4 · R1 Replenishment · When the reorder email fires
- A: Day 30 for everyone · 138/1200 = 11.5%
- B: 7 days before their bottle runs out · 196/1200 = 16.3%
- Metric: Reorders before the bottle ran out
- z = 3.42, p = 0.0006
- Result: B wins (16.3% vs 11.5%). Roll out B.
- Why test it: Day 30 is a guess. The bottle they bought tells you when they run out, so the reminder can land when it's useful.

