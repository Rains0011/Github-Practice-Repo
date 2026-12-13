"""Group D textures: tileable normal maps (OpenGL +Y) and RGBA decals. Deterministic (numpy + PIL).

Run: python3 district/src/d_textures.py   -> district/textures/*.png, district/builds/renders/D_textures.png
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
DROOT = os.path.abspath(os.path.join(HERE, ".."))
OUT = os.path.join(DROOT, "textures")
REN = os.path.join(DROOT, "builds", "renders")
N = 1024


def tnoise(shape, seed, beta=2.0, ax=1.0, ay=1.0):
    """Tileable noise (FFT, 1/f^beta), unit std. ax/ay scale the frequency axes (large ay = streaks along y)."""
    rng = np.random.default_rng(seed)
    h, w = shape
    fy = np.fft.fftfreq(h)[:, None] * h * ay
    fx = np.fft.fftfreq(w)[None, :] * w * ax
    r = np.sqrt(fx ** 2 + fy ** 2)
    r[0, 0] = 1e9
    spec = 1.0 / r ** (beta / 2.0)
    n = np.fft.ifft2(np.fft.fft2(rng.standard_normal(shape)) * spec).real
    n -= n.mean()
    return n / (n.std() + 1e-12)


def smooth(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def normal_from_height(h, strength=1.0):
    """h in pixel units. OpenGL convention: +X right, +Y = image up (green up). Wraps (tileable)."""
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2.0
    dyr = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / 2.0  # per row (downwards)
    nx, ny, nz = -dx * strength, dyr * strength, np.ones_like(h)
    L = np.sqrt(nx ** 2 + ny ** 2 + nz ** 2)
    n = np.stack([nx / L, ny / L, nz / L], -1)
    return n


def save_normal(n, name):
    img = np.clip((n * 0.5 + 0.5) * 255 + 0.5, 0, 255).astype(np.uint8)
    Image.fromarray(img, "RGB").save(os.path.join(OUT, name + ".png"))
    return img


def hash01(*a):
    x = 0
    for v in a:
        x = (x * 73856093 ^ int(v) * 19349663 + 83492791) & 0xFFFFFFFF
    x = (x ^ (x >> 13)) * 1274126177 & 0xFFFFFFFF
    return ((x ^ (x >> 16)) & 0xFFFF) / 65535.0


# ------------------------------------------------------------------ ashlar
def ashlar():
    """1 m tile: 4 courses of 0.25 m, 2 blocks of 0.5 m per course, running bond. 1 px ~ 1 mm."""
    y, x = np.mgrid[0:N, 0:N]
    c = y // 256
    ry = y % 256
    xo = np.where(c % 2 == 1, 256, 0)
    xs = (x + xo) % 1024
    bi = xs // 512
    rx = xs % 512
    d = np.minimum.reduce([rx, 511 - rx, ry, 255 - ry]).astype(float)
    JD, JF, JB = 6.0, 3.0, 3.0  # depth 6 mm, flat half-width 3 px, bevel 3 px
    t = np.clip((d - JF) / JB, 0, 1)
    joint = -JD * (1 - smooth(t))
    h = joint.copy()
    # per-block subtle tilt + offset
    sx = np.zeros((N, N)); sy = np.zeros((N, N))
    for ci in range(4):
        for b in range(2):
            m = (c == ci) & (bi == b)
            sx[m] = (hash01(ci, b, 1) - 0.5) * 0.012
            sy[m] = (hash01(ci, b, 2) - 0.5) * 0.012
    h += sx * (rx - 256) + sy * (ry - 128)
    inner = smooth((d - JF) / 12.0)  # keep noise off the joint floor
    h += inner * (1.6 * tnoise((N, N), 11, 2.6) + 0.55 * tnoise((N, N), 12, 1.2) + 0.25 * tnoise((N, N), 13, 0.4))
    return save_normal(normal_from_height(h, 1.0), "T_Ashlar_N")


# ------------------------------------------------------------------ trim sheet
def trim():
    """1024x1024, 6 horizontal bands (top to bottom): torus, cavetto, fillet, chamfer, dentil, plain worn."""
    edges = [0, 171, 342, 513, 684, 854, 1024]
    h = np.zeros((N, N))
    xs = np.arange(N)[None, :]
    for k in range(6):
        r0, r1 = edges[k], edges[k + 1]
        H = r1 - r0
        s = ((np.arange(r0, r1) + 0.5 - r0) / H)[:, None] * np.ones((1, N))
        if k == 0:  # torus bead
            u = np.clip((s - 0.08) / 0.84, 0, 1) * 2 - 1
            band = 62 * np.sqrt(np.clip(1 - u ** 2, 0, 1)) * ((s > 0.08) & (s < 0.92))
        elif k == 1:  # cavetto: concave quarter circle, then a small step back
            u = np.clip(s / 0.9, 0, 1)
            band = -55 * np.sqrt(np.clip(1 - (1 - u) ** 2, 0, 1)) * (s < 0.9)
        elif k == 2:  # fillet: raised flat strip, bevelled edges
            band = 20 * smooth((s - 0.12) / 0.08) * smooth((0.88 - s) / 0.08)
        elif k == 3:  # chamfer: 45-degree ramp then flat then fillet down
            ramp = np.clip((s - 0.1) / 0.55, 0, 1) * 52
            band = ramp * smooth((0.9 - s) / 0.07)
        elif k == 4:  # dentil strip
            tooth = smooth((np.abs(((xs % 64) - 32)) * -1 + 20) / 5.0)  # 40 px tooth, 24 px gap, bevelled
            ledge = smooth((s - 0.15) / 0.05) * smooth((0.85 - s) / 0.05)
            band = 6 * ledge + 22 * tooth * ledge
        else:  # plain worn
            band = 1.8 * np.sin(np.pi * np.clip(s, 0, 1)) ** 0.5 * 0
        h[r0:r1] = band
    h += 0.9 * tnoise((N, N), 21, 2.4) + 0.3 * tnoise((N, N), 22, 0.8)
    wear = tnoise((N, N), 23, 3.0)
    mask = np.zeros((N, 1)); mask[edges[5]:edges[6]] = 1.0
    h += mask * (2.2 * wear + 1.0 * tnoise((N, N), 24, 1.6))
    return save_normal(normal_from_height(h, 1.0), "T_Trim_N")


# ------------------------------------------------------------------ slate
def slate():
    """0.6 m tile: 2 slates (0.3 m) across, 3 courses (0.2 m). Courses overlap: each shows a ramp up to its bottom edge."""
    y, x = np.mgrid[0:N, 0:N].astype(float)
    ch = N / 3.0
    c = np.floor(y / ch).astype(int)
    s = (y - c * ch) / ch  # 0 at top of exposed part, 1 at lower edge
    xo = np.where(c % 2 == 1, N / 4.0, 0.0)
    xs = (x + xo) % N
    sw = N / 2.0
    bi = (xs // sw).astype(int)
    rx = xs % sw
    h = 7.0 * s ** 1.3
    h = np.where(s > 0.93, h * (1 - (s - 0.93) / 0.07 * 0.0), h)
    # lower edge bevel (thick edge) and drop
    edge = smooth((s - 0.90) / 0.10)
    h += 3.0 * edge
    # vertical joints between slates (shallow gap)
    dj = np.minimum(rx, sw - 1 - rx)
    h -= 3.5 * (1 - smooth(dj / 5.0))
    # per slate tilt/offset
    off = np.zeros((N, N)); tl = np.zeros((N, N))
    for ci in range(3):
        for b in range(2):
            m = (c == ci) & (bi == b)
            off[m] = (hash01(ci, b, 5) - 0.5) * 2.0
            tl[m] = (hash01(ci, b, 6) - 0.5) * 0.02
    h += off + tl * (rx - sw / 2)
    h += 0.9 * tnoise((N, N), 31, 2.6, 1, 2) + 0.3 * tnoise((N, N), 32, 1.0)
    return save_normal(normal_from_height(h, 1.0), "T_Slate_N")


# ------------------------------------------------------------------ wood
def wood():
    """1 m tile, 5 vertical planks of 0.2 m with 3 mm bevelled gaps and long grain."""
    y, x = np.mgrid[0:N, 0:N].astype(float)
    pw = N / 5.0
    pi = np.floor(x / pw).astype(int)
    rx = x - pi * pw
    dj = np.minimum(rx, pw - 1 - rx)
    h = -5.0 * (1 - smooth((dj - 2.0) / 4.0))
    g1 = tnoise((N, N), 41, 2.0, 1, 14)   # long streaks (low freq along y)
    g2 = tnoise((N, N), 42, 1.4, 1, 10)
    ring = np.zeros((N, N))
    ph = np.zeros((N, N)); amp = np.zeros((N, N)); sl = np.zeros((N, N))
    for k in range(5):
        m = pi == k
        ph[m] = hash01(k, 3) * 6.28
        amp[m] = 0.7 + hash01(k, 4) * 0.6
        sl[m] = (hash01(k, 7) - 0.5) * 0.012
    warp = 0.5 * tnoise((N, N), 43, 2.2, 1, 6)
    ring = np.sin(rx / pw * 2 * np.pi * (5 + 6 * np.array([hash01(k, 9) for k in range(5)])[pi % 5]) + ph + 3 * warp)
    h += amp * (1.4 * g1 + 0.7 * g2 + 0.7 * ring * smooth(dj / 10.0)) + sl * (rx - pw / 2) * 3
    # knots
    for k in range(5):
        if hash01(k, 11) > 0.35:
            cx = (k + 0.3 + 0.4 * hash01(k, 12)) * pw
            cy = hash01(k, 13) * N
            for dy_ in (-N, 0, N):
                r = np.sqrt((x - cx) ** 2 + ((y - cy + dy_) * 1.6) ** 2)
                h += 3.0 * np.exp(-(r / 14.0) ** 2) * (1 + 0.6 * np.sin(r / 2.2))
    return save_normal(normal_from_height(h, 1.0), "T_Wood_N")


# ------------------------------------------------------------------ decals
def edge_window(w, h, f=0.12):
    y, x = np.mgrid[0:h, 0:w]
    ex = smooth(np.minimum(x, w - 1 - x) / (w * f))
    ey = smooth(np.minimum(y, h - 1 - y) / (h * f))
    return ex * ey


def save_rgba(rgb, a, name):
    img = np.dstack([np.clip(rgb, 0, 255), np.clip(a * 255, 0, 255)]).astype(np.uint8)
    Image.fromarray(img, "RGBA").save(os.path.join(OUT, name + ".png"))
    return img


def soot():
    M = 512
    rng = np.random.default_rng(51)
    y, x = np.mgrid[0:M, 0:M].astype(float)
    a = np.zeros((M, M))
    for _ in range(26):
        cx = rng.uniform(40, M - 40); w = rng.uniform(6, 26); L = rng.uniform(0.35, 0.95) * M
        wob = np.sin(y / rng.uniform(25, 60) + rng.uniform(0, 6)) * rng.uniform(1, 5)
        prof = np.exp(-(((x - cx - wob) / w) ** 2))
        fade = np.clip(1 - y / L, 0, 1) ** 1.5
        a = np.maximum(a, prof * fade * rng.uniform(0.35, 0.9))
    a *= 0.55 + 0.45 * smooth(0.5 + 0.5 * tnoise((M, M), 52, 1.6, 1, 3))
    a *= smooth(y / 10.0)  # soft start at top
    a *= edge_window(M, M, 0.08)
    col = np.dstack([np.full((M, M), 18.0), np.full((M, M), 16.0), np.full((M, M), 14.0)])
    return save_rgba(col, np.clip(a, 0, 1), "D_Soot_Streak")


def stain():
    M = 512
    y, x = np.mgrid[0:M, 0:M].astype(float)
    cx, cy = M / 2, M * 0.45
    n = tnoise((M, M), 61, 2.2)
    r = np.sqrt(((x - cx) / (M * 0.36)) ** 2 + ((y - cy) / (M * 0.42)) ** 2) + 0.12 * n
    body = smooth((1.0 - r) / 0.45)
    ring = np.exp(-(((r - 0.92) / 0.07) ** 2))  # tide mark
    a = np.clip(0.45 * body + 0.55 * ring, 0, 1)
    # drips down from the lower rim
    drip = np.exp(-(((x - cx + 60 * np.sin(x / 40.0)) % 70 - 35) / 8.0) ** 2) * smooth((y - cy) / 60.0) * smooth((M * 0.92 - y) / 80.0)
    a = np.maximum(a, 0.35 * drip * smooth(1.3 - np.abs(x - cx) / (M * 0.3)))
    a *= edge_window(M, M, 0.1) * (0.75 + 0.25 * smooth(0.5 + 0.4 * n))
    t = np.clip(ring + 0.3 * n, 0, 1)
    col = np.dstack([85 + 25 * t, 66 + 18 * t, 38 + 8 * t])
    return save_rgba(col, a, "D_Water_Stain")


def crack():
    S = 4
    M = 512 * S
    img = Image.new("L", (M, M), 0)
    d = ImageDraw.Draw(img)
    rng = np.random.default_rng(71)

    def branch(p, ang, length, width, depth):
        pts = [p]
        seg = 14 * S
        steps = int(length / seg)
        for i in range(steps):
            ang += rng.normal(0, 0.28)
            p = (p[0] + seg * np.cos(ang) * rng.uniform(0.7, 1.2), p[1] + seg * np.sin(ang) * rng.uniform(0.7, 1.2))
            w = max(1, int(width * (1 - i / steps) ** 0.8))
            d.line([pts[-1], p], fill=255, width=w)
            pts.append(p)
            if depth < 3 and rng.random() < 0.22 and i > 2:
                branch(p, ang + rng.choice([-1, 1]) * rng.uniform(0.5, 1.1), length * rng.uniform(0.25, 0.5) * (1 - i / steps) * 1.5, width * 0.6, depth + 1)
    branch((M * 0.50, M * 0.06), np.pi / 2 + 0.1, M * 0.88, 7 * S, 0)
    branch((M * 0.50, M * 0.40), np.pi / 2 - 0.9, M * 0.42, 4 * S, 1)
    im = img.resize((512, 512), Image.LANCZOS)
    a = np.asarray(im, float) / 255.0
    ab = np.asarray(im.filter(ImageFilter.GaussianBlur(2.5)), float) / 255.0
    alpha = np.clip(np.maximum(a, ab * 0.5), 0, 1)
    alpha *= edge_window(512, 512, 0.04)
    col = np.dstack([np.full((512, 512), 11.0), np.full((512, 512), 10.0), np.full((512, 512), 9.0)])
    return save_rgba(col, alpha, "D_Crack")


def moss():
    M = 512
    y, x = np.mgrid[0:M, 0:M].astype(float)
    n1 = tnoise((M, M), 81, 2.4)
    n2 = tnoise((M, M), 82, 1.0)
    # patchy: clumps along a loose band, ragged edges
    field = n1 * 0.9 + n2 * 0.35 - 0.1 * ((x - M / 2) ** 2 + (y - M / 2) ** 2) / (M / 2) ** 2 * 3
    a = smooth((field - 0.0) / 0.45)
    a *= 0.65 + 0.35 * smooth(0.5 + 0.5 * n2)
    a *= edge_window(M, M, 0.1)
    g = smooth(0.5 + 0.5 * tnoise((M, M), 83, 1.2))
    col = np.dstack([22 + 22 * g, 34 + 40 * g, 14 + 14 * g])
    col *= (0.55 + 0.45 * smooth(0.5 + 0.5 * n2))[..., None]
    return save_rgba(col, a, "D_Moss")


# ------------------------------------------------------------------ checks + contact sheet
def seam(img, name, axes=(1, 0)):
    """Compare the wrap seam (last vs first row/col) with the mean/max delta between ordinary neighbours."""
    a = img.astype(int)
    out = []
    for ax in axes:
        sd = np.abs(np.take(a, 0, ax) - np.take(a, -1, ax))
        inner = np.abs(np.diff(a, axis=ax))
        mean_in = inner.mean()
        p999 = np.percentile(inner, 99.9)
        out.append((sd.mean(), mean_in, sd.max(), p999))
    print(f"{name}: seam mean/max delta  x: {out[0][0]:.2f}/{out[0][2]} (interior mean {out[0][1]:.2f}, p99.9 {out[0][3]:.0f})"
          f"  y: {out[1][0]:.2f}/{out[1][2]} (interior mean {out[1][1]:.2f}, p99.9 {out[1][3]:.0f})")
    return out


def shade(nm, tiles=1):
    n = nm.astype(float) / 255 * 2 - 1
    L = np.array([-0.5, 0.6, 0.62]); L /= np.linalg.norm(L)  # light from upper left
    v = np.clip((n * L).sum(-1), 0, 1) * 0.9 + 0.05
    g = (v * 255).astype(np.uint8)
    return np.dstack([g, g, g])


def sheet(maps):
    T = 384
    cols = 4
    W = cols * T
    canvas = Image.new("RGB", (W, T * 3 + 90), (40, 40, 44))
    d = ImageDraw.Draw(canvas)
    try:
        f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 14)
    except Exception:
        f = ImageFont.load_default()
    for i, (nm, arr) in enumerate(maps):
        x0 = i * T
        # tile 2x2 downsized to show repeat
        tile = np.tile(arr, (2, 2, 1))
        canvas.paste(Image.fromarray(tile).resize((T - 4, T - 4), Image.LANCZOS), (x0 + 2, 20))
        canvas.paste(Image.fromarray(np.tile(shade(arr), (2, 2, 1))).resize((T - 4, T - 4), Image.LANCZOS), (x0 + 2, 20 + T + 20))
        d.text((x0 + 6, 3), nm + " (2x2 tile, raw)", fill=(230, 230, 230), font=f)
        d.text((x0 + 6, 20 + T + 3), nm + " lit preview", fill=(230, 230, 230), font=f)
    y0 = 2 * T + 60
    d.text((6, y0 - 16), "decals over mid-grey wall / checker", fill=(230, 230, 230), font=f)
    for i, nm in enumerate(["D_Soot_Streak", "D_Water_Stain", "D_Crack", "D_Moss"]):
        im = Image.open(os.path.join(OUT, nm + ".png")).convert("RGBA").resize((T - 4, T - 4), Image.LANCZOS)
        bg = Image.new("RGBA", im.size, (120, 112, 100, 255))
        # lighter patch to see dark decals and dark patch for light ones
        bd = ImageDraw.Draw(bg)
        bd.rectangle([0, 0, im.size[0] // 2, im.size[1]], fill=(150, 142, 128, 255))
        bg.alpha_composite(im)
        canvas.paste(bg.convert("RGB"), (i * T + 2, y0))
        d.text((i * T + 6, y0 + 2), nm, fill=(255, 255, 90), font=f)
    os.makedirs(REN, exist_ok=True)
    canvas.save(os.path.join(REN, "D_textures.png"))


def main():
    os.makedirs(OUT, exist_ok=True)
    maps = []
    for nm, fn in [("T_Ashlar_N", ashlar), ("T_Trim_N", trim), ("T_Slate_N", slate), ("T_Wood_N", wood)]:
        arr = fn()
        seam(arr, nm)
        maps.append((nm, arr))
    for fn in (soot, stain, crack, moss):
        a = fn()
        al = a[..., 3]
        print(fn.__name__, "alpha border max:", int(max(al[0].max(), al[-1].max(), al[:, 0].max(), al[:, -1].max())),
              "alpha mean %.3f" % (al.mean() / 255))
    sheet(maps)


if __name__ == "__main__":
    main()
