"""sheet.py : puts the two floors of one option on one picture, in the look of Alam Al Khayal. Text only, the logo itself is not drawn here."""
import subprocess, pathlib, json
from plan_engine import S, INK, BRONZE, GOLD, DARKGOLD, PAPER, Draw

HERE = pathlib.Path(__file__).resolve().parent
FONTS = HERE / "fonts"
W, TOP, PH = 3000, 470, 20*S
H = TOP + PH + 210 + 530

DEFS = f"""
<defs>
<pattern id="marble" width="{S*.8}" height="{S*.8}" patternUnits="userSpaceOnUse"><rect width="100%" height="100%" fill="#F4EEE1"/><path d="M0 0H{S*.8}M0 0V{S*.8}" stroke="#E2D8C5" stroke-width="2.4"/></pattern>
<pattern id="wood" width="{S*1.2}" height="{S*.32}" patternUnits="userSpaceOnUse"><rect width="100%" height="100%" fill="#EBD8B8"/><path d="M0 0H{S*1.2}M0 {S*.16}H{S*1.2}M{S*.3} 0V{S*.16}M{S*.9} {S*.16}V{S*.32}" stroke="#D9C09A" stroke-width="1.8"/></pattern>
<pattern id="wet" width="{S*.3}" height="{S*.3}" patternUnits="userSpaceOnUse"><rect width="100%" height="100%" fill="#E1E8E7"/><path d="M0 0H{S*.3}M0 0V{S*.3}" stroke="#C6D2D1" stroke-width="1.8"/></pattern>
<pattern id="tile" width="{S*.6}" height="{S*.6}" patternUnits="userSpaceOnUse"><rect width="100%" height="100%" fill="#EFE6D6"/><path d="M0 0H{S*.6}M0 0V{S*.6}" stroke="#DCCFB9" stroke-width="2"/></pattern>
<pattern id="stone" width="{S*.9}" height="{S*.6}" patternUnits="userSpaceOnUse"><rect width="100%" height="100%" fill="#E8DFCD"/><path d="M0 0H{S*.9}M0 {S*.3}H{S*.9}M{S*.45} 0V{S*.3}M0 {S*.3}V{S*.6}" stroke="#CFC2AB" stroke-width="2.2"/></pattern>
<pattern id="garage" width="{S*.4}" height="{S*.4}" patternUnits="userSpaceOnUse"><rect width="100%" height="100%" fill="#DDD6C9"/><path d="M0 0H{S*.4}M0 {S*.2}H{S*.4}M{S*.2} 0V{S*.2}M0 {S*.2}V{S*.4}" stroke="#C9C0B0" stroke-width="1.8"/></pattern>
<pattern id="garden" width="{S*.5}" height="{S*.5}" patternUnits="userSpaceOnUse"><rect width="100%" height="100%" fill="#D5DAB4"/><path d="M12 20l4 -9M18 21l1 -10M40 47l4 -9M46 48l1 -10M30 12l3 -7" stroke="#B5BD8A" stroke-width="2"/></pattern>
<pattern id="yard" width="{S*.5}" height="{S*.5}" patternUnits="userSpaceOnUse"><rect width="100%" height="100%" fill="#E6DFD1"/><path d="M0 0H{S*.5}M0 0V{S*.5}" stroke="#D3C9B6" stroke-width="2"/></pattern>
<pattern id="court" width="{S*.55}" height="{S*.55}" patternUnits="userSpaceOnUse"><rect width="100%" height="100%" fill="#EADFC8"/><path d="M0 0H{S*.55}M0 0V{S*.55}" stroke="#D5C5A4" stroke-width="2.2"/></pattern>
<pattern id="deck" width="{S*.2}" height="{S*2}" patternUnits="userSpaceOnUse"><rect width="100%" height="100%" fill="#DEC7A0"/><path d="M0 0V{S*2}" stroke="#C6AA7C" stroke-width="2.4"/></pattern>
<marker id="arr" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="5.2" markerHeight="5.2" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{DARKGOLD}"/></marker>
<marker id="arG" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="4" markerHeight="4" orient="auto"><path d="M0 0L10 5L0 10z" fill="#9C3F2E"/></marker><marker id="arF" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="4" markerHeight="4" orient="auto"><path d="M0 0L10 5L0 10z" fill="#2F5D62"/></marker>
<filter id="soft" x="-3%" y="-3%" width="106%" height="106%"><feDropShadow dx="3" dy="4" stdDeviation="4" flood-color="#3A2A1C" flood-opacity=".28"/></filter>
<filter id="wallsh" x="-3%" y="-3%" width="106%" height="106%"><feDropShadow dx="4" dy="6" stdDeviation="6" flood-color="#2A1C10" flood-opacity=".33"/></filter>
</defs>"""

CSS = f"""
@font-face{{font-family:Alex;src:url({FONTS}/alexandria-arabic-wght-normal.woff2) format('woff2');font-weight:100 900;unicode-range:U+0600-06FF,U+0750-077F,U+0870-088E,U+0890-0891,U+0897-08E1,U+08E3-08FF,U+200C-200E,U+2010-2011,U+204F,U+2E41,U+FB50-FDFF,U+FE70-FE74,U+FE76-FEFC}}
@font-face{{font-family:Alex;src:url({FONTS}/alexandria-latin-wght-normal.woff2) format('woff2');font-weight:100 900;unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-200B,U+2013-2014,U+2018-201F,U+2022,U+2026,U+2032-2033,U+00D7,U+00B2}}
@font-face{{font-family:Kufi;src:url({FONTS}/reem-kufi-arabic-wght-normal.woff2) format('woff2');font-weight:400 700}}
*{{margin:0;padding:0;box-sizing:border-box}} body{{width:{W}px;height:{H}px;background:{PAPER};font-family:Alex,sans-serif;color:{INK};position:relative;overflow:hidden}}
svg text{{font-family:Alex,sans-serif}}
.f{{fill:#FFFDF8;stroke:#6B5643;stroke-width:.014}} .f2{{fill:#F1E6D4;stroke:#6B5643;stroke-width:.012}} .f3{{fill:#F8F1E4;stroke:#6B5643;stroke-width:.012}} .t{{fill:#D9BD92;stroke:#5E4733;stroke-width:.014}} .ac{{fill:#C08D50;stroke:#7A4F28;stroke-width:.009}}
.l{{fill:none;stroke:#8A7059;stroke-width:.011}} .h{{stroke:#8A7059;stroke-width:.012}} .k{{fill:#3A3029;stroke:#3A3029;stroke-width:.014}} .k2{{fill:#4A3F37;stroke:#2B231E;stroke-width:.01}} .ring{{fill:none;stroke:#D8C8B4;stroke-width:.014}}
.s{{fill:#FFFFFF;stroke:#5B6B6B;stroke-width:.014}} .sl{{fill:#F0F5F5;stroke:#8FA2A2;stroke-width:.011}} .rug{{fill:#E3CDA9;fill-opacity:.75;stroke:#B99563;stroke-width:.02}} .rugl{{fill:none;stroke:#B99563;stroke-width:.014}}
.car{{fill:#F7F4EE;stroke:#5C5046;stroke-width:.02}} .car2{{fill:#EDE7DC;stroke:#A4988A;stroke-width:.012}} .glass2{{fill:#A9BCC2;stroke:#5C6C72;stroke-width:.012}}
.tr{{fill:#9FAE72;fill-opacity:.82;stroke:#6E7D48;stroke-width:.018}} .tr2{{fill:#B7C489;fill-opacity:.85;stroke:#7E8D55;stroke-width:.01}} .soil{{fill:#CBB491;stroke:#8A7355;stroke-width:.014}}
.stn{{fill:#D8CAB0;stroke:#8A7355;stroke-width:.016}} .wat{{fill:#A8CBD1;stroke:#6B96A0;stroke-width:.012}} .watl{{stroke:#EAF5F6;stroke-width:.022}} .star{{fill:none;stroke:#B88344;stroke-width:.03}} .starl{{fill:none;stroke:#B88344;stroke-width:.018}}
.abs{{position:absolute}} .no{{right:80px;top:74px;width:172px;height:172px;border-radius:50%;background:{INK};color:{GOLD};font-size:104px;font-weight:700;display:flex;align-items:center;justify-content:center}}
.name{{right:290px;top:58px;font-size:104px;font-weight:800;line-height:1.25;direction:rtl;white-space:nowrap}} .idea{{right:290px;top:196px;font-size:47px;font-weight:400;color:#4A3B30;direction:rtl;white-space:nowrap}}
.co{{left:80px;top:60px;font-family:Kufi;font-size:96px;font-weight:600;color:{BRONZE};direction:rtl;line-height:1.2}} .pr{{left:80px;top:190px;font-size:40px;color:#4A3B30;direction:rtl;font-weight:500;white-space:nowrap}}
.rule{{left:80px;right:80px;top:292px;height:5px;background:linear-gradient(90deg,{GOLD},{BRONZE})}}
.ft{{top:{TOP-150}px;font-size:52px;font-weight:700;direction:rtl;white-space:nowrap;text-align:center}} .ft span{{font-weight:500;color:{DARKGOLD};font-size:42px}}
.foot{{left:80px;right:80px;top:{TOP+PH+225}px;direction:rtl}} .row{{display:flex;gap:26px;align-items:flex-start;font-size:46px;line-height:1.55;margin-bottom:12px}} .tag{{flex:none;min-width:178px;text-align:center;border-radius:14px;font-weight:700;padding:2px 22px}}
.guest{{background:#9C3F2E;color:#fff}} .good{{background:{INK};color:{GOLD}}} .cost{{background:#fff;color:{DARKGOLD};box-shadow:inset 0 0 0 3px {BRONZE}}}
.chips{{display:flex;gap:20px;margin-top:24px}} .chip{{flex:1;background:#fff;border:2px solid #E2D2B4;border-radius:18px;padding:14px 8px 16px;text-align:center}} .chip b{{display:block;font-size:50px;font-weight:700;line-height:1.3}} .chip i{{font-style:normal;font-size:33px;color:#5A4A3E;font-weight:500}}
.badge{{display:inline-block;vertical-align:middle;margin-right:34px;background:{GOLD};color:{INK};font-weight:700;font-size:44px;padding:4px 30px 8px;border-radius:16px}}
"""


def north(x, y, r=62):
    return f'''<g transform="translate({x} {y})"><circle r="{r}" fill="#fff" stroke="{INK}" stroke-width="4"/><path d="M0 {-r+8}L{r*.36} {r*.5}L0 {r*.26}L{-r*.36} {r*.5}Z" fill="{INK}"/><text y="{-r-26}" font-size="40" font-weight="800" text-anchor="middle" fill="{INK}">ش</text><text y="{r+30}" font-size="27" font-weight="500" text-anchor="middle" fill="{DARKGOLD}" direction="rtl">افتراض</text></g>'''


def scalebar(x, y):
    o = ""
    for i in range(5): o += f'<rect x="{x+i*S}" y="{y}" width="{S}" height="17" fill="{INK if i%2==0 else "#fff"}" stroke="{INK}" stroke-width="3"/>'
    for i in (0, 1, 2, 3, 4, 5): o += f'<text x="{x+i*S}" y="{y+48}" font-size="30" font-weight="600" text-anchor="middle" fill="{INK}">{i}</text>'
    return o + f'<text x="{x+5*S+48}" y="{y+17}" font-size="32" font-weight="600" text-anchor="middle" fill="{INK}">م</text>'


def sheet(opt, out):
    gx, fx = W - 90 - 10*S, 90 + 1.35*S                      # ground floor on the right: Arabic reading order
    base = TOP + PH
    svg = f'<svg class="abs" style="left:0;top:0" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{DEFS}' + Draw(fx, base).floor(opt["ff"]) + Draw(gx, base).floor(opt["gf"])
    svg += f'<text x="{gx+5*S}" y="{base+178}" font-size="42" font-weight="700" fill="{DARKGOLD}" text-anchor="middle" direction="rtl">الشارع <tspan font-size="31" font-weight="500">(افتراض)</tspan></text>'
    ny = opt.get("north", (fx + 5*S, TOP + 105)); svg += north(*ny) + scalebar(fx + 2.5*S, base + 60) + "</svg>"
    g, f = opt["gf"].gross(), opt["ff"].gross()
    chips = "".join(f'<div class="chip"><b>{a}</b><i>{b}</i></div>' for a, b in opt["facts"](g, f))
    html = f'''<!doctype html><html lang="ar"><meta charset="utf-8"><style>{CSS}</style><body>
<div class="abs no">{opt["no"]}</div><div class="abs name">{opt["name"]}{'<span class="badge">أوصي به</span>' if opt.get("best") else ""}</div><div class="abs idea">{opt["idea"]}</div>
<div class="abs co">عالم الخيال</div><div class="abs pr">منزل كلاسك مودرن · أرض 10 × 20 م · طابقان · 5 غرف نوم</div><div class="abs rule"></div>
<div class="abs ft" style="left:{gx}px;width:{10*S}px">الطابق الأرضي <span>· مبني {g:.0f} م²</span></div><div class="abs ft" style="left:{fx}px;width:{10*S}px">الطابق الأول <span>· مبني {f:.0f} م²</span></div>
{svg}
<div class="abs foot"><div class="row"><div class="tag guest">الضيوف</div><div>{opt["guest"]}</div></div><div class="row"><div class="tag good">يجيد</div><div>{opt["good"]}</div></div><div class="row"><div class="tag cost">يكلّف</div><div>{opt["cost"]}</div></div><div class="chips">{chips}</div></div>
</body></html>'''
    h = HERE / "out" / (out + ".html"); h.parent.mkdir(exist_ok=True); h.write_text(html, encoding="utf-8")
    return h


def shoot(pages, scale=1):
    js = HERE / "shoot.js"
    js.write_text("""const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:%d,height:%d},deviceScaleFactor:%s});
for(const f of JSON.parse(process.argv[2])){await p.goto('file://'+f);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(250);await p.screenshot({path:f.replace('.html','.png')});}
await b.close();})();""" % (W, H, scale))
    subprocess.run(["node", str(js), json.dumps([str(x) for x in pages])], check=True)
