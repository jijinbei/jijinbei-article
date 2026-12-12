# 1090 MHz 3段ヘアピン型バンドパスフィルタの3Dモデル (GLB) を作る
#   python3 scripts/make-filter-glb.py ~/1GHz-antenna/filter/cam/params.json public/images/diy-cnc/filter.glb
# 寸法は 1GHz-antenna/filter/make_gerber.py と同じ計算。銅は厚み 35 µm の板、穴は黒い円柱、
# SMA は端面実装の外形を箱と円柱で簡略化したもの（実物の寸法とは少し違う）。
import json, math, struct, sys
from pathlib import Path

P = json.loads(Path(sys.argv[1]).read_text())
OUT = Path(sys.argv[2])
w, d, s, H, ty, wf, feed, my = (P[k] for k in ("w", "d", "s", "H", "ty", "wf", "feed", "margin_y"))
pitch = d + w + s
xend = 2 * pitch + d
x0, y0 = -feed, -my
L, B = xend + 2 * feed, H + 2 * my
T_FR4, T_CU = 1.6, 0.035


def T(x, y):
    return x - x0, y - y0


# ---- 形状 (mm, 基板の左下が原点、z は厚み方向) ----
meshes = {}  # material -> (positions, normals, indices)


def add(mat, pos, nrm, idx):
    P_, N_, I_ = meshes.setdefault(mat, ([], [], []))
    base = len(P_)
    P_ += pos; N_ += nrm; I_ += [base + i for i in idx]


def box(mat, xa, ya, za, xb, yb, zb):
    xa, xb = sorted((xa, xb)); ya, yb = sorted((ya, yb)); za, zb = sorted((za, zb))
    faces = [((1, 0, 0), [(xb, ya, za), (xb, yb, za), (xb, yb, zb), (xb, ya, zb)]),
             ((-1, 0, 0), [(xa, yb, za), (xa, ya, za), (xa, ya, zb), (xa, yb, zb)]),
             ((0, 1, 0), [(xb, yb, za), (xa, yb, za), (xa, yb, zb), (xb, yb, zb)]),
             ((0, -1, 0), [(xa, ya, za), (xb, ya, za), (xb, ya, zb), (xa, ya, zb)]),
             ((0, 0, 1), [(xa, ya, zb), (xb, ya, zb), (xb, yb, zb), (xa, yb, zb)]),
             ((0, 0, -1), [(xa, yb, za), (xb, yb, za), (xb, ya, za), (xa, ya, za)])]
    for n, q in faces:
        add(mat, q, [n] * 4, [0, 1, 2, 0, 2, 3])


def cyl(mat, c, axis, r, h, seg=32):
    # axis: 'x' か 'z'。c は底面の中心
    pos, nrm, idx = [], [], []
    def pt(a, t):
        u, v = r * math.cos(a), r * math.sin(a)
        return (c[0] + t, c[1] + u, c[2] + v) if axis == 'x' else (c[0] + u, c[1] + v, c[2] + t)
    def nv(a):
        return (0, math.cos(a), math.sin(a)) if axis == 'x' else (math.cos(a), math.sin(a), 0)
    for i in range(seg):
        a0, a1 = 2 * math.pi * i / seg, 2 * math.pi * (i + 1) / seg
        k = len(pos)
        pos += [pt(a0, 0), pt(a1, 0), pt(a1, h), pt(a0, h)]
        nrm += [nv(a0), nv(a1), nv(a1), nv(a0)]
        idx += [k, k + 1, k + 2, k, k + 2, k + 3]
    for t, sgn in ((0, -1), (h, 1)):
        k = len(pos)
        n = (sgn, 0, 0) if axis == 'x' else (0, 0, sgn)
        pos.append((c[0] + t, c[1], c[2]) if axis == 'x' else (c[0], c[1], c[2] + t))
        nrm.append(n)
        for i in range(seg):
            pos.append(pt(2 * math.pi * i / seg, t)); nrm.append(n)
        for i in range(seg):
            a, b = k + 1 + i, k + 1 + (i + 1) % seg
            idx += [k, a, b] if sgn > 0 else [k, b, a]
    add(mat, pos, nrm, idx)


def rect_top(xa, ya, xb, yb, mat='copper'):
    (xa, ya), (xb, yb) = T(xa, ya), T(xb, yb)
    box(mat, xa, ya, T_FR4, xb, yb, T_FR4 + T_CU)


# 基板と裏面の全面グランド
box('fr4', 0, 0, 0, L, B, T_FR4)
box('copper', 0, 0, -T_CU, L, B, 0)

# ヘアピン3個（U・逆U・U）を長方形3枚ずつで
for i in range(3):
    xa, xb = i * pitch, i * pitch + d
    rect_top(xa - w / 2, 0, xa + w / 2, H)
    rect_top(xb - w / 2, 0, xb + w / 2, H)
    yb = 0 if i % 2 == 0 else H - w
    rect_top(xa + w / 2, yb, xb - w / 2, yb + w)

# 入出力の 50 Ω 線路
rect_top(-feed, ty - wf / 2, 0, ty + wf / 2)
rect_top(xend, ty - wf / 2, xend + feed, ty + wf / 2)

# SMA のグランドパッドと穴
g, ph, phh = P["sma_gap"], P["sma_pad"], P["sma_pad_h"]
for xa, xb in ((-feed, -feed + ph), (xend + feed - ph, xend + feed)):
    up = (ty + wf / 2 + g, ty + wf / 2 + g + phh)
    dn = (ty - wf / 2 - g - phh, ty - wf / 2 - g)
    for ya, yb in (up, dn):
        rect_top(xa, ya, xb, yb)
        for xx in (xa + 1.5, xb - 1.5):
            cx, cy = T(xx, (ya + yb) / 2)
            cyl('hole', (cx, cy, -T_CU - 0.01), 'z', P["via_d"] / 2, T_FR4 + 2 * T_CU + 0.02, 20)

# 端面実装 SMA（簡略形状）: 基板の端に本体、外へネジ部、中心ピンは線路の上
_, yc = T(0, ty)
zc = T_FR4 / 2
for side in (-1, 1):
    xe = 0 if side < 0 else L
    # 本体は基板の外側に置き、基板を挟む2本の足を表裏に出す
    bx0, bx1 = (xe - 6.35, xe) if side < 0 else (xe, xe + 6.35)
    leg = wf / 2 + g + phh / 2  # 足はグランドパッドの中心に乗せる
    box('gold', bx0, yc - leg - 1, zc - 3.2, bx1, yc + leg + 1, zc + 3.2)
    for zz in (T_FR4 + T_CU, -T_CU - 0.6):
        for dy in (-leg, leg):
            lx0, lx1 = (xe, xe + 4) if side < 0 else (xe - 4, xe)
            box('gold', lx0, yc + dy - 0.5, zz, lx1, yc + dy + 0.5, zz + 0.6)
    pin = (xe, xe + 3) if side < 0 else (xe - 3, xe)
    box('gold', pin[0], yc - 0.25, T_FR4 + T_CU, pin[1], yc + 0.25, T_FR4 + T_CU + 0.4)
    tx = bx0 - 8 if side < 0 else bx1
    cyl('gold', (tx, yc, zc), 'x', 3.1, 8)
    # ネジ部の先端に白い絶縁体の面
    cyl('ptfe', (tx - 0.05 if side < 0 else tx + 8, yc, zc), 'x', 2.05, 0.05)

MATERIALS = {
    'fr4':    ([0.42, 0.45, 0.30, 1], 0.0, 0.7),
    'copper': ([0.80, 0.42, 0.22, 1], 0.8, 0.35),
    'hole':   ([0.05, 0.05, 0.05, 1], 0.0, 0.8),
    'gold':   ([0.95, 0.78, 0.40, 1], 1.0, 0.3),
    'ptfe':   ([0.95, 0.95, 0.93, 1], 0.0, 0.6),
}

# ---- glTF 2.0 (GLB) に書き出す: mm → m、z（厚み）を上にして Y-up へ (x, y, z) -> (x, z, -y) ----
cx, cy = L / 2, B / 2
bin_ = bytearray()
gl = {"asset": {"version": "2.0", "generator": "make-filter-glb.py"}, "scene": 0,
      "scenes": [{"nodes": [0]}], "nodes": [{"mesh": 0, "name": "hairpin-filter"}],
      "meshes": [{"primitives": []}], "materials": [], "accessors": [], "bufferViews": []}


def view(data, target):
    while len(bin_) % 4: bin_.append(0)
    gl["bufferViews"].append({"buffer": 0, "byteOffset": len(bin_), "byteLength": len(data), "target": target})
    bin_.extend(data)
    return len(gl["bufferViews"]) - 1


for name, (pos, nrm, idx) in meshes.items():
    if name not in MATERIALS:
        continue
    col, metal, rough = MATERIALS[name]
    gl["materials"].append({"name": name, "pbrMetallicRoughness": {"baseColorFactor": col, "metallicFactor": metal, "roughnessFactor": rough}})
    v = [((x - cx) / 1000, z / 1000, -(y - cy) / 1000) for x, y, z in pos]
    n = [(a, c, -b) for a, b, c in nrm]
    pv = view(b"".join(struct.pack("<3f", *p) for p in v), 34962)
    nv_ = view(b"".join(struct.pack("<3f", *p) for p in n), 34962)
    iv = view(b"".join(struct.pack("<I", i) for i in idx), 34963)
    acc = gl["accessors"]
    acc.append({"bufferView": pv, "componentType": 5126, "count": len(v), "type": "VEC3",
                "min": [min(p[k] for p in v) for k in range(3)], "max": [max(p[k] for p in v) for k in range(3)]})
    acc.append({"bufferView": nv_, "componentType": 5126, "count": len(n), "type": "VEC3"})
    acc.append({"bufferView": iv, "componentType": 5125, "count": len(idx), "type": "SCALAR"})
    a = len(acc)
    gl["meshes"][0]["primitives"].append({"attributes": {"POSITION": a - 3, "NORMAL": a - 2}, "indices": a - 1,
                                          "material": len(gl["materials"]) - 1})

while len(bin_) % 4: bin_.append(0)
gl["buffers"] = [{"byteLength": len(bin_)}]
js = json.dumps(gl, separators=(",", ":")).encode()
while len(js) % 4: js += b" "
glb = struct.pack("<III", 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(bin_))
glb += struct.pack("<II", len(js), 0x4E4F534A) + js + struct.pack("<II", len(bin_), 0x004E4942) + bytes(bin_)
OUT.write_bytes(glb)
print(f"board {L:.1f} x {B:.1f} mm, {sum(len(m[2]) // 3 for m in meshes.values())} triangles -> {OUT} ({len(glb)} bytes)")
