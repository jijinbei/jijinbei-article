# 記事の表紙画像 (1200x675) を SVG で生成する
#   cd <作業ディレクトリ> && python3 ~/jijinbei-article/scripts/make-covers.py
#   resvg <name>.svg <name>.png
import math, base64, pathlib

OUT = pathlib.Path.cwd()
HERE = pathlib.Path(__file__).parent
PUB = HERE.parent / 'public/images'
LOGOS = HERE / 'logos'
W, H = 1200, 675


def inner(name, color=None):
    t = (LOGOS / name).read_text()
    t = t[t.index('>', t.index('<svg')) + 1:t.rindex('</svg>')]
    return t.replace('currentColor', color) if color else t


def b64(p):
    mime = 'image/jpeg' if str(p).endswith('.jpg') else 'image/png'
    return f'data:{mime};base64,' + base64.b64encode(open(p, 'rb').read()).decode()


def write(name, body):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
           f'width="{W}" height="{H}" viewBox="0 0 {W} {H}">{body}</svg>')
    (OUT / f'{name}.svg').write_text(svg)


DARK_BG = ('<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">'
           '<stop offset="0" stop-color="#0f172a"/><stop offset="1" stop-color="#1e293b"/></linearGradient>')
SHADOW = ('<filter id="sh" x="-30%" y="-30%" width="160%" height="160%">'
          '<feDropShadow dx="0" dy="14" stdDeviation="18" flood-color="#000" flood-opacity=".55"/></filter>')


# ---- 1. 組み込みRust: マイコンボード + Rust ロゴ ----
def pico(x, y, w, h):
    """Pico 風のマイコンボード (横置き)"""
    out = [f'<g filter="url(#sh)">',
           f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="#1f7a3a"/>',
           f'<rect x="{x + 6}" y="{y + 6}" width="{w - 12}" height="{h - 12}" rx="10" fill="none" stroke="#2a9a4b" stroke-width="2"/>',
           '</g>']
    # 端のスルーホール (20 ピン x 2 列)
    n = 20
    pitch = (w - 60) / (n - 1)
    for i in range(n):
        px = x + 30 + i * pitch
        for py in (y + 18, y + h - 18):
            out.append(f'<circle cx="{px:.1f}" cy="{py}" r="9" fill="#d4af37"/>'
                       f'<circle cx="{px:.1f}" cy="{py}" r="4" fill="#0f172a"/>')
    # USB コネクタ (左端)
    out.append(f'<rect x="{x - 26}" y="{y + h / 2 - 34}" width="62" height="68" rx="6" fill="#cbd5e1"/>'
               f'<rect x="{x - 26}" y="{y + h / 2 - 22}" width="20" height="44" rx="3" fill="#94a3b8"/>')
    # メイン MCU (QFN)
    cx, cy, s = x + w * 0.52, y + h / 2, 96
    for k in range(8):
        o = -s / 2 + 10 + k * (s - 20) / 7
        out.append(f'<rect x="{cx + o - 3:.1f}" y="{cy - s / 2 - 7}" width="6" height="8" fill="#cbd5e1"/>'
                   f'<rect x="{cx + o - 3:.1f}" y="{cy + s / 2 - 1}" width="6" height="8" fill="#cbd5e1"/>'
                   f'<rect x="{cx - s / 2 - 7}" y="{cy + o - 3:.1f}" width="8" height="6" fill="#cbd5e1"/>'
                   f'<rect x="{cx + s / 2 - 1}" y="{cy + o - 3:.1f}" width="8" height="6" fill="#cbd5e1"/>')
    out.append(f'<rect x="{cx - s / 2}" y="{cy - s / 2}" width="{s}" height="{s}" rx="6" fill="#111827"/>'
               f'<circle cx="{cx - s / 2 + 14}" cy="{cy - s / 2 + 14}" r="4" fill="#374151"/>'
               f'<text x="{cx}" y="{cy + 7}" font-family="DejaVu Sans Mono" font-size="17" fill="#6b7280" text-anchor="middle">MCU</text>')
    # フラッシュ、水晶、ボタン、LED
    out.append(f'<rect x="{x + w * 0.27}" y="{y + h / 2 - 26}" width="54" height="52" rx="4" fill="#111827"/>'
               f'<rect x="{x + w * 0.70}" y="{y + 52}" width="40" height="24" rx="5" fill="#e5e7eb"/>'
               f'<rect x="{x + w * 0.72}" y="{y + h - 92}" width="44" height="40" rx="6" fill="#f8fafc"/>'
               f'<circle cx="{x + w * 0.72 + 22}" cy="{y + h - 72}" r="11" fill="#e2e8f0" stroke="#cbd5e1" stroke-width="2"/>')
    lx, ly = x + w * 0.86, y + h / 2
    out.append(f'<circle cx="{lx}" cy="{ly}" r="30" fill="#4ade80" opacity=".25"/>'
               f'<circle cx="{lx}" cy="{ly}" r="16" fill="#4ade80" opacity=".5"/>'
               f'<rect x="{lx - 9}" y="{ly - 6}" width="18" height="12" rx="2" fill="#bbf7d0"/>')
    # 配線パターン
    for k in range(5):
        yy = y + h / 2 - 32 + k * 16
        out.append(f'<path d="M{x + w * 0.27 + 54},{yy} H{cx - s / 2 - 10}" stroke="#2a9a4b" stroke-width="3" fill="none"/>')
    return ''.join(out)


bw, bh = 560, 230
bx, by = 90, (H - bh) / 2
rr = 150
rx_, ry_ = 920, H / 2
body1 = (
    f'<defs>{DARK_BG}{SHADOW}</defs><rect width="{W}" height="{H}" fill="url(#bg)"/>'
    + pico(bx, by, bw, bh)
    + f'<text x="{(bx + bw + rx_ - rr) / 2 + 4}" y="{ry_ + 22}" font-family="DejaVu Sans" font-size="64" fill="#64748b" text-anchor="middle">×</text>'
    + f'<circle cx="{rx_}" cy="{ry_}" r="{rr * 1.13}" fill="#fff" filter="url(#sh)"/>'
    + f'<g transform="translate({rx_ - rr},{ry_ - rr}) scale({2 * rr / 144})">{inner("rust.svg")}</g>'
)
write('embedded-rust', body1)


# ---- 4. 微分幾何 NN: 曲がった多様体の上に張られたニューラルネット ----
def surf(u, v):
    return (0.95 * math.exp(-((u - 0.35) ** 2 + (v + 0.25) ** 2) / 0.32)
            - 0.75 * math.exp(-((u + 0.75) ** 2 + (v - 0.55) ** 2) / 0.30)
            + 0.12 * math.sin(2.2 * u + 0.6))


TH = math.radians(32)


def proj(u, v):
    z = surf(u, v)
    xr = math.cos(TH) * u - math.sin(TH) * v
    yr = math.sin(TH) * u + math.cos(TH) * v
    return W / 2 + 255 * xr, H / 2 + 40 + 120 * yr - 190 * z, z


def lerp(c1, c2, t):
    return '#%02x%02x%02x' % tuple(round(a + (b - a) * t) for a, b in zip(c1, c2))


C_LO, C_HI = (56, 189, 248), (192, 132, 252)  # sky -> violet
parts = [f'<defs>{DARK_BG}'
         '<radialGradient id="glow"><stop offset="0" stop-color="#fde68a"/><stop offset=".35" stop-color="#f59e0b"/>'
         '<stop offset="1" stop-color="#f59e0b" stop-opacity="0"/></radialGradient>'
         '<radialGradient id="glow2"><stop offset="0" stop-color="#fff"/><stop offset=".4" stop-color="#a5f3fc"/>'
         '<stop offset="1" stop-color="#22d3ee" stop-opacity="0"/></radialGradient></defs>'
         f'<rect width="{W}" height="{H}" fill="url(#bg)"/>']
R, N, M = 1.55, 25, 90
for d in range(2):
    for i in range(N):
        a = -R + 2 * R * i / (N - 1)
        pts = [proj(a, -R + 2 * R * j / M) if d == 0 else proj(-R + 2 * R * j / M, a) for j in range(M + 1)]
        for (x0, y0, z0), (x1, y1, z1) in zip(pts, pts[1:]):
            t = max(0, min(1, ((z0 + z1) / 2 + 0.75) / 1.7))
            parts.append(f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" '
                         f'stroke="{lerp(C_LO, C_HI, t)}" stroke-width="1.6" stroke-opacity="{0.35 + 0.35 * t:.2f}"/>')

layers = [(-1.15, 3), (-0.35, 4), (0.45, 4), (1.2, 2)]
nodes = [[(u, -0.9 + 1.8 * (k + 0.5) / n) for k in range(n)] for u, n in layers]


def curve(a, b, n=40):
    pts = [proj(a[0] + (b[0] - a[0]) * t / n, a[1] + (b[1] - a[1]) * t / n)[:2] for t in range(n + 1)]
    return 'M' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y in pts)


for L0, L1 in zip(nodes, nodes[1:]):
    for a in L0:
        for b in L1:
            parts.append(f'<path d="{curve(a, b)}" fill="none" stroke="#e2e8f0" stroke-width="1.5" stroke-opacity=".28"/>')
# 測地線っぽい経路をハイライト
path = [nodes[0][1], nodes[1][2], nodes[2][1], nodes[3][0]]
for a, b in zip(path, path[1:]):
    parts.append(f'<path d="{curve(a, b)}" fill="none" stroke="#f59e0b" stroke-width="4.5" stroke-linecap="round"/>')
for layer in nodes:
    for (u, v) in layer:
        x, y, _ = proj(u, v)
        hot = (u, v) in path
        parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{30 if hot else 22}" fill="url(#{"glow" if hot else "glow2"})"/>'
                     f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{9 if hot else 7}" fill="#fff"/>')
parts.append('<text x="64" y="96" font-family="DejaVu Serif" font-style="italic" font-size="44" fill="#cbd5e1">(M, g)</text>'
             f'<text x="{W - 64}" y="{H - 56}" font-family="DejaVu Serif" font-style="italic" font-size="34" fill="#94a3b8" text-anchor="end">∇ g = 0</text>')
write('diffgeometry-ndm', ''.join(parts))

# ---- 2. Typst と生成AI: Typst と脳をつなぐ ----
brain_paths = [
    "M12 5a3 3 0 1 0-5.997.125 4 4 0 0 0-2.526 5.77 4 4 0 0 0 .556 6.588A4 4 0 1 0 12 18Z",
    "M12 5a3 3 0 1 1 5.997.125 4 4 0 0 1 2.526 5.77 4 4 0 0 1-.556 6.588A4 4 0 1 1 12 18Z",
    "M15 13a4.5 4.5 0 0 1-3-4 4.5 4.5 0 0 1-3 4",
    "M17.599 6.5a3 3 0 0 0 .399-1.375", "M6.003 5.125A3 3 0 0 0 6.401 6.5",
    "M3.477 10.896a4 4 0 0 1 .585-.396", "M19.938 10.5a4 4 0 0 1 .585.396",
    "M6 18a4 4 0 0 1-1.967-.516", "M19.967 17.484A4 4 0 0 1 18 18",
]
brain = ''.join(f'<path d="{d}"/>' for d in brain_paths)
lx, rx, cy = 280, 920, 338
g0, g1 = lx + 170 + 70, rx - 170 - 70
dots = ''.join(
    f'<circle cx="{g0 + (g1 - g0) * i / 6:.1f}" cy="{cy}" r="{9 if i % 3 == 0 else 6}" fill="#94a3b8" opacity="{0.6 if i % 3 else 0.95}"/>'
    for i in range(7))
def spark(x, y, k):
    return (f'<path d="M{x},{y - k} Q{x},{y} {x + k},{y} Q{x},{y} {x},{y + k} Q{x},{y} {x - k},{y} Q{x},{y} {x},{y - k} Z" fill="#f59e0b"/>')
body2 = (
    '<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">'
    '<stop offset="0" stop-color="#0f172a"/><stop offset="1" stop-color="#1e293b"/></linearGradient>'
    '<filter id="sh2" x="-30%" y="-30%" width="160%" height="160%"><feDropShadow dx="0" dy="12" stdDeviation="18" flood-color="#000" flood-opacity=".5"/></filter></defs>'
    f'<rect width="{W}" height="{H}" fill="url(#bg)"/>'
    # Typst タイル
    f'<rect x="{lx - 170}" y="{cy - 170}" width="340" height="340" rx="56" fill="#fff" filter="url(#sh2)"/>'
    f'<g transform="translate({lx - 140},{cy - 54}) scale({280 / 91})">{inner("typst.svg", "#239dad")}</g>'
    # つなぐ線
    + dots +
    f'<path d="M{rx - 215},{cy - 26} l26,26 -26,26" fill="none" stroke="#94a3b8" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>'
    f'<path d="M{lx + 215},{cy - 26} l-26,26 26,26" fill="none" stroke="#94a3b8" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>'
    # 脳タイル
    f'<rect x="{rx - 170}" y="{cy - 170}" width="340" height="340" rx="56" fill="#fdf2f8" filter="url(#sh2)"/>'
    f'<g transform="translate({rx - 125},{cy - 125}) scale(10.4)" fill="none" stroke="#db2777" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">{brain}</g>'
    + spark(rx + 150, cy - 160, 34) + spark(rx + 196, cy - 98, 18)
)
write('typst-emoji-list', body2)

# ---- 3. OfficeでTypst: 拡張機能のアイコンをそのまま ----
body3 = (
    f'<rect width="{W}" height="{H}" fill="#fff"/>'
    f'<image x="{(W - 600) / 2}" y="{(H - 600) / 2}" width="600" height="600" xlink:href="{b64(PUB / "lizard-typst/icon.png")}"/>'
)
write('lizard-typst', body3)
