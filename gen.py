from PIL import Image, ImageDraw, ImageFont
import math, os

W = H = 1024
INK = (23, 32, 43); NAVY = (29, 48, 72); PAPER = (246, 232, 205)
CREAM = (255, 248, 226); AMBER = (217, 142, 31); GOLD = (242, 179, 61)
RUST = (184, 74, 43); RED = (190, 48, 42); TEAL = (20, 107, 107)
AQUA = (27, 138, 122); BLUE = (47, 111, 187); PURPLE = (108, 74, 182)
GREEN = (46, 125, 82); MUTED = (91, 100, 112); LINE = (205, 184, 145)
WHITE = (255, 255, 255); BLACK = (18, 22, 28)
FD = "/usr/share/fonts/truetype/noto/"
def F(name, size): return ImageFont.truetype(FD + name, size)
def CB(s): return F("NotoSans-CondensedBold.ttf", s)
def CR(s): return F("NotoSans-Condensed.ttf", s)
def CS(s): return F("NotoSans-CondensedSemiBold.ttf", s)
def B(s): return F("NotoSans-Bold.ttf", s)
def R(s): return F("NotoSans-Regular.ttf", s)

img = Image.new("RGB", (W, H), INK)
d = ImageDraw.Draw(img, "RGBA")

def box(x, y, w, h, fill, outline=None, width=1, radius=0):
    if radius:
        d.rounded_rectangle([x, y, x + w, y + h], radius=radius, fill=fill,
                            outline=outline, width=width)
    else:
        d.rectangle([x, y, x + w, y + h], fill=fill, outline=outline, width=width)

def tw(text, font):
    b = d.textbbox((0, 0), text, font=font)
    return b[2] - b[0]

def text(x, y, s, font, fill=INK, anchor="la"):
    d.text((x, y), s, font=font, fill=fill, anchor=anchor)

def wrap(s, font, width):
    words, lines, cur = s.split(), [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if tw(trial, font) <= width or not cur:
            cur = trial
        else:
            lines.append(cur); cur = word
    if cur: lines.append(cur)
    return lines

def para(x, y, s, font, width, fill=INK, leading=None, max_lines=9):
    leading = leading or int(font.size * 1.08)
    lines = wrap(s, font, width)[:max_lines]
    for i, line in enumerate(lines):
        text(x, y + i * leading, line, font, fill)
    return y + len(lines) * leading

def chip(x, y, s, fill, fg=WHITE, font=None):
    font = font or CB(10)
    w = tw(s, font) + 12
    box(x, y, w, 16, fill, radius=8)
    text(x + w / 2, y + 8, s, font, fg, "mm")
    return w

def pin(x, y, n, fill=RED):
    d.ellipse([x - 11, y - 11, x + 11, y + 11], fill=fill, outline=WHITE, width=2)
    text(x, y, str(n), CB(12), WHITE, "mm")

def icon(kind, x, y, s, c):
    # Small flat pictograms, one per lead story.
    cx, cy = x + s / 2, y + s / 2
    if kind == "mountain":
        d.polygon([(x+3,y+s-6),(x+s*.38,y+8),(x+s*.58,y+s-6)], fill=c)
        d.polygon([(x+s*.42,y+s-6),(x+s*.72,y+14),(x+s-3,y+s-6)], fill=INK)
        for px in (x+12, x+24, x+36):
            d.ellipse([px-3,y+s-13,px+3,y+s-7], fill=GOLD)
    elif kind == "factory":
        box(x+5,y+20,s-10,s-24,c); box(x+10,y+7,8,16,INK); box(x+s-19,y+11,8,12,INK)
        d.polygon([(cx,y+3),(cx+7,y+16),(cx,y+22),(cx-7,y+16)], fill=GOLD)
    elif kind == "drone":
        d.line([x+8,y+10,x+s-8,y+s-12], fill=c, width=4)
        d.line([x+s-8,y+10,x+8,y+s-12], fill=c, width=4)
        for px,py in [(x+8,y+10),(x+s-8,y+10),(x+8,y+s-12),(x+s-8,y+s-12)]:
            d.ellipse([px-6,py-3,px+6,py+3], outline=INK, width=2)
        box(cx-7,cy-6,14,12,INK,radius=3)
    elif kind == "tents":
        for ox in (2, 20):
            d.polygon([(x+ox,y+30),(x+ox+13,y+10),(x+ox+26,y+30)], fill=c)
            d.polygon([(x+ox+9,y+30),(x+ox+13,y+19),(x+ox+17,y+30)], fill=INK)
        for yy in (y+36,y+42):
            d.arc([x+2,yy-6,x+24,yy+6],0,180,fill=BLUE,width=3)
            d.arc([x+24,yy-6,x+46,yy+6],0,180,fill=BLUE,width=3)
    elif kind == "ship":
        d.polygon([(x+4,y+31),(x+s-4,y+31),(x+s-11,y+42),(x+12,y+42)], fill=INK)
        box(x+13,y+20,22,11,c); box(x+31,y+12,7,19,RUST)
        for px,py in [(x+10,y+10),(x+40,y+7)]:
            d.ellipse([px-5,py-5,px+5,py+5], fill=RED)
            for a in range(0,360,60):
                d.line([px,py,px+8*math.cos(math.radians(a)),py+8*math.sin(math.radians(a))],fill=RED,width=2)
    elif kind == "doc":
        box(x+11,y+4,27,s-8,WHITE,outline=c,width=2)
        for i in range(4): d.line([x+16,y+13+i*8,x+33,y+13+i*8],fill=MUTED,width=2)
        d.line([x+15,y+s-7,x+34,y+8],fill=RED,width=4)
    elif kind == "chart":
        d.line([x+6,y+5,x+6,y+s-6,x+s-4,y+s-6],fill=INK,width=3)
        pts=[(x+10,y+14),(x+20,y+20),(x+29,y+17),(x+41,y+34)]
        d.line(pts,fill=c,width=5); d.polygon([(x+41,y+36),(x+34,y+31),(x+43,y+27)],fill=c)
    elif kind == "bank":
        d.polygon([(x+4,y+16),(cx,y+4),(x+s-4,y+16)],fill=c); box(x+6,y+18,s-12,5,INK)
        for px in (x+10,x+21,x+32): box(px,y+25,6,15,c)
        box(x+5,y+42,s-10,4,INK); text(cx,y+13,"%",CB(15),WHITE,"ma")
    elif kind == "coin":
        d.ellipse([x+5,y+5,x+s-5,y+s-5],fill=GOLD,outline=AMBER,width=3)
        text(cx,cy,"B",B(27),INK,"ma")
    elif kind == "chip":
        box(x+11,y+11,s-22,s-22,c,radius=4); box(x+19,y+19,s-38,s-38,CREAM,radius=3)
        for i in range(4):
            p=x+14+i*8; d.line([p,y+3,p,y+11],fill=INK,width=3); d.line([p,y+s-11,p,y+s-3],fill=INK,width=3)
            p=y+14+i*8; d.line([x+3,p,x+11,p],fill=INK,width=3); d.line([x+s-11,p,x+s-3,p],fill=INK,width=3)
    elif kind == "gavel":
        d.line([x+13,y+34,x+34,y+13],fill=INK,width=6)
        box(x+24,y+5,22,12,c); box(x+7,y+39,34,6,c)
    elif kind == "sub":
        d.ellipse([x+3,y+19,x+s-3,y+39],fill=c); box(x+20,y+10,15,12,INK)
        d.polygon([(x+5,y+29),(x-1,y+18),(x-1,y+40)],fill=INK)
        for px in (x+17,x+27,x+37): d.ellipse([px-3,y+26,px+3,y+32],fill=CREAM)
    elif kind == "shield":
        d.polygon([(cx,y+3),(x+s-6,y+10),(x+s-9,y+29),(cx,y+s-3),(x+9,y+29),(x+6,y+10)],fill=c)
        d.line([x+15,y+25,x+23,y+34,x+37,y+15],fill=WHITE,width=5)

# ---------- timeline across the top ----------
box(0, 0, W, 50, NAVY)
text(12, 7, "TIMELINE", CB(15), GOLD)
text(12, 27, "Friday unless marked", CR(10), CREAM)
d.line([118, 25, 1008, 25], fill=AMBER, width=3)
timeline = [
    (178, "THU NIGHT", "Sarov disclosed Fri"),
    (330, "08:00 GMT", "Europe opens lower"),
    (505, "FRI", "Papua toll announced"),
    (680, "09:30 EST", "Bolton sentencing hearing"),
    (855, "12:47 UTC", "M5.3 Solomon Islands"),
    (982, "FRI", "41 stories"),
]
for x, when, what in timeline:
    d.ellipse([x-6, 19, x+6, 31], fill=GOLD, outline=WHITE, width=2)
    text(x, 3, when, CB(11), WHITE, "ma")
    text(x, 33, what, CR(10), CREAM, "ma")

# ---------- ALSO rail on the left: stories 14-41 ----------
also = [
    "OECD lifts 2026 world growth to 3.2%; 3.3% in 2027-28 - OECD/Reuters",
    "EU duties: China tyres 23.89-24.01%; paper 28.8-70.5% - Reuters/MLex",
    "Mercosur meets in Montevideo amid Milei-Lula tension - Reuters/CNA",
    "Abby Choi ex-husband + 2 ex-in-laws jailed for life - AP/BBC",
    "Ethiopia amended constitution effective 8 Dec - Abay/Fana/EBC",
    "France/UK lead Paris talks on Russia shadow fleet - Reuters/Le Monde",
    "Estonia: close Baltic to Russia if EU/NATO attacked - RND/DW",
    "Kyiv mourning; power sometimes 700 of 1,600 MW - Reuters/SRN",
    "4 Syrian officers' bodies reach Damascus; died Thu - SANA/MEE",
    "Trump: Putin not expected at Florida G20 14-15 Dec - AP/NYP",
    "Bolton hearing Fri 09:30 EST; 5 yrs + $2.25m sought - Reuters/AP",
    "Japan weighs 70tn yen / $439bn defence budget - Reuters/TU",
    "France backs EU Tesla assisted-driving approval - Reuters/CB",
    "6 EU public banks plan 500m+ euro defence funds - Reuters/Euronext",
    "Tesla sends assisted-driving upgrade in China - Reuters/CNC",
    "Kioxia files US listing; buyback up to 25% - Reuters/Morningstar",
    "AirAsia carbon surcharge RM2-RM15 from 15 Jan - Reuters/AFP",
    "Sensex +0.52% to 83,796.94; Nifty 25,698.90 - HBL/TradeBrains",
    "STOXX 600 -0.25% to 654.91 at 08:00 GMT - Reuters/Sharecast",
    "Brent ~$93; gold ~$3,735/oz, Friday snapshot - MC/HBL",
    "Verstappen fastest Abu Dhabi FP1, 1:26.381 - BBC/F1i",
    "Real Madrid extends Valverde to 30 June 2031 - RM/Reuters",
    "Andhra chase 204/5, reach first SMAT final - IANS/UniqueScores",
    "KL Rahul India ODI vice-captain v Sri Lanka - Reuters/ESPN",
    "Amarinder Singh leaves BJP, rejoins Congress - HBL/Devdiscourse",
    "Esther Muthoni returns to Kenya with baby - People Daily",
    "M5.3 quake 12:47 UTC NW of Lata, Solomons - USGS/ET",
    "Baroda beat Vidarbha; face Andhra Sunday - HB/TechWordNews",
]
box(8, 58, 230, 788, (24, 36, 48), outline=AMBER, width=2)
box(8, 58, 230, 34, AMBER)
text(18, 63, "ALSO TODAY", CB(19), INK)
text(228, 66, "14-41", CB(15), INK, "ra")
row_h = (846 - 96) / 28
for i, item in enumerate(also):
    y = 96 + i * row_h
    if i % 2 == 0: box(10, y, 226, row_h, (34, 50, 64))
    d.line([10, y + row_h, 236, y + row_h], fill=(70, 88, 102), width=1)
    box(14, y + 4, 24, 17, AMBER if i % 3 else AQUA, radius=3)
    text(26, y + 12, str(14 + i), CB(11), WHITE, "mm")
    para(43, y + 2, item, CR(10.5), 190, CREAM, leading=11, max_lines=2)

# ---------- world map in the centre ----------
box(246, 58, 430, 380, (240, 229, 199), outline=TEAL, width=2)
box(246, 58, 430, 32, INK)
text(258, 63, "WORLD MAP", CB(19), GOLD)
text(664, 66, "13 LEADS PINNED", CB(13), WHITE, "ra")
for gx in range(286, 670, 48):
    d.line([gx, 94, gx, 432], fill=(90,80,60,48), width=1)
for gy in range(118, 435, 42):
    d.line([250, gy, 672, gy], fill=(90,80,60,48), width=1)
land = (35, 102, 110)
continents = [
    [(262,158),(292,128),(340,112),(392,122),(414,146),(398,176),(366,196),
     (340,188),(326,216),(306,246),(292,218),(268,196),(256,176)],
    [(338,262),(372,248),(402,268),(398,306),(378,356),(358,392),(346,336),(330,292)],
    [(430,152),(448,128),(478,116),(506,128),(500,152),(478,166),(452,170),(436,164)],
    [(438,196),(486,184),(522,204),(524,244),(500,308),(474,344),(452,292),(434,238)],
    [(498,132),(552,108),(622,112),(654,140),(640,178),(606,204),(574,196),
     (556,232),(536,258),(524,220),(498,196),(486,160)],
    [(584,304),(636,296),(654,322),(632,346),(592,342),(578,322)],
]
for poly in continents:
    d.polygon(poly, fill=land, outline=(18, 64, 72))
for ex, ey in [(552,272),(578,284),(604,276),(540,294)]:
    d.ellipse([ex,ey,ex+24,ey+10], fill=land, outline=(18,64,72))
for label, lx, ly, lc in [("N. AMERICA",330,150,CREAM),("S. AMERICA",364,318,CREAM),
                          ("EUROPE",468,104,TEAL),("AFRICA",478,362,TEAL),
                          ("ASIA",578,132,CREAM),("PAPUA",652,250,TEAL)]:
    text(lx, ly, label, CB(11), lc, "ma")
pins = [(628,276,1,RED),(514,144,2,RUST),(496,164,3,PURPLE),(486,208,4,BLUE),
        (540,212,5,RED),(456,156,6,TEAL),(376,184,7,BLUE),(548,238,8,GREEN),
        (424,284,9,AMBER),(320,188,10,PURPLE),(594,202,11,TEAL),
        (622,178,12,NAVY),(510,234,13,GREEN)]
for x, y, n, c in pins: pin(x, y, n, c)
text(258, 412, "Numbers match the ledger cards below.", CR(12), INK)

# ---------- masthead on the right ----------
box(684, 58, 332, 194, AMBER)
box(684, 58, 332, 14, RUST)
box(684, 226, 332, 26, INK)
text(1016, 54, "4", B(92), (255,255,255,34), "ra")
text(702, 76, "FRIDAY", B(52), INK)
text(704, 132, "4 DECEMBER 2026", CB(37), INK)
text(704, 176, "The world's news in one ledger", CS(19), (74, 48, 18))
text(704, 232, "41 STORIES  -  13 LEADS  -  28 ALSO", CB(17), GOLD)

# ---------- date check + status legend ----------
box(684, 260, 332, 178, CREAM, outline=RED, width=2)
box(684, 260, 332, 32, RED)
text(696, 265, "DATE CHECK", CB(20), WHITE)
text(1004, 268, "READ DATES", CB(13), WHITE, "ra")
text(696, 298, "Friday = happened or first reported Fri.", CS(15), INK)
text(696, 319, "Earlier events keep their own date.", CS(15), INK)
para(696, 344, "Thu 3 Dec, not Fri: 1-tanker Hormuz claim; 22,500 Gaza tents; "
               "Houthi debris injured 4. Wed 2 Dec: Khan Younis child drowned.",
     CR(13), 308, MUTED, leading=15, max_lines=3)
chip(696, 406, "CLAIM = unverified", RED)
chip(828, 406, "OFFICIAL", GREEN)
chip(910, 406, "REPORTED", BLUE)

# ---------- 13 lead ledger cards ----------
cards = [
    (1,"INDONESIA - PAPUA","OFFICIAL",RED,"mountain","62 + 2 = 64 dead",
     "Police Fri: 62 dead in Papua + 2 in Kendari; 69 injured, 11,111 displaced. "
     "Wamena 39 dead; unrest mainly 1-2 Dec.","Reuters / AP"),
    (2,"RUSSIA - SAROV","OFFICIAL",RUST,"factory","5 die at weapons centre",
     "Thu night, told Fri. Powder exploded in conventional ammo unit; "
     "radiation normal.","Reuters / AP"),
    (3,"UKRAINE - WAR","REPORTED",PURPLE,"drone","Explosives plant hit",
     "Ukraine: Sverdlov plant hit overnight to Fri; Arsenal 53 targeted, "
     "2 plants damaged.","Reuters / UA General Staff"),
    (4,"GAZA - AID","REPORTED",BLUE,"tents","Sites are 'disaster zones'",
     "Fri: move to higher ground. 22,500 flooded/damaged tents was "
     "Thursday's figure.","Anadolu / ANTARA"),
    (5,"IRAN - HORMUZ","CLAIM",RED,"ship","IRGC: 3 tankers hit mines",
     "Fri claim: 2 tankers north of Khasab, 1 near Musandam. "
     "Not independently verified.","AP / Arab News"),
    (6,"RUSSIA-UK/FR","CONFIRMED",TEAL,"doc","Transcript row escalates",
     "Casey calls Burnham-Macron transcript fake; France summons "
     "Russian official.","Reuters / AP"),
    (7,"US - JOBS","OFFICIAL",BLUE,"chart","Payrolls fall 6,000",
     "November vs +90,000 forecast. Jobless 4.1% to 4.0%; Oct "
     "revised +144,000.","Reuters / BLS"),
    (8,"INDIA - RATES","OFFICIAL",GREEN,"bank","RBI hikes to 6.00%",
     "+50bp from 5.50%, MPC vote 5-1. October inflation 6.09%, "
     "above 6% cap.","RBI / Reuters"),
    (9,"MARKETS - BITCOIN","TODAY",AMBER,"coin","Tests $50,000",
     "Friday snapshot ~$51,100, lowest since Aug 2024. BTC ETFs "
     "-$715.6m Thu.","CoinDesk / Reuters"),
    (10,"TECH - OPENAI","REPORTED",PURPLE,"chip","Revenue ~$50bn, flat",
     "WSJ: ~$50bn annualised to Nov, flat ~2 months, ~20% below "
     "Q4 target.","WSJ / Investopedia"),
    (11,"S KOREA COURT","CONFIRMED",TEAL,"gavel","Yoon term cut to 23 yrs",
     "Seoul appeal court cuts 30 yrs in drone case. Kim 23 yrs; "
     "Yeo 10 yrs.","Reuters / Yonhap"),
    (12,"N KOREA SUB","REPORTED",NAVY,"sub","8,700-ton nuclear sub",
     "S Korean assessment: exterior final stage; reactor/service "
     "timing unclear.","Reuters / Yonhap"),
    (13,"SAUDI - HOUTHI","REPORTED",GREEN,"shield","Missile intercepted",
     "Houthi missile toward Riyadh stopped Fri, 2nd night. "
     "Debris hurt 4 Thu.","Al Jazeera / SPA"),
]
spots = [(0,0,2),(2,0,1),(3,0,1),(0,1,1),(1,1,1),(2,1,1),(3,1,1),
         (0,2,1),(1,2,1),(2,2,1),(3,2,1),(0,3,1),(1,3,1)]
for card, (col, row, span) in zip(cards, spots):
    n, region, status, color, kind, head, body, source = card
    x = 246 + col * 194; y = 446 + row * 101; w = span * 188 + (span - 1) * 6; h = 95
    box(x, y, w, h, CREAM, outline=color, width=2)
    box(x, y, w, 19, color)
    text(x + 7, y + 2, f"{n}  {region}", CB(12), WHITE)
    text(x + w - 7, y + 2, status, CB(12), GOLD if status == "CLAIM" else WHITE, "ra")
    icon(kind, x + w - 50, y + 22, 44, color)
    if span == 2:
        text(x + 9, y + 22, head, CB(24), INK)
        para(x + 9, y + 50, body, CR(13.5), w - 72, INK, leading=15, max_lines=2)
    else:
        para(x + 8, y + 20, head, CB(15), w - 60, INK, leading=14, max_lines=2)
        para(x + 8, y + 50, body, CR(10.5), w - 62, INK, leading=11, max_lines=3)
    text(x + w - 8, y + 84, source, CS(9), MUTED, "ra")

# summary ledger cell completing the grid
x, y, w, h = 246 + 2 * 194, 446 + 3 * 101, 382, 95
box(x, y, w, h, INK, outline=GOLD, width=2)
text(x + 10, y + 7, "LEDGER TOTAL", CB(16), GOLD)
text(x + w - 10, y + 5, "13 + 28 = 41", CB(20), WHITE, "ra")
para(x + 10, y + 34, "Every numbered story carries its source. CLAIM is not fact; "
     "OFFICIAL is the named authority's account; REPORTED is attributed reporting.",
     CR(13), w - 20, CREAM, leading=15, max_lines=3)

# ---------- KPI ledger strip along the bottom ----------
kpis = [
    ("64", "TOTAL DEAD", "Papua 62 + Kendari 2", RED),
    ("69", "INJURED", "Papua unrest toll", RUST),
    ("11,111", "DISPLACED", "Papua, police Fri", BLUE),
    ("5", "DEAD AT SAROV", "Thu night, told Fri", PURPLE),
    ("-6,000", "US PAYROLLS", "November, released Fri", TEAL),
    ("6.00%", "RBI REPO RATE", "+50bp on Friday", GREEN),
    ("~$51.1k", "BITCOIN", "Friday snapshot", AMBER),
    ("8,700t", "N. KOREA SUB", "reported assessment", NAVY),
]
for i, (value, label, note, color) in enumerate(kpis):
    x = 8 + i * 126; y = 854; w = 121; h = 108
    box(x, y, w, h, INK, outline=color, width=2)
    box(x, y, w, 10, color)
    text(x + w / 2, y + 17, value, CB(27), CREAM, "ma")
    text(x + w / 2, y + 52, label, CB(13), GOLD, "ma")
    para(x + 7, y + 72, note, CR(11.5), w - 14, (205,214,222), leading=12, max_lines=2)

# ---------- ticker strip ----------
box(0, 970, W, 54, RED)
box(0, 970, 104, 54, INK)
text(52, 982, "TICKER", CB(19), GOLD, "ma")
para(116, 977, "Papua 62+2=64, 69 injured, 11,111 displaced  |  Hormuz CLAIM: "
     "3 tankers  |  Sarov 5 dead Thu night, disclosed Fri  |  US payrolls -6,000  |  "
     "RBI 6.00%  |  Bitcoin ~$51.1k  |  OpenAI ~$50bn  |  Yoon 23 years",
     CS(14.5), 892, WHITE, leading=17, max_lines=2)

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
img.save(out, optimize=True)
print(out, img.size, os.path.getsize(out))
