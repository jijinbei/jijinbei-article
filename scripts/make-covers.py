# 記事の表紙画像を生成する: python3 scripts/make-covers.py && resvg <name>.svg <name>.png
import math, base64, pathlib

OUT = pathlib.Path(__file__).parent
PUB = pathlib.Path.home() / 'jijinbei-article/public/images'
W, H = 1200, 675


def b64(p):
    mime = 'image/jpeg' if str(p).endswith('.jpg') else 'image/png'
    return f'data:{mime};base64,' + base64.b64encode(open(p, 'rb').read()).decode()


def rust_gear(cx, cy, r, fill='#000'):
    """Rust 風の歯車 + R"""
    n = 32
    pts = []
    for i in range(n * 2):
        a = math.pi * 2 * i / (n * 2) - math.pi / 2
        rr = r if i % 2 == 0 else r * 0.86
        pts.append(f'{cx + rr * math.cos(a):.2f},{cy + rr * math.sin(a):.2f}')
    teeth = 'M' + ' L'.join(pts) + ' Z'
    ri = r * 0.70
    hole = (f'M{cx + ri},{cy} A{ri},{ri} 0 1,0 {cx - ri},{cy} A{ri},{ri} 0 1,0 {cx + ri},{cy} Z')
    # 5 個のリベット（内側の三角突起の代わりに小円）
    rivets = ''.join(
        f'<circle cx="{cx + r * 0.62 * math.cos(math.pi * 2 * k / 5 - math.pi / 2):.2f}" '
        f'cy="{cy + r * 0.62 * math.sin(math.pi * 2 * k / 5 - math.pi / 2):.2f}" r="{r * 0.07:.2f}" fill="{fill}"/>'
        for k in range(5))
    ring = f'<path d="{teeth} {hole}" fill="{fill}" fill-rule="evenodd"/>'
    letter = (f'<text x="{cx}" y="{cy + r * 0.36:.2f}" font-family="DejaVu Serif" font-weight="bold" '
              f'font-size="{r * 1.05:.1f}" text-anchor="middle" fill="{fill}">R</text>')
    return ring + rivets + letter


def write(name, body):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
           f'width="{W}" height="{H}" viewBox="0 0 {W} {H}">{body}</svg>')
    (OUT / f'{name}.svg').write_text(svg)


# ---- 1. 組み込みRust: ラズピコ写真に Rust の歯車 ----
# 元写真 1040x871 を幅いっぱいにして y=110 から 16:9 で切り出す
s = W / 1040
photo = f'<image x="0" y="{-110 * s:.1f}" width="{W}" height="{871 * s:.1f}" xlink:href="{b64(PUB / "embedded_rust/Ltika.jpg")}"/>'
gx, gy, gr = 610, 318, 128  # RP2040 チップの上
gear = (
    '<defs><filter id="sh" x="-30%" y="-30%" width="160%" height="160%">'
    '<feDropShadow dx="0" dy="10" stdDeviation="12" flood-color="#000" flood-opacity=".55"/></filter></defs>'
    f'<circle cx="{gx}" cy="{gy}" r="{gr * 1.12}" fill="#fff" opacity=".92" filter="url(#sh)"/>'
    + rust_gear(gx, gy, gr, '#000'))
write('embedded-rust', photo + gear)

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
    f'<text x="{lx}" y="{cy + 38}" font-family="DejaVu Sans" font-weight="bold" font-size="104" text-anchor="middle" fill="#239dad">typst</text>'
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

# ---- 3. Office x Typst ----
body3 = (
    '<defs><linearGradient id="bg3" x1="0" y1="0" x2="1" y2="1">'
    '<stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#e0f4f7"/></linearGradient></defs>'
    f'<rect width="{W}" height="{H}" fill="url(#bg3)"/>'
    f'<rect x="0" y="0" width="{W}" height="14" fill="#d83b01"/><rect x="{W / 2}" y="0" width="{W / 2}" height="14" fill="#239dad"/>'
    f'<image x="{W / 2 - 110}" y="70" width="220" height="220" xlink:href="{b64(PUB / "lizard-typst/icon.png")}"/>'
    f'<text x="{W / 2}" y="470" font-family="DejaVu Sans" font-weight="bold" font-size="132" text-anchor="middle">'
    '<tspan fill="#d83b01">Office</tspan><tspan fill="#94a3b8" font-weight="normal" dx="28">×</tspan>'
    '<tspan fill="#239dad" dx="28">Typst</tspan></text>'
    f'<text x="{W / 2}" y="560" font-family="Noto Sans CJK JP" font-size="40" text-anchor="middle" fill="#475569">Office で Typst の数式を書く拡張機能</text>'
)
write('lizard-typst', body3)
print('ok')
