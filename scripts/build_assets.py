"""Build the static profile graphics: banner, buttons, cards, panels and footer.

Run from any folder with Python 3.10 or newer: python scripts/build_assets.py
"""

import re

from kit import (
    ASSETS,
    BACKGROUND,
    BORDER,
    BRIGHT,
    DARK_EMERALD,
    DEEP,
    EMERALD,
    GOLD,
    MUTED,
    SURFACE,
    TEXT,
    Canvas,
    width,
    wrap,
)

# --- Banner -----------------------------------------------------------------
# A three-tier campus network (access, distribution, gateway) feeds a small
# neural network (input, hidden, output).
ACCESS = [(680, y) for y in (62, 117, 173, 228)]
DISTRIBUTION = [(780, 95), (780, 195)]
GATEWAY = (875, 145)
INPUT = [(955, y) for y in (85, 125, 165, 205)]
HIDDEN = [(1040, y) for y in (61, 103, 145, 187, 229)]
OUTPUT = [(1125, y) for y in (103, 145, 187)]

ROUTES = [
    (ACCESS[0], DISTRIBUTION[0], GATEWAY, INPUT[1], HIDDEN[0], OUTPUT[1]),
    (ACCESS[3], DISTRIBUTION[1], GATEWAY, INPUT[2], HIDDEN[3], OUTPUT[0]),
    (ACCESS[1], DISTRIBUTION[1], GATEWAY, INPUT[3], HIDDEN[4], OUTPUT[2]),
    (ACCESS[2], DISTRIBUTION[0], GATEWAY, INPUT[0], HIDDEN[2], OUTPUT[1]),
]


def edges(pairs: list, stroke: str, opacity: float, line: float = 1) -> str:
    path = "".join(f"M{a[0]} {a[1]}L{b[0]} {b[1]}" for a, b in pairs)
    return f'<path d="{path}" stroke="{stroke}" stroke-opacity="{opacity}" stroke-width="{line}"/>'


def topology(animated: bool) -> list[str]:
    parts = [
        edges([(h, o) for h in HIDDEN for o in OUTPUT], EMERALD, 0.2),
        edges([(i, h) for i in INPUT for h in HIDDEN], EMERALD, 0.2),
        edges([(GATEWAY, i) for i in INPUT], EMERALD, 0.45),
        edges([(a, d) for a in ACCESS for d in DISTRIBUTION], EMERALD, 0.32),
        edges([(d, GATEWAY) for d in DISTRIBUTION] + [tuple(DISTRIBUTION)], EMERALD, 0.7, 1.5),
    ]
    for index, route in enumerate(ROUTES):
        path = "M" + "L".join(f"{x} {y}" for x, y in route)
        state = f"p p{index}" if animated else "p"
        offset = -(18 + index * 21)
        for line, opacity in ((13, 0.16), (5, 1)):
            parts.append(
                f'<path class="{state}" d="{path}" pathLength="100" stroke="{BRIGHT}" '
                f'stroke-width="{line}" stroke-opacity="{opacity}" stroke-linecap="round" '
                f'stroke-dasharray=".01 120" stroke-dashoffset="{offset}"/>'
            )
    for x, y in ACCESS:
        parts.append(
            f'<rect x="{x - 6}" y="{y - 6}" width="12" height="12" rx="3" '
            f'fill="{DEEP}" stroke="{EMERALD}" stroke-width="1.5"/>'
        )
    for index, (x, y) in enumerate([*DISTRIBUTION, GATEWAY]):
        color = GOLD if (x, y) == GATEWAY else EMERALD
        pulse = f' class="n n{index}"' if animated else ""
        parts.append(
            f'<circle{pulse} cx="{x}" cy="{y}" r="15" stroke="{color}" stroke-opacity=".35"/>'
            f'<circle cx="{x}" cy="{y}" r="8" fill="{DEEP}" stroke="{color}" stroke-width="1.5"/>'
            f'<circle cx="{x}" cy="{y}" r="3" fill="{color}"/>'
        )
    for x, y in INPUT + HIDDEN:
        parts.append(f'<circle cx="{x}" cy="{y}" r="4.5" fill="{DARK_EMERALD}" stroke="{EMERALD}"/>')
    for x, y in OUTPUT:
        parts.append(f'<circle cx="{x}" cy="{y}" r="5.5" fill="{EMERALD}"/>')
    return parts


def animation() -> str:
    timing = ((14, 3), (17, 9), (19, 5), (16, 12))
    rules = [
        "@keyframes move{0%{stroke-dashoffset:0;opacity:0}6%{opacity:1}94%{opacity:1}"
        "100%{stroke-dashoffset:-100;opacity:0}}",
        "@keyframes pulse{0%,100%{opacity:.45}50%{opacity:1}}",
        ".p{animation:move 16s linear infinite}.n{animation:pulse 7s ease-in-out infinite}",
        ".n1{animation-delay:-2.3s}.n2{animation-delay:-4.6s}",
    ]
    rules += [f".p{i}{{animation-duration:{d}s;animation-delay:-{s}s}}" for i, (d, s) in enumerate(timing)]
    rules.append("@media (prefers-reduced-motion:reduce){.p,.n{animation:none}}")
    return "".join(rules)


def banner(name: str, w: int, h: int, animated: bool, mobile: bool) -> None:
    c = Canvas(
        w,
        h,
        "Kaan Arda, Computer Engineering Student",
        "Network Engineering, Computer Vision and Artificial Intelligence. "
        "A network topology leads into a neural network.",
    )
    c.style = animation() if animated else ""
    c.defs["grid"] = (
        '<pattern id="grid" width="28" height="28" patternUnits="userSpaceOnUse">'
        f'<path d="M28 0H0V28" stroke="{BORDER}" stroke-opacity=".5"/></pattern>'
    )
    gx, gy = (320, 350) if mobile else (900, 140)
    c.defs["fade"] = (
        f'<radialGradient id="fade" gradientUnits="userSpaceOnUse" cx="{gx}" cy="{gy}" r="430">'
        '<stop stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>'
        "</radialGradient>"
        f'<radialGradient id="glow" gradientUnits="userSpaceOnUse" cx="{gx}" cy="{gy}" r="340">'
        f'<stop stop-color="{DARK_EMERALD}" stop-opacity=".38"/>'
        f'<stop offset="1" stop-color="{DARK_EMERALD}" stop-opacity="0"/></radialGradient>'
        f'<mask id="m"><rect width="{w}" height="{h}" fill="url(#fade)"/></mask>'
    )
    c.panel(DEEP, 16)
    box = f'x="1" y="1" width="{w - 2}" height="{h - 2}" rx="15"'
    c.add(f'<rect {box} fill="url(#grid)" mask="url(#m)"/>', f'<rect {box} fill="url(#glow)"/>')

    if mobile:
        c.add('<g transform="translate(-625 200) scale(1.05)">', *topology(animated), "</g>")
        c.add(f'<path d="M40 48H88" stroke="{GOLD}" stroke-width="3"/>')
        c.text(37, 122, "KAAN ARDA", 74, TEXT, "bold", 3)
        c.text(40, 164, "Computer Engineering Student", 27, TEXT)
        x = c.text(40, 200, "Network Engineering", 20, MUTED)
        x = c.text(x + 10, 200, "•", 20, GOLD)
        c.text(x + 10, 200, "Computer Vision", 20, MUTED)
        c.text(40, 228, "Artificial Intelligence", 20, MUTED)
    else:
        c.add(*topology(animated))
        c.add(f'<path d="M56 66H104" stroke="{GOLD}" stroke-width="2"/>')
        c.text(52, 141, "KAAN ARDA", 74, TEXT, "bold", 4)
        c.text(56, 184, "Computer Engineering Student", 25, TEXT)
        x = 56.0
        for index, topic in enumerate(
            ("Network Engineering", "Computer Vision", "Artificial Intelligence")
        ):
            if index:
                x = c.text(x + 10, 220, "•", 17, GOLD) + 10
            x = c.text(x, 220, topic, 17, MUTED)
    c.save(name)


# --- Buttons ----------------------------------------------------------------
def button(name: str, label: str, primary: bool) -> None:
    w = round(width(label, 15, "bold")) + 66
    c = Canvas(w, 42, label)
    c.add(
        f'<rect x=".75" y=".75" width="{w - 1.5}" height="40.5" rx="8" '
        f'fill="{DARK_EMERALD if primary else BACKGROUND}" '
        f'stroke="{EMERALD if primary else BORDER}" stroke-width="1.5"/>'
    )
    x = c.text(20, 26.5, label, 15, TEXT, "bold")
    c.add(
        f'<path d="M{x + 13:.1f} 21h11m-4.5-4.5 4.5 4.5-4.5 4.5" '
        f'stroke="{TEXT if primary else EMERALD}" stroke-width="1.6"/>'
    )
    c.save(name)


# --- Project cards ----------------------------------------------------------
# Each emblem is drawn in a 48 x 48 box.
FILLED = {(0, 0), (0, 2), (1, 1), (1, 3), (2, 0), (3, 2), (3, 3)}
EMBLEMS = {
    "slices": "".join(
        f'<path d="M24 {y}l20 9-20 9-20-9z" fill="{fill}" stroke="{EMERALD}" stroke-width="1.5"/>'
        for y, fill in ((26, DEEP), (16, DEEP), (6, DARK_EMERALD))
    )
    + f'<path d="M24 1V10M24 20V29" stroke="{GOLD}" stroke-width="1.5"/>',
    "board": "".join(
        f'<rect x="{8 + col * 8}" y="{8 + row * 8}" width="8" height="8" '
        f'fill="{DARK_EMERALD if (row + col) % 2 else DEEP}"/>'
        for row in range(4)
        for col in range(4)
    )
    + f'<rect x="8" y="8" width="32" height="32" stroke="{EMERALD}" stroke-width="1.5"/>'
    + f'<path d="M2 10V2H10M38 2H46V10M46 38V46H38M10 46H2V38" stroke="{GOLD}" stroke-width="1.5"/>',
    "barcode": "".join(
        f'<rect x="{x}" y="9" width="{w}" height="30" fill="{EMERALD}" fill-opacity="{o}"/>'
        for x, w, o in ((5, 3, 1), (10, 1.5, 0.6), (14, 4, 1), (21, 1.5, 0.6), (25, 3, 1), (31, 1.5, 0.6), (35, 2, 1), (40, 3, 1))
    )
    + f'<path d="M1 24H47" stroke="{GOLD}" stroke-width="1.5"/>',
    "timetable": "".join(
        f'<rect x="{4 + col * 10.5}" y="{4 + row * 10.5}" width="8.5" height="8.5" rx="2" '
        f'fill="{GOLD if (row, col) == (2, 1) else DARK_EMERALD if (row, col) in FILLED else DEEP}" '
        f'stroke="{GOLD if (row, col) == (2, 1) else EMERALD}" stroke-opacity=".8"/>'
        for row in range(4)
        for col in range(4)
    ),
}

PROJECTS = [
    (
        "microct-inspector",
        "MicroCT Inspector",
        "slices",
        "Desktop software for exploring Micro-CT volumes in three linked planes, with ROI "
        "statistics, line profiles and calibrated measurements.",
        "Reads slices on demand. Reports missing slices and never interpolates them.",
        ("Python", "PySide6", "NumPy", "PyQtGraph"),
    ),
    (
        "chessvision-ai",
        "ChessVision AI",
        "board",
        "Finds digital chessboards and classifies the pieces with a CNN built and trained "
        "from scratch.",
        "Piece accuracy: 81.6% on new synthetic designs, 76.9% on 15 real screenshots.",
        ("Python", "PyTorch", "OpenCV", "NumPy"),
    ),
    (
        "medilens-ai",
        "MediLens AI",
        "barcode",
        "Mobile app prototype that identifies medication packages and answers from official "
        "documents. For information only.",
        "Reads GS1 DataMatrix and EAN-13 codes. No real medication data is loaded yet.",
        ("React Native", "FastAPI", "PostgreSQL", "Docker"),
    ),
    (
        "mektep-k12",
        "Mektep K12",
        "timetable",
        "Full-stack school management platform with role-based access, attendance, homework "
        "and exam tracking.",
        "Builds timetables with a CP-SAT solver that enforces teacher and class constraints.",
        ("Next.js", "FastAPI", "PostgreSQL", "OR-Tools"),
    ),
]


def card(slug: str, title: str, emblem: str, summary: str, fact: str, stack: tuple) -> None:
    c = Canvas(400, 254, title, f"{summary} {fact} Built with {', '.join(stack)}.")
    c.panel()
    c.add(f'<path d="M24 1H72" stroke="{EMERALD}" stroke-width="2"/>')
    c.add(f'<g transform="translate(328 22)">{EMBLEMS[emblem]}</g>')
    c.text(24, 53, title, 22, TEXT, "bold")
    for index, line in enumerate(wrap(summary, 14.5, 350)):
        c.text(24, 96 + index * 20, line, 14.5, MUTED)
    lines = wrap(fact, 14, 334)
    top = 171
    c.add(f'<path d="M25 {top - 11}V{top - 11 + len(lines) * 19}" stroke="{GOLD}" stroke-width="2"/>')
    for index, line in enumerate(lines):
        c.text(38, top + 3 + index * 19, line, 14, TEXT)
    c.text(24, 234, "  ".join(stack), 12.5, BRIGHT, "mono")
    c.save(f"cards/{slug}.svg")


# --- Toolbox panels ---------------------------------------------------------
def icon(name: str, x: float, y: float) -> str:
    if name == "node":
        return f'<circle cx="{x + 10}" cy="{y + 10}" r="4" fill="{DARK_EMERALD}" stroke="{EMERALD}" stroke-width="1.5"/>'
    if name == "topology":
        return (
            f'<g transform="translate({x} {y})" stroke="{EMERALD}" stroke-width="1.5">'
            '<path d="M10 7V10M4 14V10H16V14"/><rect x="6.5" y="1" width="7" height="6" rx="1.5"/>'
            '<rect x="1" y="14" width="6" height="5" rx="1.5"/><rect x="13" y="14" width="6" height="5" rx="1.5"/></g>'
        )
    if name == "layers":  # TCP/IP has no logo, so draw its four layers.
        rows = "".join(f'<rect x="{x + 1}" y="{y + 1 + i * 5}" width="18" height="3" rx="1"/>' for i in range(4))
        return f'<g fill="{EMERALD}">{rows}</g>'
    source = (ASSETS / "icons" / f"{name}.svg").read_text(encoding="utf-8")
    path = re.search(r'<path d="([^"]+)"', source).group(1)
    return f'<path transform="translate({x} {y}) scale(.8333)" fill="{EMERALD}" d="{path}"/>'


PANELS = {
    "languages": ("Languages", [("python", "Python"), ("typescript", "TypeScript"), ("c", "C")]),
    "vision": (
        "AI and Computer Vision",
        [("pytorch", "PyTorch"), ("opencv", "OpenCV"), ("numpy", "NumPy")],
    ),
    "software": (
        "Software Development",
        [("fastapi", "FastAPI"), ("nextdotjs", "Next.js"), ("react", "React Native"), ("postgresql", "PostgreSQL")],
    ),
    "tools": (
        "Tools and Infrastructure",
        [("git", "Git"), ("github", "GitHub"), ("docker", "Docker"), ("githubactions", "GitHub Actions")],
    ),
    "networking": (
        "Networking and Systems Practice",
        [("topology", "Packet Tracer"), ("wireshark", "Wireshark"), ("layers", "TCP/IP"), ("linux", "Linux")],
    ),
    "topics": (
        "Current Topics",
        [("node", "Cisco CCNA"), ("node", "Switching, Routing"), ("node", "Network Security"), ("node", "Deep Learning")],
    ),
}


def toolbox(name: str, title: str, items: list) -> None:
    c = Canvas(400, 132, title, ", ".join(label for _, label in items))
    c.panel()
    c.text(24, 36, title, 15, TEXT, "bold")
    for index, (symbol, label) in enumerate(items):
        x, y = 24 + index % 2 * 180, 57 + index // 2 * 34
        c.add(icon(symbol, x, y))
        c.text(x + 31, y + 15, label, 15, TEXT)
    c.save(f"toolbox/{name}.svg")


# --- Footer -----------------------------------------------------------------
def footer() -> None:
    c = Canvas(1200, 60, "Decorative network line")
    c.defs["line"] = (
        '<linearGradient id="line" x1="0" x2="1200" y1="0" y2="0" gradientUnits="userSpaceOnUse">'
        f'<stop stop-color="{EMERALD}" stop-opacity="0"/><stop offset=".25" stop-color="{EMERALD}"/>'
        f'<stop offset=".75" stop-color="{EMERALD}"/><stop offset="1" stop-color="{EMERALD}" stop-opacity="0"/>'
        "</linearGradient>"
    )
    c.add(
        '<g stroke="url(#line)" stroke-width="2"><path d="M0 30.01L420 30L460 12H740L780 30L1200 30.01"/>'
        '<path d="M420 30L460 48H740L780 30"/></g>'
    )
    c.add(f'<path d="M560 12H640M560 48H640" stroke="{GOLD}" stroke-width="2"/>')
    for x, y in ((420, 30), (460, 12), (460, 48), (740, 12), (740, 48), (780, 30)):
        c.add(f'<circle cx="{x}" cy="{y}" r="6" fill="{SURFACE}" stroke="{EMERALD}" stroke-width="2"/>')
    c.save("footer.svg")


def main() -> None:
    banner("banner.svg", 1200, 280, animated=True, mobile=False)
    banner("banner-static.svg", 1200, 280, animated=False, mobile=False)
    banner("banner-mobile.svg", 640, 476, animated=True, mobile=True)
    button("button-portfolio.svg", "Personal Portfolio", primary=True)
    button("button-repositories.svg", "GitHub Repositories", primary=False)
    for project in PROJECTS:
        card(*project)
    for name, (title, items) in PANELS.items():
        toolbox(name, title, items)
    footer()


if __name__ == "__main__":
    main()
