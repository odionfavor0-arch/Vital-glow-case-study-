"""Flowchart drawing for the VitaGlow case study (SVG + PNG)."""
import html, os
import cairosvg
OUT = os.path.join(os.path.dirname(__file__), "..", "flowcharts")
G, CR, AC, TX = "#7b1a8c", "#f8ecfa", "#b08a4f", "#3e3a40"
FAM = "Liberation Sans, Helvetica, Arial, sans-serif"
LH = 16
ST = {
    "trigger": dict(fill=G, stroke=G, fg="#ffffff", rx=6),
    "filter": dict(fill="#ffffff", stroke=G, fg=TX, rx=6, dash=True),
    "split": dict(fill=CR, stroke=G, fg=G, rx=22),
    "ab": dict(fill="#f6efe2", stroke=AC, fg="#7a5d2c", rx=22),
    "delay": dict(fill="#ececec", stroke="#ececec", fg=TX, rx=16),
    "email": dict(fill="#ffffff", stroke="#1d1d1b", fg="#1d1d1b", rx=4),
    "action": dict(fill="#eee6f0", stroke="#c9b3cf", fg="#5e3768", rx=4),
    "sms": dict(fill="#fde8fd", stroke="#d36fd3", fg="#5e3768", rx=14),
    "exit": dict(fill="#ffffff", stroke="#bbbbbb", fg="#777777", rx=4, dash=True),
}
COLW, ROWH, LEFT, TOP = 260, 92, 150, 100

class Chart:
    def __init__(s, cols, rows, title, sub):
        s.w = int(LEFT * 2 + (cols - 1) * COLW); s.h = int(TOP + rows * ROWH + 120)
        s.nodes, s.edges, s.labels, s.boxes, s.bands = {}, [], [], [], []
        s.title, s.sub = title, sub
    def xy(s, col, row): return LEFT + col * COLW, TOP + row * ROWH
    def band(s, c1, r1, c2, r2, label, color):
        x1, y1 = s.xy(c1, r1); x2, y2 = s.xy(c2, r2)
        s.bands.append(f'<rect x="{x1-128}" y="{y1-30}" width="{x2-x1+256}" height="{y2-y1+100}" rx="10" fill="{color}" opacity="0.4"/>'
                       f'<text x="{x1-116}" y="{y1-12}" font-family="{FAM}" font-size="11.5" font-weight="bold" letter-spacing="1.5" fill="{G}">{html.escape(label)}</text>')
    def n(s, id, kind, col, row, lines, w=230, mark=None):
        x, y = s.xy(col, row); h = 18 + LH * len(lines)
        s.nodes[id] = (x, y, w, h); st = ST[kind]
        dash = ' stroke-dasharray="5 4"' if st.get("dash") else ""
        o = f'<rect x="{x-w/2}" y="{y}" width="{w}" height="{h}" rx="{st["rx"]}" fill="{st["fill"]}" stroke="{st["stroke"]}" stroke-width="1.5"{dash}/>'
        if kind == "email": o += f'<rect x="{x-w/2}" y="{y}" width="6" height="{h}" fill="{AC if mark else G}"/>'
        for i, l in enumerate(lines):
            o += f'<text x="{x}" y="{y+22+LH*i}" text-anchor="middle" font-family="{FAM}" font-size="{13 if i == 0 else 11.5}"{" font-weight=\"bold\"" if i == 0 else ""} fill="{st["fg"]}">{html.escape(l)}</text>'
        s.boxes.append(o)
    def e(s, a, b, label=None, side=None):
        ax, ay, aw, ah = s.nodes[a]; bx, by, bw, bh = s.nodes[b]
        if side:
            sx = ax - aw/2 if side == "left" else ax + aw/2; sy = ay + ah/2
            if abs((by + bh/2) - sy) < 3:
                ex = bx + bw/2 if side == "left" else bx - bw/2; pts = [(sx, sy), (ex, sy)]
            else: pts = [(sx, sy), (bx, sy), (bx, by)]
            lx, ly, anc = (sx + pts[1][0])/2, sy - 7, "middle"
        else:
            sx, sy = ax, ay + ah
            if abs(bx - ax) < 1: pts = [(sx, sy), (bx, by)]; lx, ly, anc = sx + 8, (sy + by)/2 + 4, "start"
            else:
                my = by - 20 if by - sy > 70 else sy + (by - sy)/2
                pts = [(sx, sy), (sx, my), (bx, my), (bx, by)]; lx, ly, anc = (sx + bx)/2, my - 6, "middle"
        s.edges.append('<path d="M' + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + '" fill="none" stroke="#9b958b" stroke-width="1.4" marker-end="url(#arr)"/>')
        if label: s.labels.append(f'<text x="{lx}" y="{ly}" text-anchor="{anc}" font-family="{FAM}" font-size="11.5" font-weight="bold" fill="{G}">{html.escape(label)}</text>')
    def chain(s, ids):
        for a, b in zip(ids, ids[1:]): s.e(a, b)
    def save(s, name, notes):
        s.h = int(max(y + h for _, y, _, h in s.nodes.values()) + 60)
        y = s.h; leg = ""
        x = 30
        for k, lab in [("trigger", "Trigger"), ("filter", "Flow filter"), ("split", "Split"), ("ab", "A/B test split"), ("delay", "Delay"), ("email", "Email"), ("action", "Profile update"), ("sms", "SMS"), ("exit", "Exit")]:
            st = ST[k]; dash = ' stroke-dasharray="5 4"' if st.get("dash") else ""
            leg += f'<rect x="{x}" y="{y}" width="24" height="15" rx="{min(st["rx"],7)}" fill="{st["fill"]}" stroke="{st["stroke"]}" stroke-width="1.5"{dash}/><text x="{x+31}" y="{y+12}" font-family="{FAM}" font-size="11.5" fill="{TX}">{lab}</text>'
            x += 128
            if x > s.w - 140: x = 30; y += 26
        import textwrap
        notes = [l for t in notes for l in textwrap.wrap(t, int((s.w - 60) / 6.4))]
        for i, t in enumerate(notes):
            leg += f'<text x="30" y="{y+40+17*i}" font-family="{FAM}" font-size="12" fill="{TX}">{html.escape(t)}</text>'
        s.h = int(y + 40 + 17 * len(notes) + 20)
        head = f'<text x="30" y="40" font-family="{FAM}" font-size="22" fill="{G}">{html.escape(s.title)}</text><text x="30" y="63" font-family="{FAM}" font-size="13" fill="{TX}">{html.escape(s.sub)}</text>'
        defs = '<defs><marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#9b958b"/></marker></defs>'
        svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{s.w}" height="{s.h}" viewBox="0 0 {s.w} {s.h}">{defs}<rect width="{s.w}" height="{s.h}" fill="#fff"/>{head}{"".join(s.bands)}{"".join(s.edges)}{"".join(s.boxes)}{"".join(s.labels)}{leg}</svg>'
        os.makedirs(OUT, exist_ok=True)
        open(f"{OUT}/{name}.svg", "w").write(svg)
        cairosvg.svg2png(bytestring=svg.encode(), write_to=f"{OUT}/{name}.png", scale=1.4)

SUB = "VitalGlow lifecycle case study · illustrative build by Favour Odion"
