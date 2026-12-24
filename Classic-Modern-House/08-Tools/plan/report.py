"""report.py : measures the three options: daylight, wet rooms above wet rooms, stairs, separation of guests, areas."""
from options import OPTIONS
from shapely.ops import unary_union
from shapely.geometry import box

H = {"win": 1.6, "slide": 2.4, "glass": 2.6}
for k, fn in OPTIONS.items():
    o = fn(); g, f = o["gf"], o["ff"]
    print("=== option", k, "| built GF %.1f FF %.1f total %.1f | plot covered by GF walls %.0f%%" % (g.gross(), f.gross(), g.gross()+f.gross(), 100*unary_union([g.foot]).area/200))
    for tag, fl in (("GF", g), ("FF", f)):
        for n, r in fl.rooms.items():
            if r["kind"] != "bed": continue
            a = sum(max(w["t"][2]-w["t"][0], w["t"][3]-w["t"][1])*H[w["type"]] for w in fl.wins if box(*w["t"]).buffer(.03).intersects(r["g"]))
            print("  %s %-8s %5.1f m2  window/floor %3.0f%%" % (tag, n, r["g"].area, 100*a/r["g"].area))
    dry = unary_union([r["g"] for n, r in g.rooms.items() if r["kind"] in ("living", "guest", "bed") and n not in ("glob",)])
    for n, r in f.rooms.items():
        if r["floor"] == "wet" or n == "laun":
            print("  wet above dry room  %-6s %3.0f%%" % (n, 100*r["g"].intersection(dry).area/r["g"].area))
    guest = unary_union([g.rooms[n]["g"] for n in ("rec", "glob", "gwc")]); fam = unary_union([r["g"] for n, r in g.rooms.items() if n not in ("rec", "glob", "gwc")]); out = unary_union([s["g"] for s in g.site])
    link = [d["name"] for d in g.doors if box(*d["t"]).buffer(.03).intersects(guest) and box(*d["t"]).buffer(.03).intersects(fam)]
    ext = [d["name"] for d in g.doors if box(*d["t"]).buffer(.03).intersects(guest) and box(*d["t"]).buffer(.03).intersects(out)]
    print("  doors guest->family:", link, "| guest->outside:", ext)
    wcs = [r["g"].area for fl in (g, f) for r in fl.rooms.values() if r["kind"] == "wc"]; bs = [r["g"].area for fl in (g, f) for r in fl.rooms.values() if r["kind"] == "bath"]
    print("  smallest bath %.1f > largest wc %.1f : %s" % (min(bs), max(wcs), min(bs) > max(wcs)))
R = 3.60/22
print("stairs: 22 risers of %.1f mm, 2R+T with 280 mm tread = %.0f mm" % (R*1000, 2000*R+280))
print("headroom in the family WC below the stair, option 1: at the wall behind the pan %.2f, where one stands %.2f" % (13*R-.18, 13*R+(1.9-1.25)/.28125*R-.20))
print("headroom in the family WC below the stair, option 2: at the wall behind the pan %.2f, where one stands %.2f" % (11*R+(8.65-7.90)/.28*R-.20, 11*R+(8.65-7.20)/.28*R-.20))
