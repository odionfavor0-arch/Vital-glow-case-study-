"""VitaGlow emails: her 9 Figma designs (Notion portfolio) rebuilt as email-safe HTML.

Copy follows her designs. Small fixes are listed in FIXES. Klaviyo tags are used in
the klaviyo/ versions; preview/ versions show sample values.
"""
import html, os, re

P = "#7b1a8c"      # VitaGlow purple
PINK = "#f08ff0"   # frame
LP = "#f3a3f3"     # light pink panel
GOLD = "#b08a4f"   # buttons, logo
PLUM = "#5e3768"   # footer
INK = "#1d1d1b"
FONT = "Poppins, Helvetica Neue, Arial, sans-serif"
IMG = "images/"    # upload to Klaviyo image library and swap for hosted URLs before a live send

# Klaviyo placeholders. {first} etc. are swapped per version.
KV = {
    "first": "{{ first_name|default:'there' }}",
    "order_no": "{{ event.OrderNumber }}",
    "order_date": "{{ event.OrderDate }}",
    "total": "${{ event|lookup:'$value'|floatformat:2 }}",
    "ship_name": "{{ person|lookup:'ship_name' }}",
    "ship_addr": "{{ person|lookup:'ship_address' }}",
    "carrier": "{{ person|lookup:'last_carrier' }}",
    "eta": "{{ person|lookup:'last_eta' }}",
    "track_url": "{{ person|lookup:'last_tracking_url' }}",
    "items": "{% for item in event.Items %}{{ item.ProductName }} x {{ item.Quantity }} &nbsp; ${{ item.ItemPrice|floatformat:2 }}<br>{% endfor %}",
    "unsub": "{% unsubscribe 'Unsubscribe' %}",
    "prefs": "{% manage_preferences 'Manage preferences' %}",
    "address": "{{ organization.full_address }}",
    "goal_glow": "https://vitaglow.com/glow-difference?goal=glow", "goal_even": "https://vitaglow.com/glow-difference?goal=even",
    "goal_smooth": "https://vitaglow.com/glow-difference?goal=smooth",
    "weeks": "{{ person|lookup:'weeks_on_routine'|default:'a few' }}",
    "days_left": "{{ person|lookup:'days_until_empty'|default:'7' }}",
    "next_product": "{% if person|lookup:'skin_goal' == 'glow' %}Brightening Mask{% elif person|lookup:'skin_goal' == 'smooth' %}Boosts Skin Health{% elif person|lookup:'skin_goal' == 'even' %}Dark Circle Treatment{% else %}Glow Essential Kit{% endif %}",
    "next_line": "{% if person|lookup:'skin_goal' == 'glow' %}Licorice extract gives the skin a natural glow, on top of what the capsules do from the inside.{% elif person|lookup:'skin_goal' == 'smooth' %}Supports collagen production for smoother skin.{% elif person|lookup:'skin_goal' == 'even' %}Brightens dark circles and evens out the delicate under-eye area.{% else %}The mask, the under-eye treatment and the skin booster, together.{% endif %}",
    "next_img": "{% if person|lookup:'skin_goal' == 'glow' %}brightening-mask{% elif person|lookup:'skin_goal' == 'smooth' %}boost-kit{% elif person|lookup:'skin_goal' == 'even' %}dark-circle{% else %}mask-kit{% endif %}",
    "yes_url": "https://vitaglow.com/check-in?skin=improved", "no_url": "https://vitaglow.com/check-in?skin=not_yet",
}
PV = {
    "first": "Amaka", "order_no": "#6200600", "order_date": "Nov 26, 2025",
    "total": "$50.00", "ship_name": "Amaka Obi", "ship_addr": "600 Montgomery St, San Francisco, CA 94111",
    "carrier": "USPS Priority Mail", "eta": "Friday, Dec 01", "track_url": "#",
    "items": "VitaGlow Glow Capsules x 1 &nbsp; $50.00<br>",
    "unsub": "<a href='#' style='color:#fff'>Unsubscribe</a>",
    "prefs": "<a href='#' style='color:#fff'>Manage preferences</a>",
    "address": "2100 Market St, Suite 210, San Francisco, CA 94114, USA",
    "goal_glow": "#", "goal_even": "#", "goal_smooth": "#", "weeks": "4", "days_left": "7",
    "next_product": "Brightening Mask", "next_line": "Licorice extract gives the skin a natural glow, on top of what the capsules do from the inside.",
    "next_img": "brightening-mask", "yes_url": "#", "no_url": "#",
}

def fill(s, v): return re.sub(r"\{(\w+)\}", lambda m: v.get(m.group(1), m.group(0)), s)

def btn(label, href="#", dark=False):
    return (f'<table role="presentation" cellpadding="0" cellspacing="0" align="center" style="margin:18px auto"><tr>'
            f'<td style="background:{GOLD};border-radius:24px;box-shadow:0 4px 0 {"#3b1145" if dark else "#9a9a9a"}">'
            f'<a href="{href}" style="display:inline-block;padding:11px 30px;font:bold 15px {FONT};color:#fff;text-decoration:none">{label}</a>'
            f'</td></tr></table>')

def tracker(step):
    cells = ""
    for i, (lab, ico) in enumerate([("Order confirmed", "&#10003;"), ("Shipped", "&#9993;"), ("Delivered", "&#9744;")]):
        on = i < step
        bg = GOLD if on else "#ffffff"; fg = "#fff" if on else GOLD
        cells += (f'<td align="center" width="33%" style="font:11px {FONT};color:#fff">'
                  f'<div style="width:40px;height:40px;line-height:40px;border-radius:20px;border:3px solid #e9d7b4;background:{bg};color:{fg};font-size:18px;margin:0 auto 6px">{ico}</div>{lab}</td>')
    return f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="width:100%;margin:14px 0"><tr>{cells}</tr></table>'

def header(logo):
    mark = (f'<span style="font:bold 22px Georgia,serif;color:{GOLD}">vital</span> <span style="font:bold 22px Georgia,serif;color:{INK}">order</span>'
            if logo == "order" else f'<span style="font:22px Georgia,serif;color:{GOLD};letter-spacing:.5px">VitaGlow</span>')
    return (f'<tr><td style="padding:18px 22px 12px"><table role="presentation" width="100%" style="width:100%"><tr><td>{mark}</td>'
            f'<td align="right" style="font:bold 12px {FONT};color:{INK}"><a href="#" style="color:{INK};text-decoration:none">Shop</a> &nbsp; <a href="#" style="color:{INK};text-decoration:none">About</a></td></tr></table></td></tr>')

def footer():
    soc = " &nbsp; ".join(f'<a href="#" style="color:#fff;text-decoration:none;font:bold 13px {FONT}">{s}</a>' for s in ["Facebook", "Instagram", "X", "YouTube"])
    return (f'<tr><td style="background:{PLUM};padding:24px 20px;text-align:center;font:12px/1.7 {FONT};color:#fff">'
            f'<div style="font:22px Georgia,serif;color:{GOLD};margin-bottom:12px">VitaGlow</div>{soc}'
            f'<p style="margin:14px 0 0">support@vitaglow.com<br>+1-234-567-8910 · Mon–Fri 9am–5pm PT</p>'
            f'<p style="margin:12px 0 0">© VitaGlow · {{address}}</p>'
            f'<p style="margin:12px 0 0">{{unsub}} · {{prefs}} · <a href="#" style="color:#fff">Privacy Policy</a></p></td></tr>')

def img(name, alt, w=556, style=""):
    return f'<img src="{IMG}{name}.jpg" width="{w}" alt="{html.escape(alt)}" style="display:block;width:{w}px;max-width:100%;height:auto;border:0;{style}">'

def page(title, pre, logo, body):
    return f'''<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title>
<link href="https://fonts.googleapis.com/css2?family=Poppins:wght@400;600;700&display=swap" rel="stylesheet"></head>
<body style="margin:0;padding:0;background:#f1f1f4">
<div style="display:none;max-height:0;overflow:hidden">{html.escape(pre)}</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="width:100%;background:#f1f1f4"><tr><td align="center" style="padding:20px 0">
<table role="presentation" width="600" cellpadding="0" cellspacing="0" style="width:600px;max-width:100%;background:{PINK};padding:0 12px">
<tr><td style="padding:0 12px"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="width:100%;background:#fff">
{header(logo)}{body}{footer()}
</table></td></tr></table></td></tr></table></body></html>'''

def panel(inner, bg=P, pad="22px 26px", color="#fff", align="center"):
    return f'<tr><td style="background:{bg};padding:{pad};text-align:{align};font:15px/1.6 {FONT};color:{color}">{inner}</td></tr>'

def h(txt, size=28, color="#fff", extra=""):
    return f'<h1 style="margin:0 0 8px;font:bold {size}px/1.15 {FONT};color:{color};{extra}">{txt}</h1>'

def gap(px=12, bg="#fff"): return f'<tr><td style="height:{px}px;line-height:{px}px;background:{bg}">&nbsp;</td></tr>'

def product_row(image, name, line, flip=False):
    pic = f'<td width="220" valign="middle">{img(image, name, 220)}</td>'
    txt = (f'<td valign="middle" style="padding:0 16px;font:bold 15px/1.45 {FONT};color:{P}">{name}: <span style="font-weight:600">{line}</span>'
           f'<div style="margin-top:10px;font:bold 13px {FONT};letter-spacing:.5px"><a href="#" style="color:{P};text-decoration:none">SHOP NOW <span style="color:{GOLD}">&#187;&#187;</span></a></div></td>')
    return f'<tr><td style="padding:14px 18px"><table role="presentation" width="100%" style="width:100%"><tr>{txt + pic if flip else pic + txt}</tr></table></td></tr>'

# ---------------------------------------------------------------- order status (transactional)
def o1():
    b = panel(h("Your order has been confirmed") + "<p style='margin:0;font-size:14px'>We're so excited you chose VitaGlow. Welcome to glowing skin!</p>"
              + tracker(1) + btn("View Order", dark=True), pad="26px 22px")
    b += panel(f"<div style='font:bold 22px {FONT};color:{INK}'>Order details</div><div style='font-size:14px;color:{INK}'>Confirmation number <b style='color:{GOLD}'>{{order_no}}</b></div>", bg="#fff", pad="22px 22px 8px")
    b += (f'<tr><td style="padding:8px 24px 20px"><table role="presentation" width="100%" style="width:100%;border:2px solid #8c8c8c;font:13px/1.5 {FONT};color:{INK}">'
          f'<tr><td width="140" style="padding:10px">{img("order-thumb", "VitaGlow capsules", 120)}</td><td style="padding:10px">{{items}}<span style="color:#777">Ordered {{order_date}}</span></td></tr>'
          f'<tr><td colspan="2" style="border-top:1px solid #ccc;padding:10px"><b>Shipping to</b><br>{{ship_name}}<br>{{ship_addr}}</td></tr>'
          f'<tr><td colspan="2" style="border-top:1px solid #ccc;padding:10px;font-size:15px">Total <b style="float:right;font-size:17px">{{total}}</b></td></tr></table></td></tr>')
    b += panel(f"<div style='font:bold 18px {FONT}'>Questions about your order?</div><p style='margin:6px 0 0;font-size:14px'>Get quick answers on delivery timelines, dosage (2 capsules daily), ingredients, and returns.</p>" + btn("FAQ", dark=True), align="left", pad="20px 22px 6px")
    b += (f'<tr><td><table role="presentation" width="100%" style="width:100%"><tr><td width="55%" style="padding:18px;font:14px/1.6 {FONT};color:{INK}"><b>Customer love</b><br>'
          f'"Two weeks in and my skin looks fresher and I\'ve got more energy." <br>— Laura W.</td><td width="230">{img("laura", "Customer holding VitaGlow", 230)}</td></tr></table></td></tr>')
    return dict(id="O1", flow="order", title="Order confirmed", subject="Your VitaGlow order {order_no} is confirmed",
                pre="Here's everything you ordered, plus answers to common questions.", logo="order", body=b,
                when="Straight away, on Placed Order", original="o1",
                why="Confirms the order, answers the top support questions (delivery, dosage, returns) before they become tickets, and shows one review.")

def o2():
    b = panel(img("scooter", "Delivery panda on a scooter", 420, "margin:0 auto") + tracker(2)
              + f"<div style='font:26px {FONT}'>your order is</div><div style='font:bold 34px Georgia,serif;color:{GOLD}'>On The Way!</div>", pad="16px 22px 22px")
    b += panel(f"<b>Your order has now been shipped.</b><br>Your package is being delivered by {{carrier}} and is scheduled to arrive on <b>{{eta}}</b>." + btn("Track Shipment", "{track_url}"), bg="#fff", color=INK, pad="22px 26px 4px")
    b += panel(f"<table role='presentation' width='100%' style='font:12px/1.5 {FONT};color:#fff;text-align:left'><tr><td valign='top'><b>Order number</b><br>{{order_no}}<br><br><b>Ordered</b><br>{{order_date}}</td>"
               f"<td valign='top' align='right'><b>Shipping to</b><br>{{ship_name}}<br>{{ship_addr}}</td></tr></table>"
               f"<div style='margin:14px 0 6px;font:bold 16px {FONT}'>Total {{total}}</div><div style='font-size:12px'>We're grateful you trusted us with your glow journey &#9829;</div>", pad="20px 22px")
    b += panel(f"<div style='font:bold 26px Georgia,serif;color:{GOLD}'>Exclusive offer</div><p style='margin:6px 0;font-size:13px;color:#4a2350'>Our upcoming VitaGlow Radiance Serum is about to launch! Be the first to experience it. This early access is for VIP customers only.</p>"
               f"<a href='#' style='font:bold 13px {FONT};color:#4a2350;text-decoration:none'>SIGN UP <span style='color:{GOLD}'>&#187;&#187;</span></a>", bg=LP, pad="18px 26px")
    return dict(id="O2", flow="order", title="Order shipped", subject="Your VitaGlow order is on the way",
                pre="Track it any time. It's scheduled to arrive soon.", logo="order", body=b,
                when="When Fulfilled Order is recorded", original="o2",
                why="Gives the carrier, arrival date and one tracking button, so customers don't need to ask where the order is. The VIP block only shows to VIP profiles.")

def o3():
    b = panel(tracker(3) + h("Your Order has <span style='font-family:Georgia,serif'>Arrived</span>", 32)
              + "<p style='margin:0'>Your package has been successfully delivered. We hope you love your new glow &#9829;</p>"
              + "<p style='margin:14px 0 0'>If you have any questions or can't find your package, check with neighbors or your delivery location.</p>"
              + btn("View Your Order", dark=True) + img("boxes", "Package handed over", 520, "margin:0 auto"), pad="22px 22px 0")
    b += panel(f"<div style='background:{LP};padding:20px;border:3px solid {P}'><div style='font:bold 18px {FONT};color:{P}'>We'd love your feedback!</div>"
               f"<p style='margin:8px 0;color:#4a2350'>Tell us how your order went and enjoy a little thank-you gift from us! Leave a quick review and get 10% off your next purchase. Just use the code below at checkout.</p>"
               f"<div style='font:bold 18px {FONT};color:{P};letter-spacing:1px'>THANKYOU10</div>" + btn("Leave a Review") + "</div>", pad="14px 22px 22px")
    return dict(id="O3", flow="order", title="Order delivered", subject="Your VitaGlow order has arrived",
                pre="Tell us how it went and get 10% off your next order.", logo="order", body=b,
                when="When Delivered Shipment is recorded", original="o3",
                why="Closes the order loop, says what to do if the parcel can't be found, and asks for a review while the delivery is fresh (code THANKYOU10).")

# ---------------------------------------------------------------- post-purchase (marketing)
def p1():
    b = f'<tr><td style="background:{P}">{img("thankyou-hero", "VitaGlow founder in the studio", 556)}</td></tr>'
    b += panel(h("Thank you for being awesome!", 30) + f"<p style='margin:0 0 16px;font-size:14px'>Thanks for your purchase.</p><b>Hi {{first}},</b>"
               + "<p>Thank you for choosing VitaGlow! We're thrilled to have you as part of our glow-up family. Your journey to brighter, more radiant skin starts here.</p>"
               + "<p>Your order confirmation is already in your inbox, and we'll let you know the moment it ships.</p>" + btn("Discover our story", dark=True), pad="24px 26px")
    return dict(id="P1", flow="post", title="Thank you (first order)", subject="{first}, thank you for being awesome",
                pre="Welcome to the VitaGlow glow-up family.", logo="glow", body=b, when="2 hours after a first order", original="p1",
                why="A warm brand welcome for first-time buyers, kept apart from the receipt so the order email stays clean.")

def p2():
    b = panel(h("welcome back &amp;", 34) , bg=PLUM, pad="18px 22px 6px")
    b += f'<tr><td style="background:{PLUM}">{img("before-after", "Before and after using VitaGlow", 556)}</td></tr>'
    b += panel(h("Your glow awaits!", 22), bg=PLUM, pad="10px 22px")
    b += panel(f"Hi {{first}},<p>As part of our glow-up family, you're now all set to continue your journey toward brighter, smoother skin. In the coming days, we'll send you helpful tips and exclusive insights to get the most out of your products.</p>"
               "<p>In the meantime, check out our Product Care tips to keep your glow shining bright!</p>" + btn("explore product care", dark=True), pad="20px 26px")
    return dict(id="P2", flow="post", title="Welcome back (repeat order)", subject="Welcome back, {first}. Your glow awaits",
                pre="Product care tips to get the most out of your order.", logo="glow", body=b, when="2 hours after a repeat order", original="p4",
                why="Returning buyers don't need the brand story again, so they get product care tips instead.")

def p3():
    b = panel(h("SEE THE GLOW DIFFERENCE", 26)
              + f'<table role="presentation" width="100%" cellpadding="6" style="width:100%"><tr><td align="center"><div style="background:#fff;color:{GOLD};font:bold italic 24px Georgia,serif;padding:4px">bye!</div></td>'
              f'<td align="center"><div style="background:#fff;color:{GOLD};font:bold italic 24px Georgia,serif;padding:4px">hi!</div></td></tr>'
              f'<tr><td width="50%" align="center">{img("before-face", "Before", 240)}</td><td width="50%" align="center">{img("after-face", "After", 240)}</td></tr></table>'
              + f"<p style='margin:10px 0 2px;font-size:13px'>Tap the change you want most. We'll tailor your next tips.</p>"
              + "".join(f'<a href="{{goal_{k}}}" style="text-decoration:none;color:#fff"><table role="presentation" width="100%" style="width:100%;border-top:3px solid {PINK}"><tr><td width="50%" align="center" style="font:24px {FONT};padding:8px;border-right:3px solid {PINK};color:#fff">{a}</td><td align="center" style="font:24px {FONT};padding:8px;color:#fff">{z} &#8594;</td></tr></table></a>'
                        for k, a, z in [("glow", "Dull", "Radiant"), ("even", "Dry", "Even tone"), ("smooth", "Patchy", "Hydrated")])
              + btn("See more", dark=True), pad="22px 16px 6px")
    b += (f'<tr><td style="background:{P};padding:0 16px 16px"><table role="presentation" width="100%" style="width:100%;background:{LP}"><tr>'
          f'<td width="50%" style="padding:18px;font:bold 16px/1.5 {FONT};color:{P}">"I noticed results after just two weeks!"<br>— Amaka O.' + btn("Drop a Review") + '</td>'
          f'<td width="250">{img("amaka", "Amaka holding VitaGlow capsules", 250)}</td></tr></table></td></tr>')
    return dict(id="P3", flow="post", title="See the glow difference + review", subject="{first}, can you see the glow yet?",
                pre="Two weeks in is when most people notice. Tell us how it's going.", logo="glow", body=b, when="Day 14, only if no review yet", original="p2",
                why="Day 14 matches the 'two weeks' result in the review. Sets expectations, shows proof and asks people who haven't reviewed yet. Tapping Dull, Dry or Patchy saves their skin goal, which picks the product in the replenishment email.")

def p4():
    b = panel(h("YOU'VE UNLOCKED THE GLOW LOUNGE!", 30) + "<div style='font-size:20px;line-height:1.3'>Exclusive VIP Access<br>50% off your first 3-in-1 Radiance Serum Set!</div>", pad="26px 22px")
    b += panel(f"<b>Hi {{first}},</b><p>As a valued VIP customer, we're beyond excited to give you early access to our newest skin obsession, the VitaGlow Radiance Serum Set.</p>"
               "<p>It's your moment to elevate your glow routine. VIP perk: enjoy 50% off your first serum set when you shop through this link.</p>" + btn("Unlock My VIP Offer"),
               bg="#fff", color=P, pad="20px 30px 6px")
    b += panel(f"<b style='font-size:15px'>YOUR NEW FAVOURITE</b>", pad="10px")
    b += (f'<tr><td style="background:{P};padding:6px 14px 16px"><table role="presentation" width="100%" style="width:100%"><tr>'
          f'<td width="50%" style="padding:6px;font:bold 12px/1.4 {FONT};color:#fff;text-align:center">{img("brightening-mask", "Brightening Mask", 250, "border:4px solid #a24cb4;margin:0 auto 6px")}Brightening Mask: licorice extract for a natural glow</td>'
          f'<td width="50%" style="padding:6px;font:bold 12px/1.4 {FONT};color:#fff;text-align:center">{img("dark-circle", "Dark Circle Treatment", 250, "border:4px solid #a24cb4;margin:0 auto 6px")}Dark Circle Treatment: brightens the delicate under-eye area</td></tr></table></td></tr>')
    return dict(id="P4", flow="post", title="Glow Lounge (VIP)", subject="{first}, you've unlocked the Glow Lounge",
                pre="VIP early access: 50% off your first Radiance Serum Set.", logo="glow", body=b, when="Day 21, VIP customers", original="p3",
                why="VIPs get early access to the new serum set instead of a general discount, which rewards loyalty without training everyone to wait for sales.")

def p5():
    b = panel(h("Glow Essential Kit<br>Value: $90 | Save 20% Today!", 24) + "<p style='margin:6px 0 0'>Revitalize your skin with our Glow Essential Kit. A must-have beauty set.</p>"
              + f"<div style='display:inline-block;margin-top:12px;background:{GOLD};color:#fff;border-radius:50%;width:74px;height:74px;font:bold 22px/1.1 {FONT};padding-top:14px;box-sizing:border-box'>20%<br><span style='font-size:10px'>DISCOUNT</span></div>"
              + btn("Customize it", dark=True), pad="22px 22px 10px")
    b += product_row("mask-kit", "Brightening Mask", "contains licorice extract to give the skin a natural glow.")
    b += product_row("dark-circle-kit", "Dark Circle Treatment", "brightens dark circles and refreshes the delicate under-eye area.", True)
    b += product_row("boost-kit", "Boosts Skin Health", "supports collagen production for smoother skin.")
    b += f'<tr><td style="padding:0 0 18px">{btn("Build My Glow")}</td></tr>'
    return dict(id="P5", flow="post", title="Glow Essential Kit (cross-sell)", subject="Build your glow: 20% off the Glow Essential Kit",
                pre="The mask, the under-eye treatment and the skin booster, together.", logo="glow", body=b, when="Day 21, everyone else", original="p5",
                why="Non-VIP buyers get the kit that pairs with the capsules, so the second order is a bigger basket, not just a refill.")

def p6():
    b = panel(h("we miss you", 34) + img("miss-you-eyes", "Big cartoon eyes", 300, "margin:6px auto")
              + f"<div style='font:bold 22px {FONT}'>WE WANT TO HEAR FROM YOU!</div><div style='font:bold 15px {FONT}'>(And give you this)</div>"
              + f"<div style='display:inline-block;margin-top:12px;background:{GOLD};color:#fff;border-radius:50%;width:84px;height:84px;font:bold 24px/1.1 {FONT};padding-top:18px;box-sizing:border-box'>20%<br><span style='font-size:10px'>DISCOUNT</span></div>"
              + btn("Shop now!", dark=True), pad="22px 22px 14px")
    b += f'<tr><td style="height:26px;background:{GOLD};border-radius:0 0 50% 50%"></td></tr>'
    b += panel(f"Hi {{first}},<p>We get it, life moves fast. But here's the thing: we haven't forgotten about you, and neither should you forget about the radiant glow.</p>"
               "<p><b>Enjoy 20% OFF</b> your next order with code <b>GLOWBACK</b>, because your best self deserves it.</p>", bg="#fff", color=P, pad="20px 30px 26px")
    return dict(id="P6", flow="post", title="We miss you (reorder nudge)", subject="{first}, we miss you (20% off inside)",
                pre="Your next order is 20% off with code GLOWBACK.", logo="glow", body=b, when="2 days after the SMS, only if no reorder", original="p6",
                why="The last nudge for people who still haven't reordered after the replenishment email and the SMS. Only they get the GLOWBACK code.")

# ---------------------------------------------------------------- replenishment branch (her LinkedIn method, added for this case study)
def r1():
    b = panel(h("Your capsules run out in about {days_left} days", 28) + "<p style='margin:0'>You've been on your glow routine for {weeks} weeks. Reorder now so there's no gap.</p>" + btn("Reorder my capsules", dark=True), pad="26px 24px 10px")
    b += panel(f"<div style='font:bold 13px {FONT};letter-spacing:1px;color:{GOLD}'>WHAT TO ADD NEXT</div><div style='font:bold 22px {FONT};color:{P};margin:4px 0 10px'>Your next step: {{next_product}}</div>"
               + f'<img src="{IMG}{{next_img}}.jpg" width="260" alt="Your next product" style="display:block;width:260px;max-width:100%;margin:0 auto;border:4px solid {LP}">'
               + f"<p style='margin:12px 0 0'>You told us the change you want most. {{next_line}}</p>" + btn("Add it to my routine"), bg="#fff", color=INK, pad="22px 28px 6px")
    b += panel("<b>Hi {first},</b> this isn't a random offer. It's the next step in the routine you started, timed to your bottle, not to our calendar.", bg=LP, color="#4a2350", pad="16px 26px")
    return dict(id="R1", flow="post", title="Reorder + what to add next", subject="{first}, your capsules run out in about a week",
                pre="Plus the next step for the change you want most.", logo="glow", body=b, when="7 days before their bottle runs out", original=None,
                why="Fires from the bottle they bought, not a blanket day 30. The cross-sell is the product that matches the skin goal they tapped in P3, so it reads as the next step, not a sale.")

def r2():
    btn2 = lambda lab, href, bg, fg: (f'<td width="50%" align="center" style="padding:6px"><a href="{href}" style="display:block;background:{bg};color:{fg};border-radius:14px;'
                                      f'padding:22px 10px;font:bold 18px {FONT};text-decoration:none">{lab}</a></td>')
    b = panel(h("How's your skin after 90 days?", 30) + "<p style='margin:0'>One tap. No forms.</p>", pad="28px 24px 18px")
    b += (f'<tr><td style="background:{P};padding:0 18px 24px"><table role="presentation" width="100%" style="width:100%"><tr>'
          + btn2("&#10003; It's better", "{yes_url}", GOLD, "#fff") + btn2("Not yet", "{no_url}", "#fff", P) + '</tr></table></td></tr>')
    b += panel("Hi {first}, you've been glowing with us for about three months. Your answer tells us what to send you next, so you only get what's useful.", bg="#fff", color=P, pad="20px 30px 24px")
    return dict(id="R2", flow="post", title="Day-90 routine check-in", subject="{first}, quick question about your skin",
                pre="One tap tells us what to send you next.", logo="glow", body=b, when="Day 90, everyone still in the flow", original=None,
                why="A one-click survey. Each button saves skin_check on the profile, so the answer becomes a Klaviyo segment straight away.")

def r3():
    b = f'<tr><td style="background:{P}">{img("before-after", "Before and after", 556)}</td></tr>'
    b += panel(h("Your glow is working!", 30) + "<p>Hi {first}, love to hear it. Keep it going without thinking about it: set up auto-refill and your capsules arrive before you run out.</p>"
               + "<p style='font-size:14px'>Skip, pause or cancel any time.</p>" + btn("Set up auto-refill", dark=True), pad="22px 26px")
    b += panel(f"<b>Your glow, your words.</b> Share how it's going and help someone else start their routine." + btn("Leave a Review"), bg=LP, color="#4a2350", pad="18px 26px 4px")
    return dict(id="R3", flow="post", title="Improved: keep it going", subject="Your glow is working, {first}",
                pre="Never run out: set up auto-refill.", logo="glow", body=b, when="Right after they tap 'It's better'", original=None,
                why="Happy customers are the best time to ask for a subscription and a review.")

def r4():
    b = panel(h("Let's find what works for you", 28) + "<p>Hi {first}, thanks for being honest. Every skin is different, so let's adjust your routine instead of guessing.</p>"
              + "<p style='font-size:14px'>Answer 3 quick questions: your main skin concern, how often you take your capsules, and what else is in your routine.</p>" + btn("Update my routine", dark=True), pad="24px 26px")
    b += panel(f"<b>Not sure? Talk to us.</b><p style='margin:6px 0 0'>Reply to this email and our team will look at your routine with you.</p>", bg="#fff", color=P, pad="18px 26px 22px")
    return dict(id="R4", flow="post", title="Not yet: requalify", subject="{first}, let's adjust your routine",
                pre="3 quick questions so we can recommend something that fits.", logo="glow", body=b, when="Right after they tap 'Not yet'", original=None,
                why="Instead of losing them quietly, it asks again and recommends something different. Their new answers update the profile and segments.")

EMAILS = [o1(), o2(), o3(), p1(), p2(), p3(), p4(), p5(), p6(), r1(), r2(), r3(), r4()]

SMS = [
    dict(id="S1", flow="order", when="With O2, when Fulfilled Order is recorded",
         text="VitaGlow: Your order {order_no} is on the way with {carrier}. Track it here: vtgl.co/t/8F2K Reply STOP to opt out."),
    dict(id="S2", flow="order", when="With O3, when Delivered Shipment is recorded",
         text="VitaGlow: Your order has arrived! Start with 2 capsules daily. Questions? Just reply here. Reply STOP to opt out."),
    dict(id="S3", flow="post", when="4 days after R1, no reorder, SMS consent",
         text="VitaGlow: Hi {first}, your capsules run out in about 3 days. Reorder in one tap: vtgl.co/r/Q7 Reply STOP to opt out."),
]

FIXES = [
    "Thank-you email: 'We'll send you an order confirmation shortly' became 'Your order confirmation is already in your inbox', because the confirmation now goes out first.",
    "Glow Lounge email: the body said 10% off while the headline said 50% off. Both now say 50%.",
    "Spelling: confirmed, delivered, favourite, glow awaits.",
]

def render():
    root = os.path.join(os.path.dirname(__file__), "..")
    for e in EMAILS:
        doc = page(e["title"], e["pre"], e["logo"], e["body"])
        open(f"{root}/emails/klaviyo/{e['id']}.html", "w").write(fill(doc, KV).replace("{{ ", "{{ ").replace("${{ event", "${{ event"))
        open(f"{root}/emails/preview/{e['id']}.html", "w").write(fill(doc, PV).replace('src="images/', 'src="../../images/'))
    # klaviyo subject lines with tags
    import json
    json.dump([dict(id=e["id"], subject=fill(e["subject"], KV), preview=e["pre"]) for e in EMAILS],
              open(f"{root}/emails/klaviyo/subjects.json", "w"), indent=1)
    print("rendered", len(EMAILS))

if __name__ == "__main__":
    render()
