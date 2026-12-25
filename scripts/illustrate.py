"""Draw the Nashik line. See docs/storyboard.md for the build command."""

from pathlib import Path
import random
import sys
from xml.sax.saxutils import escape

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

out = Path(__file__).resolve().parents[1] / "assets"
out.mkdir(exist_ok=True)
font = TTFont(sys.argv[1])
glyphs = font.getGlyphSet()
cmap = font.getBestCmap()
em = font["head"].unitsPerEm
rng = random.Random(25)
ri = rng.randint
ink, ivory, apricot = "#10172c", "#fff5da", "#ffb25e"


def lettering(s, x, y, size, color=ivory, spacing=-0.045):
    """Outline only display type so there is no font download at read time."""
    advance = 0
    paths = []
    for c in s:
        g = glyphs[cmap[ord(c)]]
        pen = SVGPathPen(glyphs)
        g.draw(pen)
        if c != " ":
            paths.append(f'<path transform="translate({round(advance)})" d="{pen.getCommands()}"/>')
        advance += g.width + spacing * em
    k = round(size / em, 6)
    return f'<g fill="{color}" transform="translate({x} {y}) scale({k} -{k})">{"".join(paths)}</g>'


def label(s, x, y, size=18, color=ivory, ls=2):
    return (
        f'<text x="{x}" y="{y}" font-size="{size}" letter-spacing="{ls}" '
        f'font-family="Consolas,Liberation Mono,monospace" font-weight="bold" '
        f'fill="{color}">{escape(s)}</text>'
    )


def path(d, fill, extra=""):
    return f'<path d="{d}" fill="{fill}" {extra}/>'


def line(d, color, width=2, extra=""):
    return path(d, "none", f'stroke="{color}" stroke-width="{width}" {extra}')


def circle(x, y, r, fill, extra=""):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" {extra}/>'


def box(x, y, w, h, color, r=0):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{color}"/>'


def use(name, x, y, scale=1, extra=""):
    return f'<use xlink:href="#{name}" transform="translate({x} {y}) scale({scale})" {extra}/>'


def gradient(name, stops, radial=False, axis='x2="0" y2="1"'):
    tag = "radialGradient" if radial else "linearGradient"
    content = "".join(f'<stop offset="{pct}%" stop-color="{c}"/>' for pct, c in stops)
    return f'<{tag} id="{name}" {"" if radial else axis}>{content}</{tag}>'


def save(name, title, w, h, body, style, defs="", radius=20):
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title">
<title id="title">{escape(title)}</title>
<style>
{style}
@media (prefers-reduced-motion: reduce) {{* {{animation:none !important}}}}
</style>
<defs>
<clipPath id="frame"><rect width="{w}" height="{h}" rx="{radius}"/></clipPath>
{defs}
</defs>
<g clip-path="url(#frame)">
{body}
</g>
</svg>
"""
    (out / (name + ".svg")).write_text(svg, encoding="utf-8")


def stars(n, w, h):
    pts = ""
    for i in range(n):
        x, y = ri(4, w - 4), ri(4, h)
        if i % 8:
            pts += circle(x, y, ri(4, 14) / 10, ivory)
        else:
            pts += path(f"M{x} {y-5}l1 4 4 1-4 1-1 4-1-4-4-1 4-1Z", ivory)
    return f'<g class="stars">{pts}</g>'


def woods(start, stop, y, low, high, color, step=14):
    return (
        f'<g fill="{color}">'
        + "".join(use("tree", x, y(x), ri(low, high) / 100) for x in range(start, stop, step))
        + "</g>"
    )


def ridge(points, color, bottom):
    if bottom == 520:
        points = [
            (x, round(y + max(0, 345 - y) * min(1, max(0, (780 - x) / 200)))) if y < 338 else (x, y)
            for x, y in points
        ]
    d = f"M{points[0][0]} {bottom}"
    for (x, y), (u, v) in zip(points, points[1:]):
        d += f"L{x} {y}"
        for t in range(x + 5, u - 2, 5):
            d += f" {t} {round(y+(v-y)*(t-x)/(u-x))+ri(-2,2)}"
    d += f"L{points[-1][0]} {points[-1][1]}V{bottom}Z"
    return path(d, color)


def railway():
    defs = """<path id="tree" d="M0-100L-6-77 -4-78 -11-62 -7-64 -16-46 -10-48 -21-31 -13-34 -24-17 -13-20 -26-4 -2-8 -2 2H2V-8L23-4 13-19 21-17 13-32 19-31 10-48 16-45 7-65 11-63 4-79 6-78Z"/>
<path id="bird" d="M-18-6Q-4-6 0 2Q4-9 19-11Q6-6 0 7Q-7-2-18-6" fill="#352d47"/>
<g id="bogie"><rect width="23" height="4" rx="2" fill="#141829"/><circle cx="5" cy="3" r="3"/><circle cx="18" cy="3" r="3"/></g>
<g id="coach">
<rect x="0" y="5" width="122" height="22" rx="2" fill="#dd653a"/>
<path d="M0 7Q1 2 7 2H115Q121 2 122 7Z" fill="#262640"/>
<path d="M0 9H122V21H0Z" fill="#292841"/>
<path d="M1 21H121V23H1Z" fill="#ffcc75"/>
<rect x="4" y="10" width="7" height="16" fill="#4d3644"/><rect x="111" y="10" width="7" height="16" fill="#4d3644"/>
<path d="M-4 25H0V27H-4ZM34 27H87V30H34Z" fill="#191c34"/>
"""
    for i in range(10):
        defs += box(14 + i * 9.5, 12, 7, 6, rng.choice([ivory, "#ffce77", "#ffae54"]), 1)
    defs += use("bogie", 7, 26) + use("bogie", 92, 26) + "</g>"
    defs += """<g id="express">
<path d="M-3 6H80L94 16V26H-3Z" fill="#fff0c0"/>
<path d="M-3 18H94V25H-3Z" fill="#eb6531"/>
<path d="M-3 8H81L89 15H-3Z" fill="#252338"/>
<path d="M-3 6L0 2H76L81 6ZM12 2V-1H42V2ZM19-1L29-8H48L35-1" fill="#342c41"/>
<path d="M3 9H11V15H3ZM65 9H73V15H65ZM76 9H81L88 15H76Z" fill="#ffda82"/>
<path d="M0 26H94V28H0ZM-8 23H0V27H-8Z" fill="#1d1c34"/>
<path d="M94 20L168 8V31Z" fill="#ffe9a9" opacity=".35"/>
<circle cx="94" cy="20" r="3" fill="#fff7c7"/>"""
    defs += use("bogie", 5, 26) + use("bogie", 63, 26) + "</g>"
    defs += '<g id="train">' + "".join(use("coach", x, 0) for x in range(0, 630, 126))
    return defs + use("express", 633, 0) + "</g>"


common = """
.stars {animation:shine 4s ease-in-out infinite alternate}
@keyframes shine {from{opacity:.45} to{opacity:1}}
.rail {animation:cross 22s linear -8s infinite}
@keyframes cross {from{transform:translateX(-1020px)} to{transform:translateX(1120px)}}
"""


# The static train placement doubles as the reduced motion frame.
def hero():
    defs = railway() + gradient(
        "sky", [(0, "#101936"), (30, "#343863"), (57, "#a96278"), (77, "#fa8557"), (100, "#ffd480")]
    )
    defs += gradient(
        "air", [(0, "#ffb452"), (35, "#fa7752"), (70, "#c05165"), (100, "#713e69")], True
    )
    defs = defs.replace('stop-color="#713e69"', 'stop-color="#713e69" stop-opacity="0"')
    defs += """<linearGradient id="veil"><stop stop-color="#0f1937" stop-opacity=".82"/><stop offset="1" stop-color="#131d3b" stop-opacity="0"/></linearGradient>
<g id="arch">
<path d="M0 0H110V145H100V70A45 45 0 0 0 10 70V145H0Z" fill="#111831"/>
<path d="M9 145V70A46 46 0 0 1 101 70V145H96V71A42 42 0 0 0 12 71V145Z" fill="#43304c"/>
<path d="M0 7H110V11H0ZM0 68H14V73H0ZM95 68H110V73H95Z" fill="#302840"/>
</g>"""
    b = box(0, 0, 1200, 520, "url(#sky)")
    b += circle(938, 248, 550, "url(#air)", 'opacity=".82"')
    b += box(0, 0, 905, 520, "url(#veil)")
    b += '<g transform="translate(425 0)">' + stars(45, 760, 145) + "</g>"
    for r, opacity in [(189, 0.055), (142, 0.09), (112, 0.17)]:
        b += circle(939, 225, r, "#ffc364", f'opacity="{opacity}"')
    b += circle(939, 225, 91, "#ffdf87") + circle(939, 225, 88, "#fff0b2")
    b += '<g class="mist">'
    for x, y, width, color in [
        (1064, 105, 220, "#ffc38c"),
        (674, 180, 223, "#ffae77"),
        (993, 214, 323, "#ffb86b"),
        (802, 249, 221, "#ff965c"),
        (943, 257, 311, "#fd8856"),
        (760, 112, 106, "#f7a780"),
    ]:
        b += path(
            f"M{x} {y}l{int(width*.32)} -4 21 -4 23 2 27 -5 26 5 24 1 15 3H{x+width}Z",
            color,
            'opacity=".54"',
        )
        b += box(x - 18, y + 4, width * 0.52, 1.6, color, 1)
    b += '</g><g class="flock">'
    for x, y, k in [
        (744, 145, 0.68),
        (807, 119, 0.95),
        (854, 142, 0.49),
        (788, 172, 0.38),
        (881, 102, 0.36),
    ]:
        b += use("bird", x, y, k)
    b += "</g>"
    b += ridge(
        [
            (0, 302),
            (318, 310),
            (536, 264),
            (644, 298),
            (720, 280),
            (775, 282),
            (808, 253),
            (854, 247),
            (875, 222),
            (906, 225),
            (937, 267),
            (990, 276),
            (1056, 233),
            (1100, 225),
            (1200, 184),
        ],
        "#b35860",
        520,
    )
    b += path("M875 222L907 225 948 272 903 253 888 238 876 240 855 254Z", "#d57362")
    b += ridge(
        [
            (0, 264),
            (130, 314),
            (300, 297),
            (381, 302),
            (462, 319),
            (579, 288),
            (640, 295),
            (710, 308),
            (744, 288),
            (800, 284),
            (854, 313),
            (917, 303),
            (986, 274),
            (1037, 267),
            (1060, 248),
            (1110, 234),
            (1148, 199),
            (1200, 193),
        ],
        "#774360",
        520,
    )
    b += ridge(
        [
            (0, 290),
            (90, 305),
            (137, 323),
            (244, 307),
            (342, 340),
            (494, 318),
            (662, 354),
            (755, 336),
            (824, 327),
            (897, 349),
            (1036, 305),
            (1119, 277),
            (1200, 267),
        ],
        "#503559",
        520,
    )
    b += ridge(
        [
            (0, 299),
            (146, 339),
            (203, 335),
            (300, 365),
            (391, 349),
            (462, 366),
            (659, 392),
            (737, 380),
            (843, 374),
            (925, 359),
            (985, 372),
            (1098, 319),
            (1200, 277),
        ],
        "#302b4f",
        520,
    )
    b += woods(958, 1220, lambda x: 390 - (x - 958) // 3, 16, 53, "#302b4f", 9)
    for i in range(48):
        x = ri(690, 1080)
        b += box(x, ri(355, 383), ri(1, 4), 2, "#ffbb70")
    b += ridge(
        [(0, 340), (176, 372), (270, 420), (530, 483), (765, 475), (1003, 425), (1200, 365)],
        "#211f40",
        520,
    )
    b += "".join(use("arch", x, 394) for x in range(-5, 1200, 110))
    b += box(0, 387, 1200, 9, ink) + box(0, 391, 1200, 1, "#ec9262")
    b += line("M0 384H1200", "#191830", 2)
    b += '<g class="rail">' + use("train", 260, 353) + "</g>"
    b += path(
        "M0 368L116 383 201 402 383 454 586 520H0ZM1200 314L1064 411 991 429 757 520H1200Z",
        "#10172c",
    )
    b += woods(0, 425, lambda x: 392 + x // 4, 22, 60, "#10172c", 11)
    b += woods(846, 1210, lambda x: 530 - (x - 846) // 2, 35, 89, "#10172c", 12)
    b += path("M0 393L263 464 351 520H0ZM1200 409L1050 464 945 520H1200Z", "#090f22")
    b += woods(-2, 250, lambda x: 426 + x // 3, 33, 76, "#090f22", 21)
    b += woods(1055, 1220, lambda x: 505 - (x - 1055) // 2, 57, 134, "#090f22", 18)
    b += line("M1134 389V293M1123 295H1145M1130 310H1138", ink, 5)
    b += (
        box(1124, 278, 20, 40, ink, 8)
        + circle(1134, 288, 5, "#ff8143")
        + circle(1134, 288, 11, "#fe703b", 'opacity=".21"')
    )
    b += path("M61 61h9l-7 18h-9zm14 0h9l-7 18h-9zm14 0h9l-7 18h-9z", apricot)
    b += label("LR-exe   /   NASHIK, IN", 113, 77, 21, ivory, 2)
    b += lettering("Lokesh", 52, 178, 103)
    b += lettering("Omkar Rathi", 52, 273, 103)
    b += lettering("Full-stack developer", 57, 323, 35, "#ffcb85", -0.025)
    save(
        "departure",
        "Lokesh Omkar Rathi · Full-stack developer · Nashik, India",
        1200,
        520,
        b,
        common + """
.mist {animation:drift 16s ease-in-out alternate infinite}
.flock {animation:float 9s ease-in-out alternate infinite}
@keyframes drift {to{transform:translateX(-40px)}}
@keyframes float {to{transform:translate(56px,-19px)}}
""",
        defs,
    )


hero()


def ticket(number, name, titles, category, palette, scene, motion):
    paper, sky, middle, dark = palette
    defs = gradient("light", [(0, sky), (100, paper)])
    defs += """<clipPath id="stub"><path d="M0 0H346a12 12 0 0 0 24 0H560V230H370a12 12 0 0 0-24 0H0Z"/></clipPath>"""
    b = box(0, 0, 560, 230, paper) + box(358, 0, 202, 230, "url(#light)")
    b += circle(459, 104, 76, "#fff4cc", 'opacity=".7"')
    b += path("M358 126L391 110 424 129 469 94 529 123 560 90V230H358Z", middle)
    b += path("M358 158L417 133 476 150 511 137 560 129V230H358Z", dark)
    b += scene
    b += line("M358 19V211", ink, 1.5, 'stroke-dasharray="5 6" opacity=".6"')
    b += label(f"0{number} / {category}", 26, 43, 19, ink, 1.3)
    b += line("M304 47L325 26M306 26H325V45", ink, 3.5)
    size = 51 if len(titles) > 1 else 60
    for i, title in enumerate(titles):
        b += lettering(title, 23, 133 + (i - (len(titles) - 1) / 2) * 48, size, ink)
    x = 27
    while x < 322:
        w = rng.choice([1, 2, 2, 3, 4, 5, 6])
        b += box(x, 185, w, 21, ink)
        x += w + ri(2, 6)
    save(
        name,
        " ".join(titles),
        560,
        230,
        '<g clip-path="url(#stub)">' + b + "</g>",
        motion,
        defs,
        17,
    )


def projects():
    b = """<g class="sprout">
<path d="M457 132Q430 103 430 58Q461 75 458 102Q458 47 497 36Q496 90 464 99L461 132Z" fill="#106258"/>
<path d="M461 131Q462 81 486 55M459 120L440 79" fill="none" stroke="#8fd690" stroke-width="3"/>
<path d="M457 127Q413 87 399 98Q421 134 457 127M462 119Q492 83 519 90Q504 116 462 119" fill="#269574"/>
</g>
<path d="M380 118L459 137 538 118V177Q482 177 459 199Q430 178 380 177Z" fill="#11283a"/>
<path d="M389 113Q429 112 459 138Q481 112 529 113L529 169Q489 165 459 189Q430 167 389 169Z" fill="#fdf6d9"/>
<path d="M459 138Q489 111 529 113V169Q487 165 459 189Z" fill="#bde8cc"/>
<path d="M397 130Q433 131 451 148M397 141Q433 142 451 159M467 148Q495 128 521 130M467 159Q495 139 521 141" fill="none" stroke="#479d86" stroke-width="3"/>"""
    ticket(
        1,
        "ikaai",
        ["Ikaai India"],
        "RESEARCH",
        ("#ccedd8", "#76c9bb", "#70be99", "#26766e"),
        b,
        """
.sprout {transform-origin:459px 128px;animation:wind 3s ease-in-out alternate infinite}
@keyframes wind {from{transform:rotate(-6deg)} to{transform:rotate(6deg)}}""",
    )

    b = '<g class="gear">'
    for i in range(12):
        b += f'<path d="M451 35H467L469 52H449Z" fill="#953b28" transform="rotate({30*i} 459 92)"/>'
    b += circle(459, 92, 41, "none", 'stroke="#953b28" stroke-width="15"')
    b += line("M459 56V128M423 92H495M434 67L484 117M484 67L434 117", "#953b28", 9)
    b += circle(459, 92, 18, "#953b28") + circle(459, 92, 10, "#ffeab0") + "</g>"
    b += path(
        "M358 230V174H377L380 86H395L398 167H407V154L446 130V154L485 130V154L524 130V174H560V230Z",
        "#272238",
    )
    b += path("M379 93H396V101H379ZM379 109H396V117H379Z", "#fd7850")
    for x in range(416, 525, 18):
        b += box(x, 166, 10, 15, "#ffbd55") + box(x, 189, 10, 15, "#e5723d")
    ticket(
        2,
        "harsh-tech",
        ["Harsh Tech", "Automation"],
        "INDUSTRY",
        ("#ffe1a2", "#ffac53", "#ec8747", "#bf5438"),
        b,
        """
.gear {transform-origin:459px 92px;animation:spin 24s linear infinite}
@keyframes spin {to{transform:rotate(360deg)}}""",
    )

    b = line("M358 81C403 116 453 88 420 119S369 86 424 94", "#2a5376", 2, 'stroke-dasharray="6 5"')
    b += """<g class="plane">
<path d="M389 59L534 33 456 126 444 91 412 102 420 81Z" fill="#15305b"/>
<path d="M389 59L534 33 420 81Z" fill="#fffbe7"/>
<path d="M444 91L534 33 456 126Z" fill="#a3dafa"/>
<path d="M420 81L534 33 434 83 412 102Z" fill="#5895dc"/>
</g>"""
    b += path("M358 184H387V163H531V184H560V230H358Z", "#13294a")
    b += path("M393 165L459 132 525 165Z", "#ffbd78") + circle(459, 154, 6, ink)
    for x in range(401, 520, 21):
        b += box(x, 170, 9, 42, "#c8eafa")
    b += box(388, 212, 143, 6, "#7db6e2") + box(381, 220, 157, 6, "#7db6e2")
    ticket(
        3,
        "studx",
        ["StudX"],
        "CAMPUS",
        ("#cfe6ff", "#76afe4", "#71a8ce", "#3d6eb6"),
        b,
        """
.plane {animation:glide 3.6s ease-in-out alternate infinite}
@keyframes glide {from{transform:translate(-6px,6px)} to{transform:translate(7px,-5px)}}""",
    )

    b = """<path d="M395 115L385 38 435 74H483L533 38 523 115 542 138 459 196 376 138Z" fill="#e65c28"/>
<path d="M401 108L395 57 426 82ZM517 108L523 57 492 82Z" fill="#542035"/>
<path d="M376 138L397 110 449 144 459 190ZM542 138L521 110 469 144 459 190Z" fill="#fff4d3"/>
<path d="M459 74H435L396 110 441 138 459 173 477 138 522 110 483 74Z" fill="#ff893c"/>
<path d="M459 74L441 138 459 173 477 138Z" fill="#ffb450"/>
<path d="M446 168H472L459 183Z" fill="#241830"/>
<path class="blink" d="M412 110L435 119Q424 133 412 110M506 110L483 119Q494 133 506 110" fill="#241830"/>"""
    ticket(
        4,
        "krazyfox",
        ["Krazyfox"],
        "AGENCY",
        ("#ffcebc", "#db7c81", "#b7556b", "#693759"),
        b,
        """
.blink {transform-origin:459px 118px;animation:blink 5.2s infinite}
@keyframes blink {0%,43%,48%,100%{transform:scaleY(1)} 45%,46%{transform:scaleY(.12)}}""",
    )


projects()


def request():
    b = box(0, 0, 1200, 248, ink)
    # Rails and the two directions remain distinct in a still frame.
    b += line(
        "M-10 61H48Q74 61 87 86L103 110H1096L1113 86Q1127 61 1153 61H1210M-10 155H1210",
        "#323958",
        4,
    )
    b += line("M-10 98H1210M-10 120H1210", "#323958", 4)
    b += line("M154 98H1046", apricot, 6) + line("M154 120H1046", "#84e0ca", 6)
    for x in [367, 813]:
        b += path(f"M{x} 86l18 12-18 12Z", apricot)
        b += path(f"M{x+16} 108l-18 12 18 12Z", "#84e0ca")
    for x in [154, 600, 1046]:
        b += circle(x, 109, 70, ink, 'stroke="#394060" stroke-width="3"')
        b += circle(x, 109, 60, "#232b49")
    for x, y, cls, color in [(267, 98, "send", apricot), (930, 120, "return", "#84e0ca")]:
        b += (
            f'<g class="{cls}">'
            + circle(x, y, 18, color, 'opacity=".24"')
            + circle(x, y, 9, ivory)
            + "</g>"
        )
    b += '<g stroke-linecap="round" stroke-linejoin="round">'
    b += '<rect x="119" y="82" width="70" height="54" rx="6" fill="none" stroke="#fff5da" stroke-width="5"/>'
    b += line("M119 97H189", ivory, 4) + circle(128, 90, 2, apricot) + circle(136, 90, 2, apricot)
    b += line("M140 109L149 116 140 123M157 123H169", apricot, 4)
    b += line(
        "M584 80C564 80 589 109 565 109C589 109 564 138 584 138M616 80C636 80 611 109 635 109C611 109 636 138 616 138",
        ivory,
        5,
    )
    for x in [589, 600, 611]:
        b += circle(x, 109, 3, apricot)
    b += line(
        "M1017 88V129C1017 145 1075 145 1075 129V88M1017 88C1017 72 1075 72 1075 88S1017 104 1017 88Z",
        ivory,
        5,
    )
    b += line("M1017 108C1017 124 1075 124 1075 108", "#84e0ca", 5) + "</g>"
    for x, s in [(75, "Browser"), (568, "API"), (953, "Database")]:
        b += lettering(s, x, 222, 41)
    save(
        "request",
        "Browser to API to database and back",
        1200,
        248,
        b,
        """
.send {animation:out 6s linear infinite}
.return {animation:back 6s linear infinite}
@keyframes out {
  0%,23%,27%,50% {opacity:0}
  0% {transform:translateX(-49px)}
  3%,21%,29%,47% {opacity:1}
  50%,100% {transform:translateX(711px);opacity:0}
}
@keyframes back {
  0%,50% {transform:translateX(52px);opacity:0}
  53%,71%,79%,97% {opacity:1}
  73%,77% {opacity:0}
  100% {transform:translateX(-708px);opacity:0}
}""",
    )


def night():
    defs = railway() + gradient("sky", [(0, "#0b102a"), (60, "#303366"), (100, "#ca6c6c")])
    defs += """<radialGradient id="lit"><stop stop-color="#ffe290"/><stop offset=".2" stop-color="#ffae52" stop-opacity=".48"/><stop offset="1" stop-color="#ff9a49" stop-opacity="0"/></radialGradient>
<g id="lamp">
<path d="M-2 0V-91H2V0M-13-84L0-96 13-84Z" fill="#111328"/>
<circle cy="-79" r="41" fill="url(#lit)"/>
<path d="M-8-84H8L4-74H-4Z" fill="#ffdc88"/>
</g>
<g id="window">
<rect width="38" height="48" fill="#ffbb6e"/>
<path d="M0 0H38V5H0ZM16 0H21V48H16ZM0 14H38V18H0Z" fill="#542a39"/>
</g>"""
    b = box(0, 0, 1200, 288, "url(#sky)") + stars(104, 1200, 168)
    b += circle(945, 74, 62, "#929af6", 'opacity=".08"') + circle(
        945, 74, 46, "#bdc6ff", 'opacity=".12"'
    )
    b += path("M960 41A35 35 0 1 0 981 80A31 31 0 0 1 960 41Z", "#fff2bf")
    b += path("M168 61l90-22-85 24Z", ivory, 'class="meteor"')
    b += ridge(
        [
            (0, 73),
            (167, 141),
            (240, 120),
            (360, 167),
            (578, 124),
            (790, 170),
            (983, 146),
            (1124, 98),
            (1200, 75),
        ],
        "#302851",
        288,
    )
    b += ridge(
        [
            (0, 100),
            (180, 159),
            (340, 149),
            (475, 172),
            (705, 167),
            (931, 195),
            (1132, 145),
            (1200, 101),
        ],
        "#1c203d",
        288,
    )
    b += woods(0, 1210, lambda x: 209 - abs(x - 600) // 8, 18, 69, "#1c203d", 13)
    b += woods(0, 1210, lambda x: 244 - abs(x - 600) // 8, 29, 69, ink, 10)
    b += box(0, 218, 1200, 70, "#090f22") + box(0, 218, 1200, 3, "#95534d")
    b += box(310, 151, 580, 67, "#632e3b")
    for x in range(329, 877, 55):
        b += use("window", x, 162)
    b += path("M230 152L304 127H896L970 152Z", "#13162b")
    b += box(231, 151, 738, 5, "#f39552")
    for x in [255, 312, 415, 785, 888, 945]:
        b += line(f"M{x} 218V155M{x-18} 155L{x} 176  {x+18} 155", ink, 6)
    b += box(472, 120, 256, 98, "#2f2336")
    b += path("M441 121L600 61 759 121Z", "#17182d")
    b += line("M444 121L600 61 756 121", "#ba684e", 4)
    b += (
        circle(600, 97, 19, "#ffc469")
        + circle(600, 97, 16, ivory)
        + line("M600 85V97L610 102", ink, 3)
    )
    b += box(491, 125, 218, 54, "#ffc46d", 4) + lettering("LR-exe", 534, 167, 45, ink, -0.02)
    b += box(505, 188, 190, 30, ink)
    for x in [100, 252, 946, 1100]:
        b += use("lamp", x, 218)
    b += '<g class="rail">' + use("train", 260, 201) + "</g>"
    b += box(0, 233, 1200, 3, "#694051")
    b += woods(-16, 165, lambda x: 286 + x // 5, 63, 188, "#090f22", 19)
    b += woods(1050, 1220, lambda x: 290 + (1200 - x) // 5, 62, 182, "#090f22", 18)
    save(
        "night-station",
        "The train passes LR-exe station under a crescent moon",
        1200,
        288,
        b,
        common + """
.rail {animation-delay:-14s}
.meteor {animation:fall 9s linear infinite}
@keyframes fall {
  0%,72% {opacity:0;transform:translate(360px,-76px)}
  75% {opacity:.95}
  82%,100% {opacity:0;transform:translate(-85px,32px)}
}""",
        defs,
    )


request()
night()
