#!/usr/bin/env python3
"""Generate the line diagrams for the trailer fit-out as inline SVG fragments.

Units: feet. Output: dict name -> svg string, written to svg_out/*.svg and svg_out/all.json.
Colors use CSS variables so the HTML page can theme them; the standalone .svg files
get a fixed palette substituted in.
"""
import json, os, math

W = 98 / 12          # interior width, ft
L = 20.0             # box length, ft
NOSE = 2.5           # V-nose depth at center, ft
H = 7.0              # interior height, ft
AXLE = 11.0          # axle centerline from box front wall, ft
COUPLER = -6.0       # coupler position, ft (negative = ahead of box)
LEVER = AXLE - COUPLER

INK = "var(--ink)"
MUTED = "var(--muted)"
LINE = "var(--line)"
ACC = "var(--copper)"
ACC2 = "var(--steel)"
FILL = "var(--panel)"
FILL2 = "var(--panel2)"
BG = "var(--bg)"

FONT = 'font-family="var(--mono)"'

def t(x, y, s, size=11, anchor="start", color=INK, weight="normal", rot=None, extra=""):
    tr = f' transform="rotate({rot} {x:.1f} {y:.1f})"' if rot is not None else ""
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" '
            f'fill="{color}" font-weight="{weight}" {FONT}{tr}{extra}>{s}</text>')

def rect(x, y, w, h, fill=FILL, stroke=INK, sw=1.2, dash=None, rx=0, extra=""):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fill}" '
            f'stroke="{stroke}" stroke-width="{sw}" rx="{rx}"{d}{extra}/>')

def line(x1, y1, x2, y2, stroke=INK, sw=1.2, dash=None, extra=""):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{stroke}" stroke-width="{sw}"{d}{extra}/>'

def poly(pts, fill="none", stroke=INK, sw=1.2, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    p = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    return f'<polygon points="{p}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>'

def dim_h(x1, x2, y, label, color=MUTED):
    """horizontal dimension line with ticks"""
    out = [line(x1, y, x2, y, color, 1), line(x1, y - 5, x1, y + 5, color, 1), line(x2, y - 5, x2, y + 5, color, 1),
           t((x1 + x2) / 2, y - 4, label, 10.5, "middle", color)]
    return "\n".join(out)

def dim_v(x, y1, y2, label, color=MUTED):
    out = [line(x, y1, x, y2, color, 1), line(x - 5, y1, x + 5, y1, color, 1), line(x - 5, y2, x + 5, y2, color, 1),
           t(x - 5, (y1 + y2) / 2, label, 10.5, "middle", color, rot=-90)]
    return "\n".join(out)


# --------------------------------------------------------------------------- plan view
def plan_view():
    s = 34.0
    ox, oy = 175.0, 110.0           # px of trailer front-wall / curb-wall corner
    def X(ft): return ox + ft * s
    def Y(ft): return oy + (W - ft) * s      # ft measured from driver wall (bottom of drawing)
    vw, vh = 930, 500
    o = []
    o.append(f'<svg viewBox="0 0 {vw} {vh}" role="img" aria-label="Plan view of the trailer interior with shelving zones, staging area, axle line and door" style="max-width:100%;height:auto">')
    o.append('<defs><pattern id="hatch" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
             f'<line x1="0" y1="0" x2="0" y2="8" stroke="{ACC2}" stroke-width="1" opacity="0.6"/></pattern>'
             f'<marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{INK}"/></marker></defs>')
    # tongue stub
    o.append(line(X(-NOSE), Y(W / 2), X(-NOSE) - 60, Y(W / 2), INK, 3))
    o.append(line(X(-NOSE) - 60, Y(W / 2) - 7, X(-NOSE) - 60, Y(W / 2) + 7, INK, 3))
    o.append(t(X(-NOSE) - 30, Y(W / 2) - 12, "to coupler", 10, "middle", MUTED))
    o.append(t(X(-NOSE) - 30, Y(W / 2) + 20, "6 ft ahead", 10, "middle", MUTED))
    # shell: box + nose
    o.append(rect(X(0), Y(W), L * s, W * s, BG, INK, 2.2))
    o.append(poly([(X(0), Y(W)), (X(-NOSE), Y(W / 2)), (X(0), Y(0))], BG, INK, 2.2))
    o.append(line(X(0), Y(W), X(0), Y(0), INK, 1, "4 4"))   # front wall line (open)
    # wheel wells
    for y0 in (0, W - 1.0):
        o.append(rect(X(8.5), Y(y0 + 1.0), 5.5 * s, 1.0 * s, "none", MUTED, 1, "3 3"))
    o.append(t(X(11.25), Y(0.45), "wheel well", 9.5, "middle", MUTED))
    o.append(t(X(11.25), Y(W - 0.55), "wheel well", 9.5, "middle", MUTED))
    # axles
    for ax in (AXLE - 1.4, AXLE + 1.4):
        o.append(line(X(ax), Y(W) - 6, X(ax), Y(0) + 6, MUTED, 1, "2 3"))
    o.append(line(X(AXLE), Y(W) - 14, X(AXLE), Y(0) + 14, ACC2, 1.5, "6 3"))
    o.append(t(X(AXLE), Y(0) + 30, f"axle centerline  {AXLE:.0f} ft", 10.5, "middle", ACC2, "bold"))
    # staging zone
    o.append(rect(X(7), Y(6.3), 7 * s, 4.5 * s, "url(#hatch)", ACC2, 1.2, "5 3", 2))
    o.append(t(X(10.5), Y(4.3) - 6, "EQUIPMENT STAGING", 11, "middle", ACC2, "bold"))
    o.append(t(X(10.5), Y(4.3) + 8, "day-load units strapped to E-track", 9.5, "middle", ACC2))
    o.append(t(X(10.5), Y(4.3) + 20, "7 to 14 ft, centered just ahead of the axles", 9.5, "middle", ACC2))
    # aisle label
    o.append(t(X(3.0), Y(4.3), "60 in aisle", 10, "middle", MUTED))
    o.append(t(X(16.6), Y(4.6), "open floor", 10, "middle", MUTED))
    o.append(t(X(16.6), Y(4.0), "light, bulky items only", 9.5, "middle", MUTED))

    # driver wall units (bottom)
    units_d = [
        (0, 5, 1.5, "D1  Heavy tool shelving", "18 in deep"),
        (5, 9, 1.67, "D2  Workbench", "20 in deep, bins above"),
        (9, 13, 1.33, "D3  Line set peg rack", "copper on pegs"),
        (13, 17, 1.17, "D4  Light shelving", "14 in deep"),
        (17, 20, 0.83, "D5  Pad slot rack", "10 in"),
    ]
    for x1, x2, d, lab, sub in units_d:
        o.append(rect(X(x1), Y(d), (x2 - x1) * s, d * s, FILL, INK, 1.3))
        cx = X((x1 + x2) / 2)
        if d < 1.0:
            o.append(t(cx, Y(d) - 6, lab, 10, "middle", INK, "bold"))
        else:
            o.append(t(cx, Y(d) + 15, lab, 10, "middle", INK, "bold"))
        if sub and d >= 1.3:
            o.append(t(cx, Y(d) + 27, sub, 9, "middle", MUTED))
    # overhead trough (dashed, above D2..D5)
    o.append(rect(X(5), Y(0.67), 15 * s, 0.67 * s, "none", ACC, 1.3, "6 3"))
    o.append(t(X(12.5), Y(0) + 14, "dashed: overhead trough above 76 in, line hide, PVC, EMT (5 to 20 ft)", 9.5, "middle", ACC))

    # curb wall units (top)
    o.append(rect(X(0), Y(W), 1.5 * s, 0.5 * s, FILL, INK, 1.3))
    o.append(t(X(0.75), Y(W - 0.5) + 12, "C1", 9.5, "middle", INK, "bold"))
    # door gap + swing
    o.append(line(X(1.5), Y(W), X(4.5), Y(W), BG, 3))
    o.append(line(X(1.5), Y(W), X(4.5), Y(W), MUTED, 1, "3 3"))
    r = 3 * s
    o.append(f'<path d="M {X(1.5):.1f} {Y(W):.1f} L {X(1.5):.1f} {Y(W) - r:.1f} A {r:.1f} {r:.1f} 0 0 1 {X(4.5):.1f} {Y(W):.1f}" fill="none" stroke="{MUTED}" stroke-width="1" stroke-dasharray="3 3"/>')
    o.append(t(X(3.0), Y(W) + 30, "side door 36 in", 10, "middle", MUTED))
    o.append(t(X(3.0), Y(W) + 42, "keep landing clear", 9, "middle", MUTED))
    o.append(rect(X(5), Y(W), 6 * s, 1.33 * s, FILL, INK, 1.3))
    o.append(t(X(8), Y(W - 1.33) - 24, "C2  Electrical and parts shelving", 10, "middle", INK, "bold"))
    o.append(t(X(8), Y(W - 1.33) - 12, "16 in deep", 9, "middle", MUTED))
    o.append(rect(X(11), Y(W), 9 * s, 0.5 * s, "none", INK, 1.3, "6 3"))
    o.append(t(X(15.5), Y(W - 0.5) - 5, "C3 step ladder hooks, high (extension ladder rides on the roof rack)", 9.5, "middle", INK))
    o.append(rect(X(14), Y(W - 0.5), 2 * s, 1.0 * s, FILL2, INK, 1.3))
    o.append(t(X(15), Y(W - 1.5) - 14, "C4 torch locker", 9.5, "middle", INK, "bold"))
    o.append(t(X(15), Y(W - 1.5) - 3, "vented", 9, "middle", MUTED))
    o.append(rect(X(16.5), Y(W - 0.5), 1.5 * s, 1.0 * s, FILL2, INK, 1.3))
    o.append(t(X(17.25), Y(W - 1.5) - 14, "C5 hand", 9.5, "middle", INK, "bold"))
    o.append(t(X(17.25), Y(W - 1.5) - 3, "truck", 9.5, "middle", INK, "bold"))
    o.append(rect(X(18.5), Y(W - 0.5), 1.5 * s, 1.0 * s, FILL2, INK, 1.3))
    o.append(t(X(19.25), Y(W - 1.5) - 14, "C6 vac,", 9.5, "middle", INK, "bold"))
    o.append(t(X(19.25), Y(W - 1.5) - 3, "cloths", 9.5, "middle", INK, "bold"))

    # nose contents
    o.append(rect(X(-1.1), Y(W / 2 + 1.85), 1.0 * s, 3.7 * s, FILL, INK, 1.3))
    for i in range(4):
        cy = Y(W / 2 + 1.85 - 0.46 - i * 0.925)
        o.append(f'<circle cx="{X(-0.6):.1f}" cy="{cy:.1f}" r="{0.4 * s:.1f}" fill="{FILL2}" stroke="{INK}" stroke-width="1"/>')
    o.append(t(X(0.25), Y(1.95), "N1 cylinder rack (4), pumps on shelf above", 9.5, "start", INK, "bold"))
    # bin panels on nose walls
    for sign in (1, -1):
        p1 = (X(-2.0), Y(W / 2 + sign * 0.2 * W / NOSE * 0.5 * 0))
    o.append(line(X(-1.9), Y(W / 2 + (W / 2) * (0.6 / NOSE)) , X(-0.3), Y(W / 2 + (W / 2) * (2.2 / NOSE)), ACC, 4))
    o.append(line(X(-1.9), Y(W / 2 - (W / 2) * (0.6 / NOSE)) , X(-0.3), Y(W / 2 - (W / 2) * (2.2 / NOSE)), ACC, 4))
    o.append(t(X(0.25), Y(6.0), "N2 bin panels on both nose walls", 9.5, "start", ACC, "bold"))

    # E-track
    o.append(line(X(5), Y(1.72), X(17), Y(1.72), ACC2, 2))
    o.append(line(X(5), Y(W - 1.4), X(14), Y(W - 1.4), ACC2, 2))
    o.append(t(X(14.2), Y(1.72) - 5, "E-track at 24 and 48 in", 9, "start", ACC2))

    # labels for sides
    o.append(t(X(10), Y(W) - 46, "CURB SIDE (passenger)", 10.5, "middle", MUTED, "bold", extra=' letter-spacing="1"'))
    o.append(t(X(10), Y(0) + 52, "DRIVER SIDE", 10.5, "middle", MUTED, "bold", extra=' letter-spacing="1"'))
    o.append(t(X(-0.4), Y(W) - 46, "FRONT", 10.5, "middle", MUTED, "bold", extra=' letter-spacing="1"'))
    o.append(t(X(20), Y(W) - 46, "REAR  (ramp door)", 10.5, "middle", MUTED, "bold", extra=' letter-spacing="1"'))
    # dimensions
    o.append(dim_h(X(0), X(20), Y(0) + 72, "20 ft 0 in box"))
    o.append(dim_h(X(-NOSE), X(0), Y(0) + 72, "30 in nose"))
    o.append(dim_v(X(20) + 30, Y(W), Y(0), "98 in interior (8.5 ft outside)"))
    o.append("</svg>")
    return "\n".join(o)


# --------------------------------------------------------------------------- elevations
def elevation(side):
    s = 34.0
    ox, oy = 60.0, 50.0
    def X(ft): return ox + ft * s
    def Yh(ft): return oy + (H - ft) * s         # height above floor
    vw, vh = 60 + int(L * s) + 60, int(oy + H * s) + 110
    o = []
    title = "driver" if side == "driver" else "curb"
    o.append(f'<svg viewBox="0 0 {vw} {vh}" role="img" aria-label="Interior elevation of the {title} side wall showing shelf heights" style="max-width:100%;height:auto">')
    o.append(rect(X(0), Yh(H), L * s, H * s, BG, INK, 2))
    # wheel well
    o.append(rect(X(8.5), Yh(0.83), 5.5 * s, 0.83 * s, FILL2, MUTED, 1, "3 3"))
    o.append(t(X(11.25), Yh(0.3), "wheel well 10 in", 9, "middle", MUTED))
    # height ticks
    for hft, lab in ((1, "12"), (2, "24"), (3, "36"), (4, "48"), (5, "60"), (6, "72"), (7, "84 in")):
        o.append(line(X(0) - 6, Yh(hft), X(0), Yh(hft), MUTED, 1))
        o.append(t(X(0) - 9, Yh(hft) + 4, lab, 9, "end", MUTED))
    for xft in range(0, 21, 2):
        o.append(line(X(xft), Yh(0), X(xft), Yh(0) + 6, MUTED, 1))
        o.append(t(X(xft), Yh(0) + 18, f"{xft}", 9, "middle", MUTED))
    o.append(t(X(10), Yh(0) + 64, "feet from box front wall", 9.5, "middle", MUTED))

    def unit(x1, x2, shelves, label, sub=None, top=None):
        top = top if top is not None else max(shelves)
        o.append(rect(X(x1), Yh(top), (x2 - x1) * s, top * s, FILL, INK, 1.3))
        for h in shelves:
            o.append(line(X(x1), Yh(h), X(x2), Yh(h), INK, 1.6))
        o.append(t(X((x1 + x2) / 2), Yh(0) + 34, label, 10, "middle", INK, "bold"))
        if sub:
            o.append(t(X((x1 + x2) / 2), Yh(0) + 46, sub, 9, "middle", MUTED))

    def shelf_label(x, h, s_):
        o.append(t(X(x), Yh(h) - 4, s_, 8.5, "middle", MUTED))

    if side == "driver":
        unit(0, 5, [0.33, 1.83, 3.33, 4.67, 6.0], "D1 heavy tool shelving", "18 in deep, 2 in lips")
        shelf_label(2.5, 1.0, "vac pump, recovery machine, cases")
        shelf_label(2.5, 2.5, "drills, hammer drill, hole saws")
        shelf_label(2.5, 3.95, "bins: brazing, flare, tape")
        shelf_label(2.5, 5.3, "light boxes, PPE")
        shelf_label(2.5, 6.5, "open: long tools on hooks")
        # bench
        o.append(rect(X(5), Yh(3.0), 4 * s, 0.15 * s, INK, INK, 1))
        o.append(rect(X(5), Yh(1.33), 4 * s, 1.33 * s, FILL, INK, 1.3))
        o.append(line(X(5), Yh(0.33), X(9), Yh(0.33), INK, 1.6))
        o.append(rect(X(5), Yh(6.0), 4 * s, 1.5 * s, FILL, INK, 1.3))
        o.append(line(X(5), Yh(5.25), X(9), Yh(5.25), INK, 1.6))
        o.append(t(X(7), Yh(0) + 34, "D2 workbench 36 in high", 10, "middle", INK, "bold"))
        shelf_label(7, 3.3, "vise, flaring station")
        shelf_label(7, 0.9, "tool cases under bench")
        shelf_label(7, 4.9, "bins")
        shelf_label(7, 5.5, "bins")
        # copper rack
        o.append(rect(X(9), Yh(6.0), 4 * s, 6.0 * s, FILL, INK, 1.3))
        o.append(t(X(11), Yh(0) + 34, "D3 line set pegs", 10, "middle", INK, "bold"))
        for row_h in (5.3, 2.9):
            for i in range(3):
                cx = X(9.65 + i * 1.35)
                o.append(f'<circle cx="{cx:.1f}" cy="{Yh(row_h):.1f}" r="3" fill="{INK}"/>')
                o.append(f'<circle cx="{cx:.1f}" cy="{Yh(row_h) + 0.6 * s:.1f}" r="{0.6 * s:.1f}" fill="none" stroke="{ACC}" stroke-width="2.5"/>')
        o.append(line(X(9), Yh(1.2), X(13), Yh(1.2), INK, 1.6))
        shelf_label(11, 0.5, "soft copper rolls")
        # D4
        unit(13, 17, [1.17, 3.0, 4.67, 6.0], "D4 light shelving", "14 in deep")
        shelf_label(15, 2.0, "condensate pumps, brackets")
        shelf_label(15, 3.75, "wall sleeves, caps, covers")
        shelf_label(15, 5.3, "insulation, drain tubing")
        # D5 pads
        o.append(rect(X(17), Yh(3.3), 3 * s, 3.3 * s, FILL, INK, 1.3))
        for i in range(1, 6):
            o.append(line(X(17 + i * 0.5), Yh(3.3), X(17 + i * 0.5), Yh(0), INK, 1))
        o.append(rect(X(17), Yh(6.0), 3 * s, 2.7 * s, FILL, INK, 1.3))
        o.append(line(X(17), Yh(4.67), X(20), Yh(4.67), INK, 1.6))
        o.append(t(X(18.5), Yh(0) + 34, "D5 pad slots", 10, "middle", INK, "bold"))
        shelf_label(18.5, 1.5, "pads on edge")
        shelf_label(18.5, 4.0, "head boxes")
        shelf_label(18.5, 5.3, "straps")
        # trough
        o.append(rect(X(5), Yh(7.0), 15 * s, 0.67 * s, "none", ACC, 1.6, "6 3"))
        o.append(t(X(12.5), Yh(6.33) - 9, "overhead trough 76 to 84 in: line hide 4 and 6.5 ft, PVC, EMT", 9.5, "middle", ACC, "bold"))
    else:
        # C1 utility panel
        o.append(rect(X(0.3), Yh(2.4), 0.9 * s, 1.4 * s, FILL2, INK, 1.2, rx=3))
        o.append(t(X(0.75), Yh(0) + 34, "C1", 10, "middle", INK, "bold"))
        o.append(t(X(0.08), Yh(2.5) - 4, "fire ext.", 8, "start", MUTED))
        o.append(line(X(0.1), Yh(4.0), X(1.4), Yh(4.0), INK, 2))
        o.append(t(X(0.08), Yh(4.3) - 4, "chargers", 8, "start", MUTED))
        # door
        o.append(rect(X(1.5), Yh(6.3), 3 * s, 6.0 * s, "none", MUTED, 1.4, "5 3"))
        o.append(t(X(3), Yh(0) + 34, "side door", 10, "middle", INK, "bold"))
        o.append(t(X(3), Yh(2.9), "36 x 72 in", 9.5, "middle", MUTED))
        o.append(t(X(3), Yh(2.4), "keep landing clear", 9, "middle", MUTED))
        # C2
        unit(5, 11, [1.17, 2.67, 4.17, 5.5], "C2 electrical and parts", "16 in deep")
        shelf_label(8, 1.9, "disconnects, whips, MC cable coils")
        shelf_label(8, 3.4, "wire spools on dowel, conduit fittings")
        shelf_label(8, 4.8, "bins: anchors, screws, connectors")
        shelf_label(8, 5.9, "comm cable, surge")
        # ladder
        o.append(rect(X(11.5), Yh(6.5), 6.5 * s, 0.4 * s, FILL2, INK, 1.3))
        for i in range(1, 7):
            o.append(line(X(11.5 + i), Yh(6.5), X(11.5 + i), Yh(6.1), INK, 1))
        o.append(t(X(15.5), Yh(6.9) - 5, "C3 step ladder on hooks, 73 to 78 in (extension ladder on roof rack)", 10, "middle", INK, "bold"))
        # C4 torch locker
        o.append(rect(X(14), Yh(2.5), 2 * s, 2.5 * s, FILL2, INK, 1.3))
        o.append(t(X(15), Yh(0) + 34, "C4 torch locker", 10, "middle", INK, "bold"))
        shelf_label(15, 1.2, "vented, latched")
        # hand truck
        o.append(rect(X(16.5), Yh(4.0), 1.5 * s, 4.0 * s, "none", INK, 1.3, "4 3"))
        o.append(t(X(17.25), Yh(0) + 34, "C5", 10, "middle", INK, "bold"))
        shelf_label(17.25, 2.0, "hand truck")
        shelf_label(17.25, 1.5, "on bracket")
        # C6
        unit(18.5, 20, [1.17, 3.0, 4.67], "C6", "vac, cloths")
        # step ladder hooks
        # E-track
        for h in (2.0, 4.0):
            o.append(line(X(11), Yh(h), X(20), Yh(h), ACC2, 2.5))
        o.append(t(X(12.5), Yh(2.0) - 5, "E-track 24 and 48 in", 9, "middle", ACC2))

    o.append("</svg>")
    return "\n".join(o)


# --------------------------------------------------------------------------- lever chart + budget
BUDGET = [
    # name, lb, position ft
    ("N1 cylinder rack: 2 refrigerant, 1 nitrogen, 1 recovery, rack", 220, -0.6),
    ("N2 nose bins and small parts", 80, -1.2),
    ("D1 heavy tool shelving + vacuum pump, recovery machine, power tools", 560, 2.5),
    ("C1 extinguisher, chargers, batteries", 40, 0.8),
    ("D2 workbench, vise, cases, bins", 330, 7.0),
    ("C2 electrical shelving + disconnects, wire, fittings", 420, 8.0),
    ("D3 line sets and soft copper", 300, 11.0),
    ("Overhead trough + 20 sticks of line hide, pipe", 170, 12.5),
    ("D4 light shelving + contents", 160, 15.0),
    ("C3 step ladder on hooks", 25, 14.5),
    ("Roof rack + 28 ft extension ladder (outside, high)", 95, 10.0),
    ("C4 torch locker", 45, 15.0),
    ("C5 hand truck, C6 vac and cloths", 70, 18.0),
    ("D5 six condenser pads", 120, 18.5),
    ("Day load: 2 condensers, 2 heads (varies)", 360, 10.5),
]
EMPTY_TRAILER = 3300
EMPTY_TONGUE = 365

def budget_rows():
    rows = []
    tot_w = tot_t = 0
    for name, lb, x in BUDGET:
        share = (AXLE - x) / LEVER
        tongue = lb * share
        tot_w += lb; tot_t += tongue
        rows.append((name, lb, x, share, tongue))
    return rows, tot_w, tot_t

def lever_chart():
    vw, vh = 820, 300
    ml, mr, mt, mb = 60, 20, 30, 50
    pw, ph = vw - ml - mr, vh - mt - mb
    xmin, xmax = -2.5, 20.0
    ymin, ymax = -0.6, 0.9
    def X(ft): return ml + (ft - xmin) / (xmax - xmin) * pw
    def Y(v): return mt + (ymax - v) / (ymax - ymin) * ph
    o = []
    o.append(f'<svg viewBox="0 0 {vw} {vh}" role="img" aria-label="Share of an item\'s weight that lands on the hitch, by position along the trailer: 79 percent at the nose tip, zero at the axle centerline, minus 53 percent at the rear door" style="max-width:100%;height:auto">')
    # zone bands
    zones = [(-2.5, 0, "nose"), (0, 5, "front bay"), (5, 9, "mid bay"), (9, 14, "axle line"), (14, 20, "rear bay")]
    for i, (a, b, lab) in enumerate(zones):
        fill = FILL if i % 2 == 0 else BG
        o.append(rect(X(a), mt, X(b) - X(a), ph, fill, "none", 0))
        o.append(t((X(a) + X(b)) / 2, mt + 14, lab, 10, "middle", MUTED, extra=' letter-spacing="0.5"'))
    # grid
    for v in (-0.5, -0.25, 0, 0.25, 0.5, 0.75):
        o.append(line(ml, Y(v), ml + pw, Y(v), LINE if v != 0 else INK, 1 if v != 0 else 1.4))
        o.append(t(ml - 8, Y(v) + 4, f"{int(v*100):+d}%" if v else "0", 10, "end", MUTED))
    for ft in range(-2, 21, 2):
        o.append(line(X(ft), mt + ph, X(ft), mt + ph + 5, MUTED, 1))
        o.append(t(X(ft), mt + ph + 17, f"{ft}", 10, "middle", MUTED))
    o.append(t(ml + pw / 2, vh - 8, "feet from the box front wall  (nose tip at -2.5, rear door at 20)", 10.5, "middle", MUTED))
    o.append(t(14, mt + ph / 2, "share of item weight carried by the hitch", 10.5, "middle", MUTED, rot=-90))
    # axle marker
    o.append(line(X(AXLE), mt, X(AXLE), mt + ph, ACC2, 1.5, "6 3"))
    o.append(t(X(AXLE) + 5, mt + 30, "axle centerline", 10, "start", ACC2, "bold"))
    # the lever line
    y0, y1 = (AXLE - xmin) / LEVER, (AXLE - xmax) / LEVER
    o.append(line(X(xmin), Y(y0), X(xmax), Y(y1), ACC, 2.5))
    for ft, lab, dy, anchor in ((-2.5, f"{y0*100:.0f}% at nose tip", 20, "start"), (2.5, "50% at D1", -10, "start"), (11, "0 at axle", -10, "end"), (20, f"{y1*100:.0f}% at ramp (lifts the hitch)", -10, "end")):
        v = (AXLE - ft) / LEVER
        o.append(f'<circle cx="{X(ft):.1f}" cy="{Y(v):.1f}" r="4.5" fill="{ACC}" stroke="{BG}" stroke-width="2"/>')
        o.append(t(X(ft) + (6 if anchor == "start" else -6), Y(v) + dy, lab, 10, anchor, INK, "bold"))
    o.append("</svg>")
    return "\n".join(o)


if __name__ == "__main__":
    out = {
        "plan": plan_view(),
        "driver": elevation("driver"),
        "curb": elevation("curb"),
        "lever": lever_chart(),
    }
    rows, tw, tt = budget_rows()
    out["budget"] = {"rows": rows, "total_lb": tw, "total_tongue_added": tt,
                     "empty": EMPTY_TRAILER, "empty_tongue": EMPTY_TONGUE,
                     "gross": EMPTY_TRAILER + tw, "tongue": EMPTY_TONGUE + tt,
                     "pct": (EMPTY_TONGUE + tt) / (EMPTY_TRAILER + tw) * 100,
                     "ahead_pct": sum(lb for _, lb, x in BUDGET if x < AXLE) / tw * 100}
    os.makedirs("svg_out", exist_ok=True)
    # standalone svg files with a fixed palette for GitHub viewing
    pal = {"var(--ink)": "#1d2630", "var(--muted)": "#5d6b7a", "var(--line)": "#d5dae0", "var(--copper)": "#b5652a",
           "var(--steel)": "#3b6a8a", "var(--panel)": "#eef1f4", "var(--panel2)": "#dfe4ea", "var(--bg)": "#ffffff",
           'font-family="var(--mono)"': 'font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"'}
    for k in ("plan", "driver", "curb", "lever"):
        sv = out[k]
        for a, b in pal.items():
            sv = sv.replace(a, b)
        sv = sv.replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1)
        with open(f"svg_out/{k}.svg", "w") as f:
            f.write(sv)
    with open("svg_out/all.json", "w") as f:
        json.dump(out, f)
    b = out["budget"]
    print(f"payload {tw} lb, added tongue {tt:.0f} lb, gross {b['gross']} lb, tongue {b['tongue']:.0f} lb = {b['pct']:.1f}%, ahead of axle {b['ahead_pct']:.0f}%")
