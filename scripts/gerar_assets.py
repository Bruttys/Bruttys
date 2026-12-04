"""Gera os SVGs do README de perfil (tema: arquivo de investigação forense)."""
import os, sys
from xml.sax.saxutils import escape as esc

OUT = os.path.join(sys.argv[1], "assets")
os.makedirs(OUT, exist_ok=True)

BG, PANEL, LINE, GRID = "#0a0f1c", "#0e1628", "#1e2a44", "#121c33"
TXT, MUTED, DIM = "#e6edf7", "#7d8aa6", "#3a4a6b"
CYAN, AMBER, RED = "#4fd1ff", "#ffb020", "#ff5d73"
FONT = "'JetBrains Mono','Cascadia Code','Fira Code',Consolas,'SFMono-Regular',Menlo,monospace"
W = 840

BASE_CSS = f"""
.m{{font-family:{FONT}}}
.blink{{animation:blink 1.1s steps(1) infinite}}
@keyframes blink{{50%{{opacity:0}}}}
.flow{{stroke-dasharray:5 9;animation:flow 1.4s linear infinite}}
@keyframes flow{{to{{stroke-dashoffset:-28}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
"""


def svg(h, body, extra_css="", title=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}" role="img">'
            f'<title>{esc(title)}</title>'
            f'<defs><pattern id="grid" width="24" height="24" patternUnits="userSpaceOnUse">'
            f'<path d="M24 0H0V24" fill="none" stroke="{GRID}" stroke-width="1"/></pattern>'
            f'<style>{BASE_CSS}{extra_css}</style></defs>'
            f'<rect width="{W}" height="{h}" rx="14" fill="{BG}"/>'
            f'<rect width="{W}" height="{h}" rx="14" fill="url(#grid)" opacity=".55"/>'
            f'<rect x=".5" y=".5" width="{W-1}" height="{h-1}" rx="14" fill="none" stroke="{LINE}"/>'
            f'{body}</svg>')


def t(x, y, s, size=13, fill=TXT, weight=400, anchor="start", extra=""):
    return (f'<text class="m" x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}" '
            f'text-anchor="{anchor}" {extra}>{esc(s)}</text>')


def tab(label, right=""):
    """Faixa de título de cada seção, no estilo de etiqueta de evidência."""
    out = f'<line x1="0" y1="44" x2="{W}" y2="44" stroke="{LINE}"/>'
    out += f'<rect x="24" y="15" width="6" height="14" fill="{AMBER}"/>'
    out += t(40, 27, label, 12, AMBER, 700, extra='letter-spacing="2"')
    if right:
        out += t(W - 24, 27, right, 12, MUTED, anchor="end")
    return out


def corners(x, y, w, h, c=CYAN, s=12):
    p = [f"M{x} {y+s}V{y}H{x+s}", f"M{x+w-s} {y}H{x+w}V{y+s}",
         f"M{x+w} {y+h-s}V{y+h}H{x+w-s}", f"M{x+s} {y+h}H{x}V{y+h-s}"]
    return "".join(f'<path d="{d}" fill="none" stroke="{c}" stroke-width="2"/>' for d in p)


def write(name, content):
    with open(os.path.join(OUT, name), "w", encoding="utf-8", newline="\n") as f:
        f.write(content)


# ---------------------------------------------------------------- header
def header():
    h = 330
    b = corners(16, 16, W - 32, h - 32, DIM, 16)
    b += t(40, 50, "CASE FILE // BRUTTYS", 12, AMBER, 700, extra='letter-spacing="3"')
    b += f'<circle class="blink" cx="{W-160}" cy="46" r="4" fill="{RED}"/>'
    b += t(W - 40, 50, "MONITORANDO", 12, MUTED, anchor="end", extra='letter-spacing="2"')

    # hex dump ao fundo, à direita
    phrase = b"SEGUINDO O RASTRO DOS LOGS A BLOCKCHAIN. TODA AMEACA DEIXA RASTRO."
    for i in range(6):
        chunk = phrase[i * 8:(i + 1) * 8].ljust(8, b".")
        hexs = " ".join(f"{c:02x}" for c in chunk)
        asc = chunk.decode().replace(" ", ".")
        b += t(W - 290, 92 + i * 19, f"{i*8:04x}", 11, "#2c3a57")
        b += t(W - 250, 92 + i * 19, hexs, 11, DIM)
        b += t(W - 40, 92 + i * 19, asc, 11, "#2c3a57", anchor="end")

    b += t(40, 128, "GUSTAVO", 46, TXT, 800, extra='letter-spacing="1"')
    b += t(40, 178, "FERNANDES", 46, TXT, 800, extra='letter-spacing="1"')
    b += f'<rect x="40" y="196" width="64" height="3" fill="{CYAN}"/>'
    b += t(116, 201, "Blue Team · CTI · DFIR · Blockchain Forensics", 14, CYAN, 600)
    b += (f'<text class="m" x="40" y="232" font-size="14" fill="{MUTED}">&gt; seguindo o rastro, dos logs à blockchain'
          f'<tspan class="blink" fill="{CYAN}">▌</tspan></text>')

    # trilha da investigação
    nodes = ["LOG", "HOST", "REDE", "IOC", "WALLET", "ON-CHAIN"]
    y, x0, x1 = 270, 70, W - 70
    xs = [x0 + i * (x1 - x0) / (len(nodes) - 1) for i in range(len(nodes))]
    b += f'<line x1="{x0}" y1="{y}" x2="{x1}" y2="{y}" stroke="{LINE}" stroke-width="2"/>'
    b += f'<line class="flow" x1="{x0}" y1="{y}" x2="{x1}" y2="{y}" stroke="{CYAN}" stroke-width="2"/>'
    for i, (x, n) in enumerate(zip(xs, nodes)):
        last = i == len(nodes) - 1
        c = AMBER if last else CYAN
        if last:
            b += (f'<circle cx="{x}" cy="{y}" r="8" fill="none" stroke="{AMBER}" stroke-width="2">'
                  f'<animate attributeName="r" values="8;18" dur="1.8s" repeatCount="indefinite"/>'
                  f'<animate attributeName="opacity" values="1;0" dur="1.8s" repeatCount="indefinite"/></circle>')
        b += f'<rect x="{x-7}" y="{y-7}" width="14" height="14" transform="rotate(45 {x} {y})" fill="{BG}" stroke="{c}" stroke-width="2"/>'
        b += t(x, y + 30, n, 11, AMBER if last else MUTED, 700 if last else 400, "middle", 'letter-spacing="1.5"')
    b += (f'<circle r="4" fill="{TXT}"><animateMotion dur="5s" repeatCount="indefinite" '
          f'path="M{x0} {y}H{x1}"/></circle>')
    write("header.svg", svg(h, b, title="Gustavo Fernandes — Blue Team, CTI, DFIR e Blockchain Forensics"))


# ---------------------------------------------------------------- whoami
def whoami():
    rows = [
        ("nome", "Gustavo Fernandes"),
        ("formação", "Defesa Cibernética — FIAP (2026)"),
        ("", "Banco de Dados — FIAP (a partir de 2027)"),
        ("atuação", "estagiário em suporte técnico e dev @ Bradesco"),
        ("estudando", "análise de malware · Snort · segurança de redes"),
        ("foco", "Blue Team · CTI · forense digital · blockchain"),
    ]
    lh, y0 = 28, 84
    h = y0 + (len(rows) + 1) * lh + 30
    b = tab("01  QUEM SOU", "gustavo@soc:~")
    d = 0.2
    b += f'<g class="in" style="animation-delay:{d}s">'
    b += t(40, y0, "$", 15, CYAN, 700) + t(60, y0, "whoami --verbose", 15, TXT) + "</g>"
    for i, (k, v) in enumerate(rows):
        y = y0 + (i + 1) * lh
        d += 0.35
        b += f'<g class="in" style="animation-delay:{d:.2f}s">'
        if k:
            b += t(60, y, k, 14, MUTED)
        b += t(190, y, v, 14, TXT)
        b += "</g>"
    y = y0 + (len(rows) + 1) * lh
    d += 0.35
    b += (f'<g class="in" style="animation-delay:{d:.2f}s">' + t(40, y, "$", 15, CYAN, 700)
          + f'<rect class="blink" x="60" y="{y-13}" width="9" height="16" fill="{CYAN}"/></g>')
    b += f'<rect x="{W-6}" y="60" width="2" height="{h-90}" fill="{LINE}"/>'
    write("whoami.svg", svg(h, b, title="Quem sou: estudante de Defesa Cibernética na FIAP e estagiário no Bradesco"))


# ---------------------------------------------------------------- arsenal
def arsenal():
    cols = [
        ("01", "REDES", ["Wireshark", "IPv4 / IPv6", "VLANs · NAT", "Roteamento", "DNS · HTTP(S)", "TLS"]),
        ("02", "DEFESA", ["Firewall · WAF", "Proxy", "IDS / IPS", "NDR", "Snort"]),
        ("03", "FORENSE", ["FTK Imager", "Volatility", "Event Viewer"]),
        ("04", "INTEL", ["Maltego", "OSINT", "MITRE ATT&CK", "VirusTotal", "Shodan"]),
        ("05", "BLOCKCHAIN", ["Análise on-chain", "Mapa de fraudes"]),
    ]
    stack = ["Python", "PHP", "JavaScript", "HTML", "SQL Server", "Flask", "Linux", "Kali Linux", "Nmap"]
    cw, gap = 148, 8
    x0 = (W - (5 * cw + 4 * gap)) / 2
    ly, cy, ch = 78, 100, 236
    b = tab("02  DA REDE À BLOCKCHAIN", "pipeline de investigação")
    centers = [x0 + i * (cw + gap) + cw / 2 for i in range(5)]
    b += f'<line x1="{centers[0]}" y1="{ly}" x2="{centers[-1]}" y2="{ly}" stroke="{LINE}" stroke-width="2"/>'
    b += f'<line class="flow" x1="{centers[0]}" y1="{ly}" x2="{centers[-1]}" y2="{ly}" stroke="{CYAN}" stroke-width="2"/>'
    for i, (num, name, items) in enumerate(cols):
        x = x0 + i * (cw + gap)
        last = i == 4
        acc = AMBER if last else CYAN
        b += f'<line x1="{centers[i]}" y1="{ly}" x2="{centers[i]}" y2="{cy}" stroke="{LINE}" stroke-width="2"/>'
        b += f'<rect x="{centers[i]-6}" y="{ly-6}" width="12" height="12" transform="rotate(45 {centers[i]} {ly})" fill="{BG}" stroke="{acc}" stroke-width="2"/>'
        b += f'<g class="in" style="animation-delay:{0.15 + i*0.15:.2f}s">'
        b += f'<rect x="{x}" y="{cy}" width="{cw}" height="{ch}" rx="8" fill="{PANEL}" stroke="{LINE}"/>'
        b += f'<rect x="{x}" y="{cy}" width="{cw}" height="3" rx="1.5" fill="{acc}"/>'
        b += t(x + 14, cy + 38, num, 24, acc, 800)
        b += t(x + 14, cy + 62, name, 12, TXT, 700, extra='letter-spacing="2"')
        b += f'<line x1="{x+14}" y1="{cy+76}" x2="{x+cw-14}" y2="{cy+76}" stroke="{LINE}"/>'
        for j, it in enumerate(items):
            yy = cy + 100 + j * 22
            b += f'<rect x="{x+14}" y="{yy-5}" width="4" height="4" fill="{DIM}"/>'
            b += t(x + 26, yy, it, 12, "#c3cde0")
        b += "</g>"

    # stack
    sy = cy + ch + 34
    b += t(x0, sy + 4, "stack", 12, AMBER, 700, extra='letter-spacing="2"')
    cx = x0 + 62
    for s in stack:
        w = len(s) * 7.4 + 22
        b += f'<rect x="{cx}" y="{sy-14}" width="{w}" height="26" rx="5" fill="{PANEL}" stroke="{LINE}"/>'
        b += t(cx + w / 2, sy + 4, s, 12, TXT, anchor="middle")
        cx += w + 8
    h = sy + 36
    write("arsenal.svg", svg(h, b, title="Áreas: redes, defesa, forense, threat intelligence e blockchain"))
    return cx


# ---------------------------------------------------------------- projetos
ENVELOPE = [
    "################",
    "##............##",
    "#.#..........#.#",
    "#..#........#..#",
    "#...#......#...#",
    "#....#....#....#",
    "#.....####.....#",
    "#..............#",
    "#..............#",
    "################",
]
HOOK = [
    "..###",
    "..#.#",
    "..###",
    "...#.",
    "...#.",
    "...#.",
    "...#.",
    "#..#.",
    "##.#.",
    ".###.",
]


def pixels(grid, ox, oy, px, color):
    out = ""
    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            if ch == "#":
                out += f'<rect x="{ox+c*px}" y="{oy+r*px}" width="{px}" height="{px}" fill="{color}"/>'
    return out


def projetos():
    h = 270
    css = (".bob{animation:bob 2.4s ease-in-out infinite}"
           "@keyframes bob{50%{transform:translateY(6px)}}"
           ".g1{animation:g1 3.2s steps(1) infinite}.g2{animation:g2 3.2s steps(1) infinite}"
           "@keyframes g1{0%,88%{transform:none}90%{transform:translate(-3px,1px)}94%{transform:translate(2px,-1px)}}"
           "@keyframes g2{0%,88%{transform:none}90%{transform:translate(3px,-1px)}94%{transform:translate(-2px,1px)}}")
    b = tab("03  PROJETOS", "1 caso")
    # painel pixel art
    px, py, pw, ph = 24, 66, 220, 180
    b += f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="8" fill="{PANEL}" stroke="{LINE}"/>'
    b += corners(px + 8, py + 8, pw - 16, ph - 16, DIM, 8)
    ex, ey, s = px + (pw - 16 * 6) / 2, py + 100, 6
    b += pixels(ENVELOPE, ex, ey, s, AMBER)
    hx = px + pw / 2 - 1.5 * s
    hx = px + pw / 2 - 3.5 * s
    b += f'<g class="bob"><line x1="{hx + 3.5*s}" y1="{py+10}" x2="{hx + 3.5*s}" y2="{py+28}" stroke="{MUTED}" stroke-width="2"/>'
    b += pixels(HOOK, hx, py + 28, s, CYAN) + "</g>"
    # texto
    x = px + pw + 28
    b += f'<g class="g1" opacity=".7">' + t(x, 106, "OBL1VION", 34, RED, 800, extra='letter-spacing="3"') + "</g>"
    b += f'<g class="g2" opacity=".7">' + t(x, 106, "OBL1VION", 34, CYAN, 800, extra='letter-spacing="3"') + "</g>"
    b += t(x, 106, "OBL1VION", 34, TXT, 800, extra='letter-spacing="3"')
    b += t(x, 132, "jogo 2D de conscientização em cibersegurança", 13, CYAN)
    b += t(x, 166, "Cenários de phishing e engenharia social,", 13, "#c3cde0")
    b += t(x, 186, "desenvolvido em equipe para o Challenge", 13, "#c3cde0")
    b += t(x, 206, "FIAP + Leroy Merlin.", 13, "#c3cde0")
    cx = x
    for tag in ["phishing", "engenharia social", "jogo 2D", "em equipe"]:
        w = len(tag) * 7 + 20
        b += f'<rect x="{cx}" y="{222}" width="{w}" height="24" rx="12" fill="none" stroke="{DIM}"/>'
        b += t(cx + w / 2, 238, tag, 11, MUTED, anchor="middle")
        cx += w + 8
    write("projetos.svg", svg(h, b, css, "Projeto OBL1VION: jogo 2D de conscientização em cibersegurança"))


# ---------------------------------------------------------------- botões e rodapé
def button(name, label, icon):
    w, h = 190, 44
    b = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img">'
         f'<title>{esc(label)}</title><style>.m{{font-family:{FONT}}}</style>'
         f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="8" fill="{BG}" stroke="{CYAN}" stroke-width="1.5"/>'
         f'<rect x="1" y="1" width="42" height="{h-2}" rx="8" fill="{CYAN}"/>'
         f'<rect x="30" y="1" width="13" height="{h-2}" fill="{CYAN}"/>'
         + t(22, 28, icon, 15, BG, 800, "middle")
         + t(58, 27, label, 13, TXT, 700, extra='letter-spacing="1"')
         + t(w - 16, 27, "↗", 14, CYAN, 700, "end") + "</svg>")
    write(name, b)


def footer():
    h = 96
    b = f'<line x1="40" y1="48" x2="{W/2-190}" y2="48" stroke="{LINE}" stroke-width="2"/>'
    b += f'<line x1="{W/2+190}" y1="48" x2="{W-40}" y2="48" stroke="{LINE}" stroke-width="2"/>'
    b += f'<rect x="{W-46}" y="42" width="12" height="12" transform="rotate(45 {W-40} 48)" fill="{BG}" stroke="{AMBER}" stroke-width="2"/>'
    b += t(W / 2, 53, "EOF // toda ameaça deixa rastro.", 14, MUTED, anchor="middle", extra='letter-spacing="1"')
    write("footer.svg", svg(h, b, title="Toda ameaça deixa rastro."))


header(); whoami(); end = arsenal(); projetos(); footer()
button("btn-linkedin.svg", "LINKEDIN", "in")
button("btn-email.svg", "EMAIL", "@")
print("stack row ends at", end, "of", W)
