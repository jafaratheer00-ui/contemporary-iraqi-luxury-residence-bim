"""plan_engine.py : draws furnished house plans from real coordinates (metres) and checks them. Used by options.py.
Origin (0,0) = outer corner of the plot at the street, left side seen from the street; +Y goes to the rear (same as Revit and 3ds Max)."""
import math
from shapely.geometry import Polygon, box, Point, LineString, MultiPolygon
from shapely.ops import unary_union
from shapely import affinity

S = 118                      # pixels per metre
INK, BRONZE, GOLD, DARKGOLD = "#1C1714", "#B88344", "#D4A869", "#7A4F28"
PAPER = "#FCF7EA"

FACE = {"N": (1, 0, 0, 1), "S": (-1, 0, 0, -1), "E": (0, -1, 1, 0), "W": (0, 1, -1, 0)}   # a,b,c,d : world = (a x + c y, b x + d y)

FLOOR = {"marble": "url(#marble)", "wood": "url(#wood)", "wet": "url(#wet)", "tile": "url(#tile)", "stone": "url(#stone)", "garage": "url(#garage)",
         "garden": "url(#garden)", "yard": "url(#yard)", "court": "url(#court)", "deck": "url(#deck)", "void": "#FFFFFF", "stair": "url(#marble)"}


def rect(t):
    return box(t[0], t[1], t[2], t[3])


def poly(g):
    if isinstance(g, (Polygon, MultiPolygon)): return g
    if len(g) == 4 and all(isinstance(v, (int, float)) for v in g): return rect(g)
    return Polygon(g)


# ---------------------------------------------------------------- furniture : every symbol has its back on y=0 and looks to +y, centred on x
def r_(x, y, w, h, r=.03, c="f"):
    return f'<rect x="{x:.3f}" y="{y:.3f}" width="{w:.3f}" height="{h:.3f}" rx="{r}" class="{c}"/>'


def c_(x, y, r, c="f"):
    return f'<circle cx="{x:.3f}" cy="{y:.3f}" r="{r:.3f}" class="{c}"/>'


def l_(x1, y1, x2, y2, c="l"):
    return f'<line x1="{x1:.3f}" y1="{y1:.3f}" x2="{x2:.3f}" y2="{y2:.3f}" class="{c}"/>'


def p_(d, c="f"):
    return f'<path d="{d}" class="{c}"/>'


def sofa(w=2.2, d=.92):
    n = max(1, round((w - .36) / .72)); cw = (w - .36) / n
    s = r_(-w/2, 0, w, d, .09, "f") + r_(-w/2, 0, w, .22, .08, "f2") + r_(-w/2, 0, .18, d, .07, "f2") + r_(w/2-.18, 0, .18, d, .07, "f2")
    for i in range(n): s += r_(-w/2+.18+i*cw+.012, .22, cw-.024, d-.25, .06, "f")
    for x in (-w/2+.42, w/2-.42): s += f'<rect x="{x-.19:.3f}" y=".2" width=".38" height=".2" rx=".07" class="ac" transform="rotate({12 if x<0 else -12} {x:.3f} .3)"/>'
    return s, box(-w/2, 0, w/2, d)


def lsofa(w=3.0, d=.95, leg=1.65, side="R"):
    k = 1 if side == "R" else -1
    s, _ = sofa(w, d)
    x0 = w/2 - .95 if k > 0 else -w/2
    s += r_(x0, d-.03, .95, leg-d+.03, .09, "f") + r_(x0+.04, d+.02, .87, leg-d-.06, .07, "f")
    s += r_((w/2-.2) if k > 0 else -w/2, 0, .2, leg*.72, .07, "f2")
    return s, unary_union([box(-w/2, 0, w/2, d), box(x0, 0, x0+.95, leg)])


def armchair(w=.84, d=.84):
    s = r_(-w/2, 0, w, d, .2, "f") + r_(-w/2+.13, .17, w-.26, d-.2, .12, "f2") + c_(0, .33, .13, "ac")
    return s, box(-w/2, 0, w/2, d)


def coffee(w=1.2, d=.7):
    return r_(-w/2, 0, w, d, .08, "t") + r_(-w/2+.07, .07, w-.14, d-.14, .05, "l") + c_(w*.18, d*.5, .09, "ac"), box(-w/2, 0, w/2, d)


def rtable(r=.45):
    return c_(0, r, r, "t") + c_(0, r, r-.07, "l") + c_(.08, r+.05, .08, "ac"), Point(0, r).buffer(r)


def side(r=.24):
    return c_(0, r, r, "t") + c_(0, r, .1, "ac"), Point(0, r).buffer(r)


def rug(w, d):
    return r_(-w/2, 0, w, d, .02, "rug") + r_(-w/2+.09, .09, w-.18, d-.18, .02, "rugl"), None


def bed(w=1.8, l=2.08):
    s = r_(-w/2-.06, 0, w+.12, .1, .03, "t") + r_(-w/2, .1, w, l-.1, .06, "f")
    n = 2 if w >= 1.35 else 1; pw = (w-.2)/n
    for i in range(n): s += r_(-w/2+.1+i*pw+.03, .16, pw-.06, .4, .09, "f2")
    s += r_(-w/2, .68, w, .2, .02, "ac") + r_(-w/2, .88, w, l-.88, .06, "f3") + l_(-w/2+.05, 1.42, w/2-.05, 1.42)
    return s, box(-w/2-.06, 0, w/2+.06, l)


def night(w=.48, d=.42):
    return r_(-w/2, 0, w, d, .02, "t") + c_(0, d/2, .11, "ac"), box(-w/2, 0, w/2, d)


def wardrobe(w=2.0, d=.6):
    n = max(2, round(w/.55)); s = r_(-w/2, 0, w, d, .01, "t") + l_(-w/2+.05, d*.45, w/2-.05, d*.45)
    for i in range(1, n): s += l_(-w/2+i*w/n, 0, -w/2+i*w/n, d)
    k = int((w-.2)/.13)
    for i in range(k): s += l_(-w/2+.13+i*.13, d*.18, -w/2+.16+i*.13, d*.78, "h")
    return s, box(-w/2, 0, w/2, d)


def tv(w=1.8, d=.38):
    return r_(-w/2, 0, w, d, .02, "t") + r_(-w/2+w*.14, .05, w*.72, .06, .01, "k"), box(-w/2, 0, w/2, d)


def console(w=1.2, d=.36):
    return r_(-w/2, 0, w, d, .02, "t") + c_(-w*.28, d/2, .08, "ac") + c_(w*.28, d/2, .1, "ac"), box(-w/2, 0, w/2, d)


def chair():
    return r_(-.22, .03, .44, .42, .09, "f2") + r_(-.23, 0, .46, .08, .04, "f"), box(-.23, 0, .23, .45)


def dining(w=2.2, d=1.0, side_n=3, heads=True):
    """table centred on (0,0), long side along x"""
    s = ""; c, _ = chair()
    for i in range(side_n):
        x = -w/2 + (i+.5)*w/side_n
        s += f'<g transform="translate({x:.3f} {-d/2-.36:.3f})">{c}</g><g transform="translate({x:.3f} {d/2+.36:.3f}) rotate(180)">{c}</g>'
    if heads:
        s += f'<g transform="translate({-w/2-.36:.3f} 0) rotate(-90)">{c}</g><g transform="translate({w/2+.36:.3f} 0) rotate(90)">{c}</g>'
    s += r_(-w/2, -d/2, w, d, .06, "t") + r_(-w/2+.08, -d/2+.08, w-.16, d-.16, .04, "l") + c_(0, 0, .13, "ac") + c_(-w*.22, 0, .06, "ac") + c_(w*.22, 0, .06, "ac")
    h = .36 if heads else 0
    return s, box(-w/2-h, -d/2-.36, w/2+h, d/2+.36)


def desk(w=1.2, d=.55):
    c, _ = chair()
    return r_(-w/2, 0, w, d, .02, "t") + r_(-.2, .1, .4, .26, .02, "k2") + f'<g transform="translate(0 {d+.38:.2f}) rotate(180)">{c}</g>', unary_union([box(-w/2, 0, w/2, d), box(-.23, d, .23, d+.38)])


def bench(w=1.2, d=.42):
    return r_(-w/2, 0, w, d, .08, "f2"), box(-w/2, 0, w/2, d)


def wc():
    return r_(-.2, 0, .4, .19, .04, "s") + p_("M -.18 .2 C -.2 .5 -.12 .66 0 .66 C .12 .66 .2 .5 .18 .2 Z", "s") + p_("M -.12 .26 C -.14 .48 -.08 .58 0 .58 C .08 .58 .14 .48 .12 .26 Z", "sl"), box(-.2, 0, .2, .66)


def vanity(w=.9, d=.5, n=1):
    s = r_(-w/2, 0, w, d, .02, "t")
    for i in range(n):
        x = -w/2 + (i+.5)*w/n
        s += f'<ellipse cx="{x:.3f}" cy="{d*.54:.3f}" rx="{min(.22,w/n*.38):.3f}" ry="{d*.33:.3f}" class="s"/>' + c_(x, d*.54, .025, "k") + l_(x, .05, x, .15, "k")
    return s, box(-w/2, 0, w/2, d)


def shower(w=1.0, d=1.0):
    s = r_(-w/2, 0, w, d, .01, "s") + r_(-w/2+.05, .05, w-.1, d-.1, .02, "sl") + c_(0, d/2, .05, "k")
    for a in range(0, 360, 45): s += l_(.09*math.cos(math.radians(a)), d/2+.09*math.sin(math.radians(a)), .17*math.cos(math.radians(a)), d/2+.17*math.sin(math.radians(a)))
    return s, box(-w/2, 0, w/2, d)


def tub(w=1.7, d=.78):
    return r_(-w/2, 0, w, d, .04, "s") + r_(-w/2+.07, .07, w-.14, d-.14, .26, "sl") + c_(w/2-.28, d/2, .035, "k"), box(-w/2, 0, w/2, d)


def counter(w, d=.6):
    return r_(-w/2, 0, w, d, .01, "t"), box(-w/2, 0, w/2, d)


def sink(w=.78):
    return r_(-w/2, .1, w, .4, .05, "s") + r_(-w/2+.05, .14, w/2-.08, .32, .04, "sl") + r_(.02, .14, w/2-.07, .32, .04, "sl") + l_(0, .04, 0, .2, "k"), None


def hob(w=.75):
    s = r_(-w/2, .07, w, .47, .03, "k2")
    for x in (-w*.28, 0, w*.28):
        for y in (.18, .42):
            if x or y > .3: s += c_(x, y, .065 if x else .09, "ring")
    return s, None


def fridge(w=.85, d=.72):
    return r_(-w/2, 0, w, d, .03, "s") + l_(0, d-.06, 0, .05) + l_(-w/2+.04, d-.05, w/2-.04, d-.05, "k"), box(-w/2, 0, w/2, d)


def tall(w=.6, d=.6):
    return r_(-w/2, 0, w, d, .01, "t") + l_(-w/2, 0, w/2, d) + l_(-w/2, d, w/2, 0), box(-w/2, 0, w/2, d)


def washer():
    return r_(-.3, 0, .6, .6, .03, "s") + c_(0, .3, .2, "sl") + c_(0, .3, .1, "sl"), box(-.3, 0, .3, .6)


def island(w=1.8, d=.9, stools=3):
    s = ""
    for i in range(stools): s += c_(-w/2 + (i+.5)*w/stools, d+.2, .17, "f2")
    return s + r_(-w/2, 0, w, d, .02, "t") + r_(-w/2+.05, .05, w-.1, d-.1, .02, "l") + (c_(0, d*.4, .1, "ac")), box(-w/2, 0, w/2, d+(.38 if stools else 0))


def car(w=1.95, l=4.95):
    h = w/2
    s = p_(f"M {-h+.12} .35 C {-h+.12} .08 {-h+.4} 0 0 0 C {h-.4} 0 {h-.12} .08 {h-.12} .35 L {h-.06} {l*.3} L {h-.06} {l*.78} C {h-.06} {l-.25} {h-.35} {l} 0 {l} C {-h+.35} {l} {-h+.06} {l-.25} {-h+.06} {l*.78} L {-h+.06} {l*.3} Z", "car")
    s += p_(f"M {-h+.24} {l*.30} C {-h*.5} {l*.255} {h*.5} {l*.255} {h-.24} {l*.30} L {h-.3} {l*.40} C {h*.4} {l*.375} {-h*.4} {l*.375} {-h+.3} {l*.40} Z", "glass2")
    s += p_(f"M {-h+.3} {l*.83} C {-h*.4} {l*.855} {h*.4} {l*.855} {h-.3} {l*.83} L {h-.33} {l*.745} L {-h+.33} {l*.745} Z", "glass2")
    s += r_(-h+.3, l*.42, w-.6, l*.31, .1, "car2") + l_(-h+.2, l*.41, -h+.2, l*.74) + l_(h-.2, l*.41, h-.2, l*.74)
    s += r_(-h-.1, l*.325, .17, .1, .03, "car") + r_(h-.07, l*.325, .17, .1, .03, "car")
    s += r_(-h+.2, .1, .34, .12, .04, "s") + r_(h-.54, .1, .34, .12, .04, "s")
    return s, box(-h, 0, h, l)


def tree(r=.9):
    import random
    rnd = random.Random(int(r*1000)); pts = []
    for i in range(26):
        a = i/26*2*math.pi; q = r*(.9+.13*rnd.random()); pts.append((q*math.cos(a), q*math.sin(a)))
    d = "M " + " L ".join(f"{x:.3f} {y:.3f}" for x, y in pts) + " Z"
    s = f'<path d="{d}" class="tr"/>'
    for k in range(9):
        a = k/9*2*math.pi+.3; s += f'<circle cx="{r*.5*math.cos(a):.3f}" cy="{r*.5*math.sin(a):.3f}" r="{r*.3:.3f}" class="tr2"/>'
    return s + c_(0, 0, .07, "t"), None


def shrubs(w=2.0, d=.45):
    n = max(2, round(w/.38)); s = r_(-w/2, 0, w, d, .02, "soil")
    for i in range(n): s += c_(-w/2+(i+.5)*w/n, d/2, min(d*.46, w/n*.55), "tr2")
    return s, box(-w/2, 0, w/2, d)


def water(w=2.4, d=.55):
    s = r_(-w/2, 0, w, d, .02, "stn") + r_(-w/2+.07, .07, w-.14, d-.14, .02, "wat")
    for i in range(3): s += l_(-w/2+.2+i*w*.3, d*.5, -w/2+.2+i*w*.3+w*.17, d*.5, "watl")
    return s, box(-w/2, 0, w/2, d)


def star8(r=.8):
    a = r*.7071; s = ""
    for k in (0, 45): s += f'<rect x="{-a:.3f}" y="{-a:.3f}" width="{2*a:.3f}" height="{2*a:.3f}" class="star" transform="rotate({k})"/>'
    return s + c_(0, 0, r*.36, "starl"), None


def acunit():
    return r_(-.42, 0, .84, .34, .03, "s") + c_(-.12, .17, .12, "sl"), box(-.42, 0, .42, .34)


# ---------------------------------------------------------------- floor
class Floor:
    def __init__(self, title):
        self.title = title; self.foot = None; self.rooms = {}; self.open_air = {}; self.cuts = []; self.doors = []; self.wins = []; self.items = []
        self.solids = []; self.site = []; self.fence = []; self.fencecut = []; self.over = []; self.labels = []; self.dims = []; self.raw = []; self.top = []; self.voids = []

    def room(self, k, name, g, floor="marble", kind="room", at=None, size=1.0, show=True, dims=None, stack=True):
        self.rooms[k] = dict(name=name, g=poly(g), floor=floor, kind=kind, at=at, size=size, show=show, dims=dims, stack=stack)

    def court(self, k, name, g, floor="court", at=None, size=1.0, dims=None, show=True):
        self.open_air[k] = dict(name=name, g=poly(g), floor=floor, kind="court", at=at, size=size, show=show, dims=dims, stack=True)

    def ground(self, k, name, g, floor="garden", at=None, size=1.0, dims=None, show=True, kind="site"):
        self.site.append(dict(k=k, name=name, g=poly(g), floor=floor, at=at, size=size, dims=dims, show=show, kind=kind, stack=True))

    def cut(self, *t): self.cuts.append(rect(t))

    def door(self, t, hinge="a", to="+", type="single", name="", split=.5):
        self.doors.append(dict(t=t, hinge=hinge, to=to, type=type, name=name, split=split))

    def win(self, t, type="win"): self.wins.append(dict(t=t, type=type))

    def put(self, sym, x, y, f="N", name="", block=True, layer="f"):
        s, fp = sym; a, b, c, d = FACE[f]
        g = affinity.affine_transform(fp, [a, c, b, d, x, y]) if fp is not None else None
        self.items.append(dict(s=s, m=(a, b, c, d, x, y), g=g if block else None, name=name, layer=layer))

    # geometry
    def door_sectors(self, d):
        x0, y0, x1, y1 = d["t"]; hor = (x1-x0) > (y1-y0); w = (x1-x0) if hor else (y1-y0); sg = 1 if d["to"] == "+" else -1
        out = []
        if d["type"] not in ("single", "double"): return out
        leaves = [(d["hinge"], w)] if d["type"] == "single" else [("a", w*d["split"]), ("b", w*(1-d["split"]))]
        for hg, lw in leaves:
            if hor:
                hx = x0 if hg == "a" else x1; hy = y1 if sg > 0 else y0; closed = 0 if hg == "a" else 180; opened = 90 if sg > 0 else -90
            else:
                hy = y0 if hg == "a" else y1; hx = x1 if sg > 0 else x0; closed = 90 if hg == "a" else -90; opened = 0 if sg > 0 else 180
            diff = (opened - closed + 540) % 360 - 180
            pts = [(hx, hy)] + [(hx+lw*math.cos(math.radians(closed+diff*i/16)), hy+lw*math.sin(math.radians(closed+diff*i/16))) for i in range(17)]
            out.append((Polygon(pts), (hx, hy), lw, closed, opened, diff))
        return out

    def walls(self):
        gone = [r["g"] for r in self.rooms.values()] + [r["g"] for r in self.open_air.values()] + self.cuts + [rect(d["t"]) for d in self.doors] + [rect(w["t"]) for w in self.wins] + [v for v in self.voids]
        w = self.foot.difference(unary_union(gone).buffer(1e-6))
        if self.solids: w = unary_union([w] + self.solids)
        return w

    def gross(self):
        return self.foot.area - sum(r["g"].area for r in self.open_air.values()) - sum(v.area for v in self.voids)


# ---------------------------------------------------------------- svg of a floor
class Draw:
    def __init__(self, ox, oy): self.ox, self.oy = ox, oy
    def X(self, x): return self.ox + S*x
    def Y(self, y): return self.oy - S*y

    def path(self, g, extra=""):
        if g.is_empty: return ""
        gs = g.geoms if hasattr(g, "geoms") else [g]; d = ""
        for p in gs:
            if not isinstance(p, Polygon): continue
            for ring in [p.exterior] + list(p.interiors):
                d += "M " + " L ".join(f"{self.X(x):.1f} {self.Y(y):.1f}" for x, y in ring.coords[:-1]) + " Z "
        return f'<path d="{d}" fill-rule="evenodd" {extra}/>'

    def line(self, x1, y1, x2, y2, extra): return f'<line x1="{self.X(x1):.1f}" y1="{self.Y(y1):.1f}" x2="{self.X(x2):.1f}" y2="{self.Y(y2):.1f}" {extra}/>'

    def item(self, it):
        a, b, c, d, x, y = it["m"]
        return f'<g transform="matrix({S*a:.4f} {-S*b:.4f} {S*c:.4f} {-S*d:.4f} {self.X(x):.2f} {self.Y(y):.2f})">{it["s"]}</g>'

    def text(self, x, y, t, size, fill=INK, weight=500, anchor="middle", rtl=True, rot=0, extra=""):
        px, py = self.X(x), self.Y(y); dr = "rtl" if rtl else "ltr"
        tr = f'transform="rotate({rot} {px:.1f} {py:.1f})"' if rot else ""
        return f'<text x="{px:.1f}" y="{py:.1f}" font-size="{size:.1f}" fill="{fill}" font-weight="{weight}" text-anchor="{anchor}" direction="{dr}" dominant-baseline="central" {tr} {extra}>{t}</text>'

    def label(self, r):
        if not r["show"] or not r["name"]: return ""
        g = r["g"]; x, y = r["at"] or (g.representative_point().x, g.representative_point().y); k = r["size"]
        if not r["stack"]:
            n = 43*k; tx = f'{r["name"]} <tspan fill="{DARKGOLD}" font-weight="600" font-size="{n*.86:.1f}">{g.area:.1f} م²</tspan>'; wd = (len(r["name"])*.52 + 6.2*.46)*n + 12; h = n*1.42
            if r["kind"] == "store" and g.bounds[2]-g.bounds[0] < 1.6: return f'<g transform="rotate(-90 {self.X(x):.1f} {self.Y(y):.1f})"><rect x="{self.X(x)-wd/2:.1f}" y="{self.Y(y)-h/2:.1f}" width="{wd:.1f}" height="{h:.1f}" rx="8" fill="{PAPER}" fill-opacity=".9"/><text x="{self.X(x):.1f}" y="{self.Y(y)+1:.1f}" font-size="{n:.1f}" font-weight="700" fill="{INK}" text-anchor="middle" direction="rtl" dominant-baseline="central">{tx}</text></g>'
            return f'<rect x="{self.X(x)-wd/2:.1f}" y="{self.Y(y)-h/2:.1f}" width="{wd:.1f}" height="{h:.1f}" rx="8" fill="{PAPER}" fill-opacity=".9"/><text x="{self.X(x):.1f}" y="{self.Y(y)+1:.1f}" font-size="{n:.1f}" font-weight="700" fill="{INK}" text-anchor="middle" direction="rtl" dominant-baseline="central">{tx}</text>'
        b = g.bounds; dm = r["dims"] if r["dims"] is not None else f"{b[2]-b[0]:.2f} × {b[3]-b[1]:.2f}"
        ar = f"{g.area:.1f} م²"
        n, m = 43*k, 31*k; lines = r["name"].split("|")
        h = (len(lines)*n*1.22 + m*1.3 + (m*1.3 if (dm and r["stack"]) else 0)) + 14*k
        wd = max(max(len(t) for t in lines)*n*.50, (len(dm)*m*.60) if (dm and r["stack"]) else 0, (len(ar) + (len(dm)+3 if (dm and not r["stack"]) else 0))*m*.60) + 26*k
        px, py = self.X(x), self.Y(y); top = py - h/2
        o = f'<rect x="{px-wd/2:.1f}" y="{top:.1f}" width="{wd:.1f}" height="{h:.1f}" rx="{12*k:.1f}" fill="{PAPER}" fill-opacity=".86"/>'
        yy = top + 7*k + n*.61
        for t in lines:
            o += f'<text x="{px:.1f}" y="{yy:.1f}" font-size="{n:.1f}" font-weight="700" fill="{INK}" text-anchor="middle" direction="rtl" dominant-baseline="central">{t}</text>'; yy += n*1.22
        yy += (m-n)*.61
        if dm and r["stack"]:
            o += f'<text x="{px:.1f}" y="{yy:.1f}" font-size="{m:.1f}" font-weight="500" fill="#4A3B30" text-anchor="middle" direction="ltr" dominant-baseline="central">{dm}</text>'; yy += m*1.3
        if dm and not r["stack"]:
            o += f'<text x="{px:.1f}" y="{yy:.1f}" font-size="{m:.1f}" font-weight="600" fill="{DARKGOLD}" text-anchor="middle" direction="rtl" dominant-baseline="central">{ar}</text>'
        else:
            o += f'<text x="{px:.1f}" y="{yy:.1f}" font-size="{m*1.06:.1f}" font-weight="700" fill="{DARKGOLD}" text-anchor="middle" direction="rtl" dominant-baseline="central">{ar}</text>'
        return o

    def dim(self, x1, y1, x2, y2, txt=None, size=31, col="#4A3B30"):
        hor = abs(y2-y1) < 1e-6; L = abs(x2-x1) if hor else abs(y2-y1); st = f'stroke="{col}" stroke-width="2"'
        o = self.line(x1, y1, x2, y2, st); t = .09
        for (x, y) in ((x1, y1), (x2, y2)):
            o += self.line(x-t, y-t, x+t, y+t, f'stroke="{col}" stroke-width="4"') + (self.line(x, y-.16, x, y+.16, st) if hor else self.line(x-.16, y, x+.16, y, st))
        txt = txt or f"{L:.2f}"
        mx, my = (x1+x2)/2, (y1+y2)/2
        w = len(txt)*size*.62+10
        if hor:
            if w > L*S*1.02: my += .24
            o += f'<rect x="{self.X(mx)-w/2:.1f}" y="{self.Y(my)-size*.62:.1f}" width="{w:.1f}" height="{size*1.24:.1f}" fill="{PAPER}"/>' + self.text(mx, my, txt, size, col, 600, rtl=False)
        else:
            if w > L*S*1.02: mx -= .24
            o += f'<rect x="{self.X(mx)-size*.62:.1f}" y="{self.Y(my)-w/2:.1f}" width="{size*1.24:.1f}" height="{w:.1f}" fill="{PAPER}"/>' + self.text(mx, my, txt, size, col, 600, rtl=False, rot=-90)
        return o

    def window(self, w):
        x0, y0, x1, y1 = w["t"]; hor = (x1-x0) > (y1-y0); o = self.path(rect(w["t"]), 'fill="#EAF1F1" stroke="#1C1714" stroke-width="2.4"')
        if w["type"] == "win":
            for k in (.36, .64):
                o += self.line(x0, y0+(y1-y0)*k, x1, y0+(y1-y0)*k, 'stroke="#5F8791" stroke-width="2.6"') if hor else self.line(x0+(x1-x0)*k, y0, x0+(x1-x0)*k, y1, 'stroke="#5F8791" stroke-width="2.6"')
        elif w["type"] == "glass":
            o += self.line(x0, (y0+y1)/2, x1, (y0+y1)/2, 'stroke="#5F8791" stroke-width="5"') if hor else self.line((x0+x1)/2, y0, (x0+x1)/2, y1, 'stroke="#5F8791" stroke-width="5"')
            L = (x1-x0) if hor else (y1-y0); n = max(2, round(L/1.0))
            for i in range(1, n):
                q = i/n
                o += self.line(x0+L*q, y0, x0+L*q, y1, 'stroke="#1C1714" stroke-width="3"') if hor else self.line(x0, y0+L*q, x1, y0+L*q, 'stroke="#1C1714" stroke-width="3"')
        else:                                                                    # sliding glass doors
            L = (x1-x0) if hor else (y1-y0); n = max(2, round(L/1.1)); step = L/n
            for i in range(n):
                k = .34 if i % 2 else .66
                o += self.line(x0+i*step-.03, y0+(y1-y0)*k, x0+(i+1)*step+.03, y0+(y1-y0)*k, 'stroke="#5F8791" stroke-width="6"') if hor else self.line(x0+(x1-x0)*k, y0+i*step-.03, x0+(x1-x0)*k, y0+(i+1)*step+.03, 'stroke="#5F8791" stroke-width="6"')
        return o

    def door(self, f, d):
        x0, y0, x1, y1 = d["t"]; hor = (x1-x0) > (y1-y0); o = self.path(rect(d["t"]), 'fill="#F3EADB"')
        for k in ((x0, y0, x0, y1), (x1, y0, x1, y1)) if hor else ((x0, y0, x1, y0), (x0, y1, x1, y1)): o += self.line(*k, 'stroke="#1C1714" stroke-width="4"')
        if d["type"] == "slide":
            L = (x1-x0) if hor else (y1-y0); sh = L*.42 * (1 if d["hinge"] == "a" else -1)
            o += self.line(x0-sh, (y0+y1)/2, x1-sh, (y0+y1)/2, f'stroke="{DARKGOLD}" stroke-width="7"') if hor else self.line((x0+x1)/2, y0-sh, (x0+x1)/2, y1-sh, f'stroke="{DARKGOLD}" stroke-width="7"')
        for sec, (hx, hy), lw, closed, opened, diff in f.door_sectors(d):
            ex, ey = hx+lw*math.cos(math.radians(opened)), hy+lw*math.sin(math.radians(opened)); cx, cy = hx+lw*math.cos(math.radians(closed)), hy+lw*math.sin(math.radians(closed))
            o += self.path(sec, 'fill="#D4A869" fill-opacity=".13"') + self.line(hx, hy, ex, ey, f'stroke="{DARKGOLD}" stroke-width="7" stroke-linecap="round"')
            o += f'<path d="M {self.X(ex):.1f} {self.Y(ey):.1f} A {lw*S:.1f} {lw*S:.1f} 0 0 {1 if diff > 0 else 0} {self.X(cx):.1f} {self.Y(cy):.1f}" fill="none" stroke="{BRONZE}" stroke-width="2.4"/>'
        return o

    def floor(self, f):
        o = ""
        for s in f.site: o += self.path(s["g"], f'fill="{FLOOR.get(s["floor"], s["floor"])}" stroke="#B9AA92" stroke-width="1.5"')
        for r in list(f.open_air.values()) + list(f.rooms.values()): o += self.path(r["g"], f'fill="{FLOOR.get(r["floor"], r["floor"])}"')
        for c in f.cuts: o += self.path(c, f'fill="{FLOOR["marble"]}"')
        o += "".join(self.item(i) for i in f.items if i["layer"] == "r")
        for q in f.raw: o += q(self)
        o += '<g filter="url(#soft)">' + "".join(self.item(i) for i in f.items if i["layer"] == "f") + "</g>"
        fence = unary_union([poly(p) for p in f.fence]) if f.fence else Polygon()
        if f.fencecut: fence = fence.difference(unary_union([rect(t) for t in f.fencecut]))
        if not fence.is_empty: o += self.path(fence, 'fill="#8C7B68" stroke="#3A2F27" stroke-width="2"')
        o += '<g filter="url(#wallsh)">' + self.path(f.walls(), f'fill="{INK}"') + "</g>"
        o += "".join(self.window(w) for w in f.wins) + "".join(self.door(f, d) for d in f.doors)
        for q in f.top: o += q(self)
        o += "".join(self.item(i) for i in f.items if i["layer"] == "t")
        o += "".join(self.label(r) for r in f.site) + "".join(self.label(r) for r in f.open_air.values()) + "".join(self.label(r) for r in f.rooms.values())
        for d in f.dims: o += self.dim(*d)
        return o


# ---------------------------------------------------------------- stairs
def flight(x0, y0, x1, y1, n, axis, hidden=False):
    """n treads between the two ends along the axis"""
    def q(D):
        da = 'stroke-dasharray="10 9"' if hidden else ""; o = D.path(box(x0, y0, x1, y1), f'fill="{"#FFFFFF" if not hidden else "none"}" fill-opacity=".55" stroke="#5A4A3E" stroke-width="2.4" {da}')
        for i in range(1, n):
            k = i/n; o += D.line(x0+(x1-x0)*k, y0, x0+(x1-x0)*k, y1, f'stroke="#5A4A3E" stroke-width="2" {da}') if axis == "x" else D.line(x0, y0+(y1-y0)*k, x1, y0+(y1-y0)*k, f'stroke="#5A4A3E" stroke-width="2" {da}')
        return o
    return q


def plate(x0, y0, x1, y1, hidden=False):
    return lambda D: D.path(box(x0, y0, x1, y1), f'fill="{"#FFFFFF" if not hidden else "none"}" fill-opacity=".55" stroke="#5A4A3E" stroke-width="2.4" {"stroke-dasharray=%s10 9%s" % (chr(34), chr(34)) if hidden else ""}')


def arrow(pts, txt=None, at=None, rot=0):
    def q(D):
        d = "M " + " L ".join(f"{D.X(x):.1f} {D.Y(y):.1f}" for x, y in pts)
        o = f'<path d="{d}" fill="none" stroke="{DARKGOLD}" stroke-width="4.5" marker-end="url(#arr)"/><circle cx="{D.X(pts[0][0]):.1f}" cy="{D.Y(pts[0][1]):.1f}" r="7" fill="{DARKGOLD}"/>'
        if txt: o += f'<rect x="{D.X(at[0])-len(txt)*8.2:.1f}" y="{D.Y(at[1])-19:.1f}" width="{len(txt)*16.4:.1f}" height="38" rx="8" fill="{PAPER}" fill-opacity=".9"/>' + D.text(at[0], at[1], txt, 27, DARKGOLD, 700, rot=rot)
        return o
    return q


def breakline(x0, y0, x1, y1):
    def q(D):
        mx, my = (x0+x1)/2, (y0+y1)/2; dx, dy = x1-x0, y1-y0; n = math.hypot(dx, dy); ux, uy = dx/n, dy/n; vx, vy = -uy, ux
        P = [(x0, y0), (mx-ux*.12, my-uy*.12), (mx-ux*.04+vx*.12, my-uy*.04+vy*.12), (mx+ux*.04-vx*.12, my+uy*.04-vy*.12), (mx+ux*.12, my+uy*.12), (x1, y1)]
        return '<path d="M ' + " L ".join(f"{D.X(a):.1f} {D.Y(b):.1f}" for a, b in P) + f'" fill="none" stroke="{INK}" stroke-width="3.4"/>'
    return q


def rail(x0, y0, x1, y1):
    return lambda D: D.line(x0, y0, x1, y1, f'stroke="{BRONZE}" stroke-width="8"') + D.line(x0, y0, x1, y1, f'stroke="{INK}" stroke-width="2"')


def dashed(g, col="#7A4F28", w=3):
    return lambda D: D.path(poly(g), f'fill="none" stroke="{col}" stroke-width="{w}" stroke-dasharray="16 11"')


def cross(g):
    def q(D):
        x0, y0, x1, y1 = g; st = 'stroke="#A89780" stroke-width="2.4"'
        return D.line(x0, y0, x1, y1, st) + D.line(x0, y1, x1, y0, st)
    return q


WIDTHS = (1.8, 1.6, 1.4, 1.2, 1.1, 1.0, .9, .8, .7, .6)
GUEST, FAMILY = "#9C3F2E", "#2F5D62"


def zone(g, txt=None, at=None):
    """guest suite : tinted and framed, so that the separation is seen at once"""
    def q(D):
        o = D.path(poly(g), f'fill="{GUEST}" fill-opacity=".085" stroke="{GUEST}" stroke-width="7" stroke-dasharray="26 14" stroke-opacity=".9"')
        return o
    return q


def route(pts, col, txt=None, at=None):
    def q(D):
        d = "M " + " L ".join(f"{D.X(x):.1f} {D.Y(y):.1f}" for x, y in pts); mk = "arG" if col == GUEST else "arF"
        o = f'<path d="{d}" fill="none" stroke="#fff" stroke-width="17" stroke-opacity=".75" stroke-linejoin="round"/><path d="{d}" fill="none" stroke="{col}" stroke-width="9" stroke-linejoin="round" marker-end="url(#{mk})"/>'
        if txt: o += f'<rect x="{D.X(at[0])-len(txt)*11.5-12:.1f}" y="{D.Y(at[1])-25:.1f}" width="{len(txt)*23+24:.1f}" height="50" rx="12" fill="{col}"/>' + D.text(at[0], at[1], txt, 33, "#fff", 700)
        return o
    return q


def slats(x0, y0, x1, y1):
    def q(D):
        up = (y1-y0) > (x1-x0); o = D.path(box(x0, y0, x1, y1), f'fill="{DARKGOLD}"'); n = int(((y1-y0) if up else (x1-x0))/.09)
        for i in range(n): o += D.line(x0, y0+.045+i*.09, x1, y0+.045+i*.09, 'stroke="#EBC98E" stroke-width="3"') if up else D.line(x0+.045+i*.09, y0, x0+.045+i*.09, y1, 'stroke="#EBC98E" stroke-width="3"')
        return o
    return q


# ---------------------------------------------------------------- checks
def check(name, gf, ff, rep):
    out = []
    def say(ok, t): out.append(("OK " if ok else "!! ") + t)
    for tag, f in (("GF", gf), ("FF", ff)):
        walls = f.walls(); inside = unary_union([r["g"] for r in f.rooms.values()] + [r["g"] for r in f.open_air.values()] + [s["g"] for s in f.site] + f.cuts)
        # 1 furniture through walls, furniture on furniture
        its = [i for i in f.items if i["g"] is not None]
        for i in its:
            a = i["g"].intersection(walls).area
            if a > .006: say(False, f"{tag} furniture in wall: {i['name'] or i['m'][4:]} {a:.3f}")
            b = i["g"].difference(inside.buffer(.005)).area
            if b > .01: say(False, f"{tag} furniture outside rooms: {i['name'] or i['m'][4:]} {b:.3f}")
        for a in range(len(its)):
            for b in range(a+1, len(its)):
                q = its[a]["g"].intersection(its[b]["g"]).area
                if q > .012: say(False, f"{tag} furniture overlap: {its[a]['name'] or its[a]['m'][4:]} / {its[b]['name'] or its[b]['m'][4:]} {q:.3f}")
        # 2 doors against doors, furniture, walls
        secs = [(d, s[0]) for d in f.doors for s in f.door_sectors(d)]
        for a in range(len(secs)):
            for b in range(a+1, len(secs)):
                if secs[a][0] is not secs[b][0] and secs[a][1].intersection(secs[b][1]).area > .004: say(False, f"{tag} doors hit: {secs[a][0]['name']} / {secs[b][0]['name']}")
            for i in its:
                if secs[a][1].intersection(i["g"]).area > .006: say(False, f"{tag} door {secs[a][0]['name']} hits furniture {i['name'] or i['m'][4:]}")
            if secs[a][1].buffer(-.03).intersection(walls).area > .004: say(False, f"{tag} door {secs[a][0]['name']} hits a wall")
        # 3 passages : free floor, shrunk by half the passage width, has to stay in one piece between all doors
        free = unary_union([r["g"] for r in f.rooms.values() if r["kind"] != "void"] + f.cuts).buffer(.002)
        stairs = unary_union([poly(b) for b in f.over]) if f.over else Polygon()
        free = free.difference(unary_union([i["g"] for i in its] + [stairs])) if its else free.difference(stairs)
        wide = []; pts = []
        for d in f.doors:
            x0, y0, x1, y1 = d["t"]; hor = (x1-x0) > (y1-y0); e = .32
            wide.append(box(x0-e, y0-.03, x1+e, y1+.03) if hor else box(x0-.03, y0-e, x1+.03, y1+e))
        for width in WIDTHS:
            er = free.buffer(-width/2+.001); pieces = list(er.geoms) if hasattr(er, "geoms") else [er]
            res = {}
            for d in f.doors:
                x0, y0, x1, y1 = d["t"]; hor = (x1-x0) > (y1-y0); mx, my = (x0+x1)/2, (y0+y1)/2
                for sg in (-1, 1):
                    p = Point(mx, (y1 if sg > 0 else y0)+sg*(width/2+.02)) if hor else Point((x1 if sg > 0 else x0)+sg*(width/2+.02), my)
                    host = [k for k, r in f.rooms.items() if r["g"].buffer(.01).contains(p)]
                    if not host: continue
                    near = [n for n, q in enumerate(pieces) if q.distance(p) < .28]
                    res[(d["name"], host[0])] = near
            rep.setdefault((name, tag), {})[width] = (pieces, res)
        # 4 rooms: every pair of doors of one room must share a piece
        rooms = {}
        for width in WIDTHS:
            _, res = rep[(name, tag)][width]
            for (dn, host), near in res.items(): rooms.setdefault(host, {}).setdefault(width, []).append((dn, set(near)))
        for host, byw in rooms.items():
            best = 0
            for width, lst in sorted(byw.items(), reverse=True):
                common = set.intersection(*[n for _, n in lst]) if lst else set()
                if common: best = width; break
            kind = f.rooms[host]["kind"]; need = {"pass": 1.4, "bath": .7, "wc": .7, "store": .6, "kitchen": 1.0, "bed": .9, "guest": 1.0, "stair": 0}.get(kind, 1.0)
            say(best >= need, f"{tag} clear way in {f.rooms[host]['name'] or host}: {best:.2f} m (needs {need:.2f})")
    return out
