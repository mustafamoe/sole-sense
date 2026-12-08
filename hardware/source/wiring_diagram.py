"""Draw the SoleSense soldering diagram as SVG.

Writes hardware/docs/WIRING_DIAGRAM.svg. Pin choices follow
hardware/docs/WIRING_AND_CALIBRATION.md; change both together.

    python3 hardware/source/wiring_diagram.py
"""

from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "docs" / "WIRING_DIAGRAM.svg"
W, H = 1800, 1420
FONT = "Helvetica, Arial, sans-serif"

C = {
    "bat": "#c62828",   # battery +
    "v5": "#ad1457",    # 5 V
    "v33": "#ef6c00",   # 3.3 V
    "gnd": "#212121",
    "sda": "#1565c0",
    "scl": "#00838f",
    "mosi": "#6d4c41",
    "miso": "#827717",
    "sck": "#2e7d32",
    "cs": "#4527a0",
    "hall": "#00897b",
    "gate": "#8e24aa",
    "btn": "#546e7a",
    "sense": "#d84315",
}

svg = []


def add(s):
    svg.append(s)


def text(x, y, s, size=13, anchor="start", weight="normal", color="#212121", italic=False):
    style = ' font-style="italic"' if italic else ""
    add(f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" text-anchor="{anchor}" '
        f'font-weight="{weight}" fill="{color}"{style}>{s}</text>')


def lines(x, y, rows, size=12.5, gap=17, **kw):
    for i, r in enumerate(rows):
        text(x, y + i * gap, r, size=size, **kw)


def box(x1, y1, x2, y2, fill="#f5f5f5", stroke="#616161", r=8, sw=1.5, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    add(f'<rect x="{x1}" y="{y1}" width="{x2 - x1}" height="{y2 - y1}" rx="{r}" '
        f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>')


def wire(pts, color, dash=False, width=3.2):
    p = " ".join(f"{x},{y}" for x, y in pts)
    d = ' stroke-dasharray="9 6"' if dash else ""
    add(f'<polyline points="{p}" fill="none" stroke="#fff" stroke-width="{width + 5}" '
        f'stroke-linejoin="round" stroke-linecap="round"/>')
    add(f'<polyline points="{p}" fill="none" stroke="{color}" stroke-width="{width}" '
        f'stroke-linejoin="round" stroke-linecap="round"{d}/>')


def dot(x, y, color):
    add(f'<circle cx="{x}" cy="{y}" r="5.5" fill="{color}" stroke="#fff" stroke-width="1.5"/>')


def pin(x, y, label, side, used=True, color="#424242"):
    """A pin on a board edge; side is where the label goes (inside the board)."""
    if used:
        add(f'<circle cx="{x}" cy="{y}" r="6" fill="{color}" stroke="#fff" stroke-width="1.5"/>')
    else:
        add(f'<circle cx="{x}" cy="{y}" r="4" fill="#fff" stroke="#bdbdbd" stroke-width="1.5"/>')
    dx = 13 if side == "right" else -13
    anchor = "start" if side == "right" else "end"
    text(x + dx, y + 4.5, label, size=13 if used else 11.5, anchor=anchor,
         weight="bold" if used else "normal", color="#212121" if used else "#9e9e9e")


def tag(x, y, label, color, point="left"):
    """Net tag attached at (x, y). point='left' means the tag extends to the left."""
    w = 10 + 7.6 * len(label)
    h = 20
    if point == "left":
        x2 = x - 10
        pts = [(x, y), (x2, y - h / 2), (x2 - w, y - h / 2), (x2 - w, y + h / 2), (x2, y + h / 2)]
        tx = x2 - w / 2
    else:
        x2 = x + 10
        pts = [(x, y), (x2, y - h / 2), (x2 + w, y - h / 2), (x2 + w, y + h / 2), (x2, y + h / 2)]
        tx = x2 + w / 2
    p = " ".join(f"{a},{b}" for a, b in pts)
    add(f'<polygon points="{p}" fill="#fff" stroke="{color}" stroke-width="2"/>')
    text(tx, y + 4.5, label, size=12, anchor="middle", weight="bold", color=color)


def ground(x, y):
    """Ground symbol hanging below (x, y)."""
    add(f'<line x1="{x}" y1="{y}" x2="{x}" y2="{y + 10}" stroke="{C["gnd"]}" stroke-width="3"/>')
    for i, half in enumerate((12, 8, 4)):
        yy = y + 10 + i * 5
        add(f'<line x1="{x - half}" y1="{yy}" x2="{x + half}" y2="{yy}" stroke="{C["gnd"]}" stroke-width="2.5"/>')


def resistor(x1, y1, x2, y2, label, lpos="above", color="#424242", dash=False):
    """Resistor body centred between two points on a horizontal or vertical run."""
    cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
    horiz = y1 == y2
    L, T = 34, 12
    d = ' stroke-dasharray="5 3"' if dash else ""
    if horiz:
        add(f'<rect x="{cx - L / 2}" y="{cy - T / 2}" width="{L}" height="{T}" fill="#fff8e1" '
            f'stroke="{color}" stroke-width="2"{d}/>')
        ty = cy - 13 if lpos == "above" else cy + 24
        text(cx, ty, label, size=12, anchor="middle", weight="bold")
    else:
        add(f'<rect x="{cx - T / 2}" y="{cy - L / 2}" width="{T}" height="{L}" fill="#fff8e1" '
            f'stroke="{color}" stroke-width="2"{d}/>')
        if lpos == "left":
            text(cx - 12, cy + 4, label, size=12, anchor="end", weight="bold")
        else:
            text(cx + 12, cy + 4, label, size=12, anchor="start", weight="bold")


def capacitor(x, y1, y2, label, lpos="right"):
    """Vertical capacitor between y1 and y2 at x (leads are drawn by wires)."""
    cy = (y1 + y2) / 2
    add(f'<rect x="{x - 14}" y="{cy - 6}" width="28" height="12" fill="#fff"/>')
    for yy in (cy - 4, cy + 4):
        add(f'<line x1="{x - 12}" y1="{yy}" x2="{x + 12}" y2="{yy}" stroke="#424242" stroke-width="3"/>')
    if lpos == "right":
        text(x + 17, cy + 4, label, size=12, weight="bold")
    else:
        text(x - 17, cy + 4, label, size=12, anchor="end", weight="bold")


def panel(x1, y1, x2, y2, title, subtitle=""):
    box(x1, y1, x2, y2, fill="#fff", stroke="#9e9e9e", r=12, sw=1.5)
    add(f'<rect x="{x1}" y="{y1}" width="{x2 - x1}" height="34" rx="12" fill="#eceff1"/>')
    add(f'<rect x="{x1}" y="{y1 + 20}" width="{x2 - x1}" height="14" fill="#eceff1"/>')
    text(x1 + 16, y1 + 23, title, size=17, weight="bold")
    if subtitle:
        text(x2 - 16, y1 + 23, subtitle, size=12.5, anchor="end", color="#546e7a")


# ---------------------------------------------------------------- page
add(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">')
add(f'<rect width="{W}" height="{H}" fill="#fff"/>')
text(24, 40, "SoleSense — soldering diagram", size=26, weight="bold")
text(24, 64, "Every wire in the handle and in both heads. Pin map: hardware/docs/WIRING_AND_CALIBRATION.md. "
     "Match wires by the labels printed on each board, not by where pins sit in this drawing.",
     size=13.5, color="#546e7a")

# ================================================================ PANEL A: handle
panel(20, 84, 1780, 836, "A · Handle", "inside the two handle halves")

# ---- ESP32 board
EX1, EX2, EY1, EY2 = 860, 1100, 128, 790
box(EX1, EY1, EX2, EY2, fill="#e8f5e9", stroke="#2e7d32", r=10, sw=2)
add(f'<rect x="{EX1 + 60}" y="{EY1 + 6}" width="120" height="26" rx="4" fill="#c8e6c9" stroke="#81c784"/>')
text((EX1 + EX2) / 2, EY1 + 24, "antenna end", size=11.5, anchor="middle", color="#2e7d32")
add(f'<rect x="{(EX1 + EX2) / 2 - 22}" y="{EY2 - 4}" width="44" height="16" rx="5" fill="#9e9e9e"/>')
text((EX1 + EX2) / 2, EY2 + 28, "USB-C (heel port, for programming)", size=11.5, anchor="middle", color="#616161")
text((EX1 + EX2) / 2, 470, "ESP32", size=22, anchor="middle", weight="bold", color="#2e7d32")
text((EX1 + EX2) / 2, 490, "38-pin board", size=12, anchor="middle", color="#2e7d32")
text((EX1 + EX2) / 2, 506, "chip side up", size=12, anchor="middle", color="#2e7d32")

LEFT = ["3V3", "EN", "VP", "VN", "34", "35", "32", "33", "25", "26", "27", "14", "12", "GND",
        "13", "SD2", "SD3", "CMD", "5V"]
RIGHT = ["GND", "23", "22", "TX", "RX", "21", "GND", "19", "18", "5", "17", "16", "4", "0",
         "2", "15", "SD1", "SD0", "CLK"]
PY = {i: 170 + 32 * i for i in range(19)}
LUSE = {"3V3": C["v33"], "34": C["hall"], "35": C["sense"], "25": C["gate"], "27": C["btn"],
        "GND": C["gnd"], "5V": C["v5"]}
RUSE = {"GND": C["gnd"], "23": C["mosi"], "22": C["scl"], "21": C["sda"], "19": C["miso"],
        "18": C["sck"], "5": C["cs"]}


def ep(side, name, nth=0):
    names = LEFT if side == "L" else RIGHT
    idx = [i for i, n in enumerate(names) if n == name][nth]
    return (EX1 if side == "L" else EX2, PY[idx])


# ---- power chain (bottom left)
YP, YN = 680, 760
# battery
box(40, 640, 150, 800, fill="#ffebee", stroke=C["bat"], r=14, sw=2)
add(f'<rect x="78" y="632" width="34" height="10" rx="3" fill="{C["bat"]}"/>')
text(95, 700, "18650", size=15, anchor="middle", weight="bold")
text(95, 717, "cell", size=12, anchor="middle")
text(95, 735, "(solder tabs)", size=11, anchor="middle", color="#616161")
pin(150, YP, "+", "left", color=C["bat"])
pin(150, YN, "−", "left", color=C["gnd"])

# charger
box(220, 630, 380, 800, fill="#e3f2fd", stroke="#1565c0", r=8, sw=2)
text(300, 652, "TP4056", size=15, anchor="middle", weight="bold")
text(300, 668, "charger + protection", size=11, anchor="middle", color="#455a64")
text(300, 726, "charges from its", size=11, anchor="middle", color="#455a64")
text(300, 740, "own USB-C port", size=11, anchor="middle", color="#455a64")
pin(220, YP, "B+", "right", color=C["bat"])
pin(220, YN, "B−", "right", color=C["gnd"])
pin(380, YP, "OUT+", "left", color=C["bat"])
pin(380, YN, "OUT−", "left", color=C["gnd"])

# boost
box(600, 630, 760, 800, fill="#fce4ec", stroke=C["v5"], r=8, sw=2)
text(680, 708, "TPS61088", size=15, anchor="middle", weight="bold")
text(680, 724, "5 V boost", size=11.5, anchor="middle", color="#455a64")
pin(600, YP, "VIN", "right", color=C["bat"])
pin(600, YN, "GND", "right", color=C["gnd"])
pin(760, 660, "GND", "left", color=C["gnd"])
pin(760, 746, "VOUT", "left", color=C["v5"])

# wires
wire([(150, YP), (220, YP)], C["bat"])
wire([(150, YN), (220, YN)], C["gnd"])
wire([(380, YP), (440, YP)], C["bat"])
wire([(520, YP), (600, YP)], C["bat"])
wire([(380, YN), (600, YN)], C["gnd"])
wire([(760, 746), ep("L", "5V")], C["v5"])
wire([(760, 660), (820, 660), (820, ep("L", "GND")[1]), ep("L", "GND")], C["gnd"])
text(185, YP - 10, "BAT+", size=11, anchor="middle", weight="bold", color=C["bat"])
text(800, 738, "5 V", size=12, anchor="middle", weight="bold", color=C["v5"])

# slide switch
add(f'<circle cx="446" cy="{YP}" r="5" fill="#fff" stroke="#424242" stroke-width="2.5"/>')
add(f'<circle cx="514" cy="{YP}" r="5" fill="#fff" stroke="#424242" stroke-width="2.5"/>')
add(f'<line x1="450" y1="{YP - 2}" x2="508" y2="{YP - 22}" stroke="#424242" stroke-width="3" stroke-linecap="round"/>')
text(480, YP + 26, "slide switch", size=12, anchor="middle", weight="bold")
text(480, YP + 41, "(heel; use middle", size=11, anchor="middle", color="#616161")
text(480, YP + 54, "pin + one end)", size=11, anchor="middle", color="#616161")

# battery divider (optional)
dot(550, YP, C["bat"])
wire([(550, YP), (550, 560)], C["sense"], dash=True)
resistor(550, 650, 550, 600, "100 kΩ", lpos="left", color=C["sense"], dash=True)
dot(550, 575, C["sense"])
wire([(550, 575), (470, 575)], C["sense"], dash=True)
resistor(520, 575, 470, 575, "100 kΩ", color=C["sense"], dash=True)
ground(470, 575)
wire([(550, 575), (575, 575)], C["sense"], dash=True)
tag(575, 575, "BAT SENSE", C["sense"], point="right")
lines(410, 530, ["Optional battery meter", "(dashed): two 100 kΩ"], size=11.5, color=C["sense"], italic=True)

# ---- head plug (female, in the handle nose)
box(440, 210, 570, 360, fill="#fff3e0", stroke="#ef6c00", r=8, sw=2)
text(505, 196, "HEAD PLUG", size=14, anchor="middle", weight="bold")
lines(450, 284, ["female", "Dupont", "socket"], size=12, gap=15, color="#455a64")
lines(450, 340, ["carrier 60"], size=11, color="#616161")
P = {1: 234, 2: 266, 3: 298, 4: 330}
pin(570, P[1], "1", "left", color=C["v33"])
pin(570, P[2], "2", "left", color=C["gnd"])
pin(570, P[3], "3", "left", color=C["hall"])
pin(570, P[4], "4", "left", color=C["gate"])
lines(40, 224, ["The head's 4 pins slide", "into this socket. Pin 1 sits",
                "at the BOTTOM (lower-half", "side) of the handle.", "",
                "Leave ~20 mm slack between", "wire clamp 14 and the",
                "socket so it can turn 35°."], size=12, color="#455a64")
add(f'<line x1="250" y1="285" x2="430" y2="285" stroke="#9e9e9e" stroke-width="2" marker-end="url(#arr)"/>')

wire([(570, P[1]), (650, P[1])], C["v33"])
tag(650, P[1], "3V3", C["v33"], point="right")
wire([(570, P[2]), (650, P[2])], C["gnd"])
tag(650, P[2], "GND", C["gnd"], point="right")
dot(610, P[1], C["v33"])
dot(610, P[2], C["gnd"])
add(f'<line x1="610" y1="{P[1]}" x2="610" y2="{P[2]}" stroke="#424242" stroke-width="2.5"/>')
capacitor(610, P[1], P[2], "", lpos="right")
text(608, P[1] - 12, "100 nF", size=12, anchor="middle", weight="bold")
# pin 3 -> filter -> GPIO34
wire([(570, P[3]), ep("L", "34")], C["hall"])
resistor(605, P[3], 665, P[3], "", color=C["hall"])
text(635, P[3] + 24, "4.7 kΩ", size=12, anchor="middle", weight="bold")
dot(720, P[3], C["hall"])
wire([(720, P[3]), (720, 345)], C["gnd"])
capacitor(720, P[3] + 8, 345, "2.2 µF", lpos="left")
ground(720, 345)
text(790, 290, "HALL / head ID", size=11, anchor="middle", color=C["hall"], weight="bold")
# pin 4 -> GPIO25
wire([(570, P[4]), (640, P[4]), (640, ep("L", "25")[1]), ep("L", "25")], C["gate"])
text(760, ep("L", "25")[1] - 8, "MOTOR GATE", size=11, anchor="middle", color=C["gate"], weight="bold")
lines(40, 420, ["Pin 3: the 4.7 kΩ + 2.2 µF are an optional", "noise filter. Without them, wire pin 3",
                 "straight to GPIO34. Calibrate with it fitted."], size=11.5, color="#616161", italic=True)

# ---- button
by = ep("L", "27")[1]
wire([ep("L", "27"), (790, by)], C["btn"])
wire([(730, by), (690, by), (690, by + 4)], C["gnd"])
add(f'<circle cx="736" cy="{by}" r="4.5" fill="#fff" stroke="#424242" stroke-width="2.5"/>')
add(f'<circle cx="784" cy="{by}" r="4.5" fill="#fff" stroke="#424242" stroke-width="2.5"/>')
add(f'<line x1="732" y1="{by - 14}" x2="788" y2="{by - 14}" stroke="#424242" stroke-width="3"/>')
add(f'<line x1="760" y1="{by - 14}" x2="760" y2="{by - 24}" stroke="#424242" stroke-width="3"/>')
ground(690, by + 4)
text(745, by + 30, "top button", size=12, anchor="middle", weight="bold")
text(745, by + 45, "(no resistor needed)", size=11, anchor="middle", color="#616161")

# ---- ESP32 left-side tags
wire([ep("L", "3V3"), (835, PY[0])], C["v33"])
tag(835, PY[0], "3V3", C["v33"], point="left")
lines(600, 136, ["3 wires share this 3V3 pin:", "OLED VCC, microSD 3V3, plug pin 1"],
      size=11, color=C["v33"], anchor="start")
wire([ep("L", "35"), (845, ep("L", "35")[1])], C["sense"], dash=True)
tag(845, ep("L", "35")[1], "BAT SENSE", C["sense"], point="left")
gy = ep("L", "GND")[1]
tag(820, gy, "GND", C["gnd"], point="left")
dot(820, gy, C["gnd"])

# ---- ESP32 pins on top of wires
for i, n in enumerate(LEFT):
    used = n in LUSE
    pin(EX1, PY[i], n if n in ("3V3", "EN", "VP", "VN", "GND", "5V", "SD2", "SD3", "CMD") else f"GPIO{n}" if used else n,
        "right", used=used, color=LUSE.get(n, "#424242"))
for i, n in enumerate(RIGHT):
    used = n in RUSE and not (n == "GND" and i == 6)
    label = n if n in ("GND", "TX", "RX", "SD1", "SD0", "CLK") else (f"GPIO{n}" if used else n)
    pin(EX2, PY[i], label, "left", used=used, color=RUSE.get(n, "#424242"))

# ---- OLED
OX1, OX2 = 1230, 1370
box(OX1, 212, OX2, 352, fill="#e1f5fe", stroke="#0277bd", r=8, sw=2)
add(f'<rect x="{OX1 + 52}" y="222" width="80" height="56" rx="3" fill="#263238"/>')
text(OX1 + 92, 255, "OLED", size=13, anchor="middle", weight="bold", color="#80deea")
text(OX1 + 95, 300, "0.96″", size=11.5, anchor="middle", color="#455a64")
text(OX1 + 95, 315, "display", size=11.5, anchor="middle", color="#455a64")
O = {"SCL": 234, "VCC": 266, "GND": 298, "SDA": 330}
wire([ep("R", "22"), (OX1, O["SCL"])], C["scl"])
wire([ep("R", "21"), (1170, O["SDA"]), (OX1, O["SDA"])], C["sda"])
wire([(OX1, O["VCC"]), (1205, O["VCC"])], C["v33"])
tag(1205, O["VCC"], "3V3", C["v33"], point="left")
wire([(OX1, O["GND"]), (1205, O["GND"])], C["gnd"])
tag(1205, O["GND"], "GND", C["gnd"], point="left")
for n, y in O.items():
    col = {"SCL": C["scl"], "SDA": C["sda"], "VCC": C["v33"], "GND": C["gnd"]}[n]
    pin(OX1, y, n, "right", color=col)
text(1165, 228, "SCL", size=11, anchor="middle", color=C["scl"], weight="bold")
text(1140, 324, "SDA", size=11, anchor="middle", color=C["sda"], weight="bold")

# ---- microSD
SX1, SX2 = 1490, 1650
box(SX1, 180, SX2, 490, fill="#ede7f6", stroke="#4527a0", r=8, sw=2)
add(f'<rect x="{SX1 + 70}" y="200" width="70" height="60" rx="4" fill="#d1c4e9" stroke="#9575cd"/>')
text(SX1 + 105, 235, "card", size=11, anchor="middle", color="#4527a0")
text(SX1 + 105, 300, "microSD", size=15, anchor="middle", weight="bold")
text(SX1 + 105, 316, "module (3.3 V)", size=11.5, anchor="middle", color="#455a64")
S = {"MOSI": 202, "3V3": 266, "GND": 298, "MISO": 394, "SCK": 426, "CS": 458}
wire([ep("R", "23"), (SX1, S["MOSI"])], C["mosi"])
wire([ep("R", "19"), (SX1, S["MISO"])], C["miso"])
wire([ep("R", "18"), (SX1, S["SCK"])], C["sck"])
wire([ep("R", "5"), (SX1, S["CS"])], C["cs"])
wire([(SX1, S["3V3"]), (1465, S["3V3"])], C["v33"])
tag(1465, S["3V3"], "3V3", C["v33"], point="left")
wire([(SX1, S["GND"]), (1465, S["GND"])], C["gnd"])
tag(1465, S["GND"], "GND", C["gnd"], point="left")
labels = {"MOSI": "MOSI (DI)", "3V3": "3V3", "GND": "GND", "MISO": "MISO (DO)", "SCK": "SCK (CLK)", "CS": "CS"}
cols = {"MOSI": C["mosi"], "3V3": C["v33"], "GND": C["gnd"], "MISO": C["miso"], "SCK": C["sck"], "CS": C["cs"]}
for n, y in S.items():
    pin(SX1, y, labels[n], "right", color=cols[n])
for n, y in (("MOSI", 202), ("MISO", 394), ("SCK", 426), ("CS", 458)):
    text(1420, y - 7, n, size=11, anchor="middle", color=cols[n], weight="bold")

# right GND
wire([ep("R", "GND"), (1125, PY[0])], C["gnd"])
tag(1125, PY[0], "GND", C["gnd"], point="right")

lines(1180, 560, [
    "<tspan font-weight='bold'>Handle notes</tspan>",
    "• ESP32 headers are soldered on, long pins down through the tray:",
    "   solder each wire to the short pin end on top of the board.",
    "• Two or three wires on one pin: twist them together first,",
    "   wrap them round the pin end, then solder.",
    "• GND: the ESP32 has three GND pins; they are all the same.",
    "   Use the left one for power, plug, button; right ones for",
    "   the OLED and microSD.",
    "• Set the boost to 5 V and MEASURE it before the 5 V wire",
    "   touches the ESP32 (bridge its 5 V pad, check with a meter).",
    "• Switch OFF before plugging USB into the ESP32.",
], size=12.5, gap=18, color="#37474f")

# ================================================================ PANEL B: pressure head
panel(20, 856, 880, 1262, "B · Pressure head", "nothing else goes in this head")
box(70, 912, 170, 1068, fill="#fff3e0", stroke="#ef6c00", r=8, sw=2)
lines(82, 934, ["male", "header"], size=12, gap=15, color="#455a64")
text(120, 1088, "plug holder", size=11, anchor="middle", color="#616161")
B = {1: 960, 2: 990, 3: 1020, 4: 1050}
box(360, 940, 470, 1035, fill="#e0f2f1", stroke="#00695c", r=8, sw=2)
text(415, 930, "49E Hall sensor", size=13, anchor="middle", weight="bold")
wire([(170, B[1]), (360, B[1])], C["v33"])
wire([(170, B[2]), (360, B[2])], C["gnd"])
wire([(170, B[3]), (360, B[3])], C["hall"])
wire([(170, B[4]), (215, B[4])], "#9e9e9e")
add(f'<line x1="207" y1="{B[4] - 8}" x2="223" y2="{B[4] + 8}" stroke="#c62828" stroke-width="3"/>')
add(f'<line x1="207" y1="{B[4] + 8}" x2="223" y2="{B[4] - 8}" stroke="#c62828" stroke-width="3"/>')
text(232, B[4] + 4, "pin 4: not connected", size=12, color="#9e9e9e")
for k, col in ((1, C["v33"]), (2, C["gnd"]), (3, C["hall"]), (4, "#9e9e9e")):
    pin(170, B[k], str(k), "left", color=col)
pin(360, B[1], "VCC", "right", color=C["v33"])
pin(360, B[2], "GND", "right", color=C["gnd"])
pin(360, B[3], "OUT", "right", color=C["hall"])
text(265, B[1] - 8, "3V3", size=11, anchor="middle", color=C["v33"], weight="bold")
text(265, B[3] - 8, "HALL", size=11, anchor="middle", color=C["hall"], weight="bold")

# 49E identification inset
ix, iy = 640, 905
add(f'<polygon points="{ix - 30},{iy} {ix + 30},{iy} {ix + 36},{iy + 12} {ix + 36},{iy + 60} '
    f'{ix - 36},{iy + 60} {ix - 36},{iy + 12}" fill="#37474f"/>')
text(ix, iy + 36, "49E", size=13, anchor="middle", weight="bold", color="#eceff1")
for k, (dx, nm, col) in enumerate(((-24, "VCC", C["v33"]), (0, "GND", C["gnd"]), (24, "OUT", C["hall"]))):
    add(f'<line x1="{ix + dx}" y1="{iy + 60}" x2="{ix + dx}" y2="{iy + 110}" stroke="#9e9e9e" stroke-width="4"/>')
    text(ix + dx, iy + 128, str(k + 1), size=12, anchor="middle", weight="bold")
    text(ix + dx * 1.6, iy + 144, nm, size=11, anchor="middle", weight="bold", color=col)
lines(530, 1080, ["How to tell the legs apart:", "printed flat face toward you,",
                  "legs pointing down → VCC, GND, OUT", "left to right (check your datasheet)."],
      size=11.5, gap=15, color="#455a64")
lines(40, 1130, [
    "<tspan font-weight='bold'>Pressure-head notes</tspan>",
    "• The sensor's printed face points at the magnet.",
    "• Solder its 3 legs straight to the short ends of header pins 1–3, in the",
    "   pocket behind the Hall puck. Heat-shrink each joint so they can't touch.",
    "• No wire or glue may touch the moving carriage or the spring arms.",
], size=12.5, gap=18, color="#37474f")

# ================================================================ PANEL C: vibration head
panel(900, 856, 1780, 1262, "C · Vibration head", "on a 20 × 10 mm perfboard, parts ≤ 4 mm tall")
box(930, 900, 1010, 1100, fill="#fff3e0", stroke="#ef6c00", r=8, sw=2)
lines(940, 922, ["male", "header"], size=12, gap=15, color="#455a64")
V = {1: 940, 2: 990, 3: 1035, 4: 1080}
RAIL = V[1]
MX = 1430
DRAIN = 1060
# 3V3 rail
wire([(1010, RAIL), (1650, RAIL)], C["v33"])
text(1070, RAIL - 9, "3V3", size=11, anchor="middle", color=C["v33"], weight="bold")
# motor
wire([(MX, RAIL), (MX, DRAIN)], "#424242")
add(f'<circle cx="{MX}" cy="995" r="28" fill="#fff" stroke="#424242" stroke-width="3"/>')
text(MX, 1002, "M", size=20, anchor="middle", weight="bold")
text(MX + 10, 962, "+", size=15, weight="bold", color=C["v33"])
text(MX + 10, 1040, "−", size=15, weight="bold")
lines(MX - 40, 980, ["motor", "3 V"], size=11.5, gap=15, anchor="end", color="#455a64")
dot(MX, RAIL, C["v33"])
# diode across motor
DX = 1540
wire([(DX, RAIL), (DX, DRAIN)], "#424242")
add(f'<polygon points="{DX - 12},{1012} {DX + 12},{1012} {DX},{990}" fill="#424242"/>')
add(f'<line x1="{DX - 13}" y1="988" x2="{DX + 13}" y2="988" stroke="#424242" stroke-width="4"/>')
lines(DX + 14, 975, ["1N5819", "stripe → 3V3"], size=11.5, gap=15, color="#455a64")
dot(DX, RAIL, C["v33"])
dot(DX, DRAIN, "#424242")
# cap across motor
CX = 1650
wire([(CX, RAIL), (CX, DRAIN)], "#424242")
capacitor(CX, 990, 1010, "100 nF", lpos="right")
wire([(MX, DRAIN), (CX, DRAIN)], "#424242")
dot(MX, DRAIN, "#424242")
# MOSFET
GY = 1125
wire([(MX, DRAIN), (MX, 1105), (1405, 1105)], "#424242")
wire([(1405, 1145), (MX, 1145), (MX, 1190)], C["gnd"])
add(f'<line x1="1405" y1="1095" x2="1405" y2="1155" stroke="#424242" stroke-width="3.5"/>')
add(f'<line x1="1395" y1="1108" x2="1395" y2="1142" stroke="#424242" stroke-width="3.5"/>')
add(f'<polygon points="1407,1125 1420,1119 1420,1131" fill="#424242"/>')
add(f'<line x1="1407" y1="1125" x2="{MX}" y2="1125" stroke="#424242" stroke-width="2"/>')
add(f'<line x1="{MX}" y1="1125" x2="{MX}" y2="1145" stroke="#424242" stroke-width="2"/>')
text(MX + 8, 1100, "D", size=12, weight="bold", color="#616161")
text(MX + 8, 1160, "S", size=12, weight="bold", color="#616161")
text(1385, 1115, "G", size=12, anchor="end", weight="bold", color="#616161")
ground(MX, 1190)
lines(MX + 22, 1165, ["N-MOSFET: AO3400A or 2N7000", "2N7000 legs, flat face toward you:", "S G D left to right (check datasheet)"], size=11.5, gap=15, color="#455a64")
# gate drive
wire([(1010, V[4]), (1200, V[4]), (1200, GY), (1395, GY)], C["gate"])
resistor(1230, GY, 1290, GY, "100 Ω", lpos="below", color=C["gate"])
dot(1330, GY, C["gate"])
wire([(1330, GY), (1330, 1195)], C["gate"])
resistor(1330, 1140, 1330, 1190, "100 kΩ", lpos="left", color=C["gate"])
ground(1330, 1195)
text(1110, V[4] - 8, "MOTOR GATE", size=11, anchor="middle", color=C["gate"], weight="bold")
# head ID
wire([(1010, V[2]), (1140, V[2])], C["gnd"])
tag(1140, V[2], "GND", C["gnd"], point="right")
wire([(1010, V[3]), (1080, V[3]), (1080, V[2])], C["hall"])
dot(1080, V[2], C["gnd"])
resistor(1080, V[3], 1080, V[2], "10 kΩ (head ID)", lpos="right", color=C["hall"])
for k, col in ((1, C["v33"]), (2, C["gnd"]), (3, C["hall"]), (4, C["gate"])):
    pin(1010, V[k], str(k), "left", color=col)

lines(930, 1140, [
    "<tspan font-weight='bold'>Vibration-head notes</tspan>",
    "• Four short wires run from the header,",
    "   through the slot, to the perfboard.",
    "• All ⏚ points join to header pin 2.",
    "• NEVER power the motor from the battery",
    "   directly (a full cell is 4.2 V).",
], size=12.5, gap=18, color="#37474f")


# ================================================================ legend
panel(20, 1280, 1780, 1404, "How to read this")
lx, ly = 40, 1338
for i, (nm, col) in enumerate((("Battery +", C["bat"]), ("5 V", C["v5"]), ("3.3 V", C["v33"]),
                                ("GND (−)", C["gnd"]))):
    x = lx + i * 150
    add(f'<line x1="{x}" y1="{ly}" x2="{x + 36}" y2="{ly}" stroke="{col}" stroke-width="4"/>')
    text(x + 44, ly + 4.5, nm, size=12.5)
dot(lx + 8, ly + 34, "#424242")
text(lx + 22, ly + 38.5, "dot = wires joined", size=12.5)
text(lx + 180, ly + 38.5, "lines crossing without a dot are NOT joined", size=12.5)
add(f'<line x1="{lx + 480}" y1="{ly + 34}" x2="{lx + 516}" y2="{ly + 34}" stroke="#616161" '
    f'stroke-width="3" stroke-dasharray="9 6"/>')
text(lx + 524, ly + 38.5, "dashed = optional", size=12.5)
tag(720, ly, "3V3", C["v33"], point="right")
tag(790, ly, "GND", C["gnd"], point="right")
text(870, ly + 4.5, "Tags with the same name are joined: run a wire from each tag to the ESP32 pin of that name.",
     size=12.5)
ground(700, ly + 22)
text(720, ly + 38.5, "= GND too. Colours are only for this drawing; use any wire colour you like "
     "(red/black for power helps). 26–28 AWG silicone wire.", size=12.5)

add('<defs><marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
    'orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#9e9e9e"/></marker></defs>')
add("</svg>")

OUT.write_text("\n".join(svg), encoding="utf-8")
print(f"wrote {OUT}")
