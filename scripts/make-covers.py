# 記事の表紙画像 (1200x675) を SVG で生成する
#   cd <作業ディレクトリ> && python3 ~/jijinbei-article/scripts/make-covers.py
#   resvg <name>.svg <name>.png
# スタイル: 生成りの紙 + 黒インクの線画。グラデーション・影・発光は使わない
import math, base64, pathlib

OUT = pathlib.Path.cwd()
HERE = pathlib.Path(__file__).parent
PUB = HERE.parent / 'public/images'
LOGOS = HERE / 'logos'
W, H = 1200, 675
PAPER, INK, GRAY = '#f6f4ef', '#222222', '#8a877f'
SERIF = 'DejaVu Serif'


def inner(name, color=None):
    t = (LOGOS / name).read_text()
    t = t[t.index('>', t.index('<svg')) + 1:t.rindex('</svg>')]
    return t.replace('currentColor', color) if color else t


def b64(p):
    mime = 'image/jpeg' if str(p).endswith('.jpg') else 'image/png'
    return f'data:{mime};base64,' + base64.b64encode(open(p, 'rb').read()).decode()


def write(name, body, bg=PAPER):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
           f'width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
           '<defs><marker id="ah" markerWidth="12" markerHeight="12" refX="10" refY="6" orient="auto-start-reverse" markerUnits="userSpaceOnUse">'
           f'<path d="M0,1 L11,6 L0,11" fill="none" stroke="{INK}" stroke-width="2"/></marker></defs>'
           f'<rect width="{W}" height="{H}" fill="{bg}"/>{body}</svg>')
    (OUT / f'{name}.svg').write_text(svg)


def label(x, y, main, sub='', size=34, anchor='middle', color=INK):
    t = f'<text x="{x:.1f}" y="{y:.1f}" font-family="{SERIF}" font-style="italic" font-size="{size}" fill="{color}" text-anchor="{anchor}">{main}'
    if sub:
        t += f'<tspan font-size="{size * .62:.0f}" dy="{size * .22:.0f}">{sub}</tspan>'
    return t + '</text>'


# ---- 1. 組み込みRust: マイコンボードの線画 + Rust ロゴ ----
def board(x, y, w, h):
    o = [f'<g fill="none" stroke="{INK}" stroke-width="2.5" stroke-linejoin="round">',
         f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="#dfe8d9"/>']
    n = 20
    pitch = (w - 56) / (n - 1)
    for i in range(n):
        px = x + 28 + i * pitch
        for py in (y + 18, y + h - 18):
            o.append(f'<circle cx="{px:.1f}" cy="{py}" r="7" fill="{PAPER}" stroke-width="2"/>')
    o.append(f'<rect x="{x - 22}" y="{y + h / 2 - 30}" width="52" height="60" rx="4" fill="{PAPER}"/>')
    cx, cy, s = x + w * 0.52, y + h / 2, 92
    for k in range(9):
        t = -s / 2 + 10 + k * (s - 20) / 8
        o.append(f'<path d="M{cx + t:.1f},{cy - s / 2} v-9 M{cx + t:.1f},{cy + s / 2} v9 '
                 f'M{cx - s / 2},{cy + t:.1f} h-9 M{cx + s / 2},{cy + t:.1f} h9" stroke-width="2"/>')
    o.append(f'<rect x="{cx - s / 2}" y="{cy - s / 2}" width="{s}" height="{s}" fill="{INK}"/>'
             f'<circle cx="{cx - s / 2 + 13}" cy="{cy - s / 2 + 13}" r="4" fill="{PAPER}" stroke="none"/>')
    o.append(f'<rect x="{x + w * 0.25}" y="{cy - 24}" width="52" height="48" rx="3" fill="{PAPER}"/>'
             f'<rect x="{x + w * 0.73}" y="{y + 46}" width="40" height="34" rx="4" fill="{PAPER}"/>'
             f'<circle cx="{x + w * 0.73 + 20}" cy="{y + 63}" r="9"/>'
             f'<rect x="{x + w * 0.80}" y="{y + h - 74}" width="22" height="14" rx="2" fill="#7bc47f"/>')
    for k in range(4):
        yy = cy - 24 + k * 16
        o.append(f'<path d="M{x + w * 0.25 + 52},{yy} H{cx - s / 2 - 9}" stroke-width="1.5"/>')
    o.append('</g>')
    return ''.join(o)


bw, bh = 540, 220
bx, by = 110, (H - bh) / 2
rr = 135
rcx, rcy = 905, H / 2
body1 = (board(bx, by, bw, bh)
         + f'<path d="M{bx + bw + 40},{rcy} H{rcx - rr - 34}" stroke="{INK}" stroke-width="5" stroke-dasharray="0 16" stroke-linecap="round"/>'
         + f'<g transform="translate({rcx - rr},{rcy - rr}) scale({2 * rr / 144})">{inner("rust.svg")}</g>')
write('embedded-rust', body1)


# ---- 2. Typst と生成AI: Typst ロゴと脳を矢印でつなぐ ----
brain_paths = [
    "M12 5a3 3 0 1 0-5.997.125 4 4 0 0 0-2.526 5.77 4 4 0 0 0 .556 6.588A4 4 0 1 0 12 18Z",
    "M12 5a3 3 0 1 1 5.997.125 4 4 0 0 1 2.526 5.77 4 4 0 0 1-.556 6.588A4 4 0 1 1 12 18Z",
    "M15 13a4.5 4.5 0 0 1-3-4 4.5 4.5 0 0 1-3 4",
    "M17.599 6.5a3 3 0 0 0 .399-1.375", "M6.003 5.125A3 3 0 0 0 6.401 6.5",
    "M3.477 10.896a4 4 0 0 1 .585-.396", "M19.938 10.5a4 4 0 0 1 .585.396",
    "M6 18a4 4 0 0 1-1.967-.516", "M19.967 17.484A4 4 0 0 1 18 18",
]
brain = ''.join(f'<path d="{d}"/>' for d in brain_paths)
cy = H / 2
tw = 330
body2 = (
    f'<g transform="translate({300 - tw / 2},{cy - tw * 35 / 91 / 2 + 8}) scale({tw / 91})">{inner("typst.svg", "#239dad")}</g>'
    f'<path d="M{520},{cy} H{700}" stroke="{INK}" stroke-width="2.5" marker-start="url(#ah)" marker-end="url(#ah)"/>'
    f'<g transform="translate({905 - 132},{cy - 132}) scale(11)" fill="none" stroke="{INK}" stroke-width="1.1" stroke-linecap="round" stroke-linejoin="round">{brain}</g>'
)
write('typst-emoji-list', body2)


# ---- 3. OfficeでTypst: 拡張機能のアイコンをそのまま ----
body3 = f'<image x="{(W - 600) / 2}" y="{(H - 600) / 2}" width="600" height="600" xlink:href="{b64(PUB / "lizard-typst/icon.png")}"/>'
write('lizard-typst', body3, bg='#fff')


# ---- 4. 微分幾何 NN: 多様体 M の 2 つのチャートと座標変換 φ ----
def surf(u, v):
    return (0.50 * math.exp(-((u - 0.2) ** 2 + (v + 0.15) ** 2) / 0.55)
            - 0.35 * math.exp(-((u + 0.95) ** 2 + (v - 0.9) ** 2) / 0.35))


TH = math.radians(28)


def proj(u, v):
    xr = math.cos(TH) * u - math.sin(TH) * v
    yr = math.sin(TH) * u + math.cos(TH) * v
    return 600 + 245 * xr, 178 + 62 * yr - 95 * surf(u, v)


def poly(pts, close=False):
    return 'M' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y in pts) + (' Z' if close else '')


R, N, M = 1.35, 15, 80
grid = []
for i in range(N):
    a = -R + 2 * R * i / (N - 1)
    grid.append(poly([proj(a, -R + 2 * R * j / M) for j in range(M + 1)]))
    grid.append(poly([proj(-R + 2 * R * j / M, a) for j in range(M + 1)]))
edge = ([proj(-R + 2 * R * j / M, -R) for j in range(M + 1)] + [proj(R, -R + 2 * R * j / M) for j in range(M + 1)]
        + [proj(R - 2 * R * j / M, R) for j in range(M + 1)] + [proj(-R, R - 2 * R * j / M) for j in range(M + 1)])

BLUE, RED = '#3b6ea8', '#b5532f'
charts = [((-0.5, 0.2), BLUE, 'U', 'i'), ((0.42, -0.2), RED, 'U', 'j')]


def disc(c, r=0.42, n=72):
    return [proj(c[0] + r * math.cos(2 * math.pi * k / n), c[1] + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


p = [f'<path d="{d}" fill="none" stroke="{GRAY}" stroke-width="1" stroke-opacity=".55"/>' for d in grid]
p.append(f'<path d="{poly(edge, True)}" fill="none" stroke="{INK}" stroke-width="2.2"/>')
for c, col, _, _ in charts:
    p.append(f'<path d="{poly(disc(c), True)}" fill="{col}" fill-opacity=".16" stroke="{col}" stroke-width="2.2"/>')
mx, my = proj(-R, -R)
p.append(label(mx - 18, my + 10, 'M', size=44, anchor='end'))
for (c, col, m, s), dx in zip(charts, (-1, 1)):
    pts = disc(c)
    top = min(pts, key=lambda q: q[1])
    p.append(label(top[0] + dx * 40, top[1] - 24, m, s, size=30, color=col))

SQ, sy = 210, 425
boxes = [(150, BLUE), (840, RED)]
for bx_, col in boxes:
    p.append(f'<rect x="{bx_}" y="{sy}" width="{SQ}" height="{SQ}" fill="none" stroke="{INK}" stroke-width="2"/>')
    for k in range(1, 6):
        q = SQ * k / 6
        p.append(f'<path d="M{bx_ + q},{sy} V{sy + SQ} M{bx_},{sy + q} H{bx_ + SQ}" stroke="{GRAY}" stroke-width="1" stroke-opacity=".5"/>')
    p.append(f'<ellipse cx="{bx_ + SQ / 2}" cy="{sy + SQ / 2}" rx="{SQ * .32}" ry="{SQ * .28}" fill="{col}" fill-opacity=".16" stroke="{col}" stroke-width="2.2"/>')
    p.append(f'<text x="{bx_ + SQ - 10}" y="{sy + SQ - 12}" font-family="{SERIF}" font-size="26" fill="{INK}" text-anchor="end">ℝ<tspan font-size="16" dy="-12">n</tspan></text>')

(ux, uy), (vx, vy) = proj(*charts[0][0]), proj(*charts[1][0])
p.append(f'<path d="M{ux - 40:.1f},{uy + 30:.1f} Q205,330 255,{sy - 14}" fill="none" stroke="{INK}" stroke-width="2" marker-end="url(#ah)"/>')
p.append(f'<path d="M{vx + 40:.1f},{vy + 30:.1f} Q995,330 945,{sy - 14}" fill="none" stroke="{INK}" stroke-width="2" marker-end="url(#ah)"/>')
p.append(label(190, 350, 'x', 'i', size=30, anchor='end'))
p.append(label(1010, 350, 'x', 'j', size=30, anchor='start'))
p.append(f'<path d="M{150 + SQ + 26},{sy + SQ / 2} Q600,{sy + SQ / 2 - 70} {840 - 26},{sy + SQ / 2}" fill="none" stroke="{INK}" stroke-width="2" marker-end="url(#ah)"/>')
p.append(f'<text x="600" y="{sy + SQ / 2 + 10}" font-family="{SERIF}" font-style="italic" font-size="32" fill="{INK}" text-anchor="middle">'
         'φ<tspan font-size="19" dy="7">i→j</tspan>'
         '<tspan dy="-7" font-style="normal"> = </tspan>x<tspan font-size="19" dy="7">j</tspan>'
         '<tspan dy="-7" font-style="normal"> ∘ </tspan>x<tspan font-size="19" dy="7">i</tspan>'
         '<tspan font-size="19" dy="-19" font-style="normal">−1</tspan></text>')
write('diffgeometry-ndm', ''.join(p))


# ---- 5. CNC自作: 卓上CNCの正面線画 + 削っている基板のヘアピンパターン ----
def cnc():
    g = [f'<g fill="none" stroke="{INK}" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round">']
    # 床・ベースフレーム
    g.append(f'<rect x="250" y="540" width="700" height="40" fill="{PAPER}"/>')
    for x in (270, 910):
        g.append(f'<rect x="{x - 15}" y="580" width="50" height="22"/>')
    # Y テーブル（リニアガイドの上の天板）
    g.append(f'<path d="M290,540 v-18 h620 v18"/>')
    g.append(f'<rect x="300" y="490" width="600" height="32" fill="{PAPER}"/>')
    # 基板（ヘアピン型フィルタ）
    g.append(f'<rect x="420" y="474" width="360" height="16" fill="#e8c9a6"/>')
    # 柱とX梁
    for x in (230, 930):
        g.append(f'<rect x="{x}" y="150" width="40" height="390" fill="{PAPER}"/>')
    g.append(f'<rect x="230" y="110" width="740" height="40" fill="{PAPER}"/>')
    g.append(f'<rect x="230" y="160" width="740" height="26" fill="{PAPER}"/>')
    # X 送り: ボールねじとモータ
    g.append(f'<path d="M270,173 H930" stroke-dasharray="3 7" stroke-width="2"/>')
    g.append(f'<rect x="970" y="146" width="58" height="54" fill="{PAPER}"/>')
    # Z プレートとスピンドル
    g.append(f'<rect x="520" y="130" width="170" height="250" fill="{PAPER}"/>')
    g.append(f'<rect x="575" y="70" width="60" height="60" fill="{PAPER}"/>')
    g.append(f'<rect x="555" y="210" width="100" height="150" rx="6" fill="{PAPER}"/>')
    g.append(f'<rect x="538" y="250" width="134" height="56" fill="{PAPER}"/>')
    g.append(f'<rect x="588" y="360" width="34" height="38" fill="{PAPER}"/>')
    g.append(f'<path d="M598,398 h14 l-3,58 h-8 Z" fill="{INK}"/>')
    g.append(f'<path d="M605,456 v14" stroke-width="2"/>')
    # 切り粉
    for dx, dy in ((-40, 0), (-22, -8), (30, -4), (46, -12), (-58, -14), (62, 2)):
        g.append(f'<path d="M{605 + dx},{470 + dy} l6,-4" stroke-width="2"/>')
    g.append('</g>')
    # 削っている基板（3段ヘアピン型フィルタ）の拡大図
    hx, hy = 1080, 270
    g.append(f'<g fill="none" stroke="#b5532f" stroke-width="5" stroke-linecap="round" stroke-linejoin="round">'
             f'<path d="M{hx - 34},{hy + 125} H{hx} M{hx},{hy} V{hy + 140} H{hx + 30} V{hy}"/>'
             f'<path d="M{hx + 42},{hy + 140} V{hy} H{hx + 72} V{hy + 140}"/>'
             f'<path d="M{hx + 84},{hy} V{hy + 140} H{hx + 114} V{hy}"/>'
             f'<path d="M{hx + 114},{hy + 125} H{hx + 148}"/></g>')
    g.append(f'<circle cx="605" cy="470" r="34" fill="none" stroke="{GRAY}" stroke-width="1.5" stroke-dasharray="4 5"/>'
             f'<path d="M639,462 Q860,390 1030,360" fill="none" stroke="{GRAY}" stroke-width="1.5" stroke-dasharray="4 5"/>')
    return ''.join(g)


write('diy-cnc', f'<g transform="translate(-110,0)">{cnc()}</g>')
print('ok')
