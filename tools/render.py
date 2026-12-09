# Render the nested-frame flight into one mp4 per leg.
#   python render.py desktop|mobile <outdir>
# Leg k zooms from the whole of layer k into the rect where layer k+1 sits, so the
# last frame of leg k is pixel-identical to the first frame of leg k+1.
import sys, math, subprocess
import numpy as np
from PIL import Image, ImageFilter

MODE, OUT = sys.argv[1], sys.argv[2]
OW, OH = (1920, 1080) if MODE == "desktop" else (720, 1280)
FPS = 30
SRC = [Image.open(f"src/l{i}.png").convert("RGB") for i in range(1, 6)]
W, H = SRC[0].size
_c = (904 + 454, 508 + 256); _h = 512.0; _w = _h * 2720 / 1530
RECT = (_c[0] - _w / 2, _c[1] - _h / 2, _w, _h)   # measured by align.py, snapped to the image aspect
# leg: (seconds, model x as a fraction of width, desktop drift, mobile drift)
LEGS = [(6.0, 0.27), (6.0, 0.77), (5.5, 0.21), (8.3, 0.76), (4.6, 0.50)]
GOP, CRF = (8, 19) if MODE == "desktop" else (4, 23)

def feather_mask(w, h, f):
    m = np.ones((h, w), np.float32)
    r = np.clip(np.minimum.reduce([np.arange(w)[None, :] + 0.5, (w - np.arange(w))[None, :] - 0.5]) / f, 0, 1)
    c = np.clip(np.minimum(np.arange(h)[:, None] + 0.5, (h - np.arange(h))[:, None] - 0.5) / f, 0, 1)
    m = (r * c)
    m = m * m * (3 - 2 * m)
    return Image.fromarray((m * 255).astype(np.uint8))

def ease(t):  # gentle in/out on the drift only
    return math.sin(math.pi * t)

def view(k, t):
    """Camera rect (x, y, w, h) in layer-k pixels at leg progress t."""
    rx, ry, rw, rh = RECT
    vh_aspect = OH / OW
    last = k == len(SRC) - 1
    if last:
        s = 1 - 0.2 * (1 - (1 - t) ** 2)       # slow settle, never a hard stop
        fx, fy = W * 0.5, H * 0.56
    else:
        s = (rh / H) ** t                         # constant-rate zoom
        fx = W / 2 + (rx + rw / 2 - W / 2) / (1 - rh / H)
        fy = H / 2 + (ry + rh / 2 - H / 2) / (1 - rh / H)
    if MODE == "desktop":
        w, h = W * s, H * s
        cx = fx + (W / 2 - fx) * s
        cy = fy + (H / 2 - fy) * s
        cx += (LEGS[k][1] - 0.5) * W * 0.05 * ease(t) * (0 if last else 1)
    else:
        h = H * s; w = h / vh_aspect
        cy = fy + (H / 2 - fy) * s
        model = LEGS[k][1] * W
        if k == 0:   # the phone opens on the model, then turns to the window
            a = t * t * (3 - 2 * t)
            base = W / 2 + (rx + rw / 2 - W / 2) * (1 - s) / (1 - rh / H)
            cx = model * (1 - a) + base * a
        elif last:
            cx = model
        else:
            base = W / 2 + (rx + rw / 2 - W / 2) * (1 - s) / (1 - rh / H)
            cx = base + (model - base) * 0.92 * ease(t)
    x = min(max(cx - w / 2, 0), W - w)
    y = min(max(cy - h / 2, 0), H - h)
    return x, y, w, h

def frame(k, t):
    x, y, w, h = view(k, t)
    out = SRC[k].resize((OW, OH), Image.LANCZOS, box=(x, y, x + w, y + h))
    # draw every deeper layer that is still big enough to see
    px, py, pw, ph = x, y, w, h       # current view in layer-j coords
    j = k
    while j + 1 < len(SRC):
        rx, ry, rw, rh = RECT
        sx = (rx - px) / pw * OW; sy = (ry - py) / ph * OH
        sw = rw / pw * OW; sh = rh / ph * OH
        if sw < 6: break
        X0, Y0 = max(math.ceil(sx - 1e-6), 0), max(math.ceil(sy - 1e-6), 0)
        X1, Y1 = min(math.floor(sx + sw + 1e-6), OW), min(math.floor(sy + sh + 1e-6), OH)
        iw, ih = X1 - X0, Y1 - Y0
        if iw > 0 and ih > 0:
            # source box in layer j+1 that maps onto the integer screen box
            bx0 = max((X0 - sx) / sw * W, 0); by0 = max((Y0 - sy) / sh * H, 0)
            bx1 = min((X1 - sx) / sw * W, W); by1 = min((Y1 - sy) / sh * H, H)
            inner = SRC[j + 1].resize((iw, ih), Image.LANCZOS, box=(bx0, by0, bx1, by1))
            # feather measured from the TRUE rect edges, fading to a hard edge as the rect fills the screen
            cover = min(sw / OW, sh / OH)
            f = sw * 0.012 * min(1.0, max(0.0, (1 - cover) / 0.15))
            if f < 0.5:
                out.paste(inner, (X0, Y0))
            else:
                xs = np.arange(X0, X1) + 0.5; ys = np.arange(Y0, Y1) + 0.5
                ax = np.clip(np.minimum(xs - sx, sx + sw - xs) / f, 0, 1)
                ay = np.clip(np.minimum(ys - sy, sy + sh - ys) / f, 0, 1)
                m = ay[:, None] * ax[None, :]
                m = m * m * (3 - 2 * m)
                out.paste(inner, (X0, Y0), Image.fromarray((m * 255).astype(np.uint8)))
        if sw > OW * 40: break
        # the next layer's view, expressed in layer j+1 coords
        px = (px - rx) / rw * W; py = (py - ry) / rh * H
        pw = pw / rw * W; ph = ph / rh * H
        j += 1
    return out

for k, (secs, _) in enumerate(LEGS):
    n = round(secs * FPS)
    path = f"{OUT}/leg{k+1}{'' if MODE == 'desktop' else '-m'}.mp4"
    ff = subprocess.Popen(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{OW}x{OH}", "-r", str(FPS), "-i", "-", "-an", "-vf", "format=yuv420p", "-c:v", "libx264",
        "-profile:v", "high", "-preset", "slow", "-crf", str(CRF), "-g", str(GOP), "-keyint_min", str(GOP),
        "-sc_threshold", "0", "-movflags", "+faststart", path], stdin=subprocess.PIPE)
    for i in range(n):
        ff.stdin.write(frame(k, i / (n - 1)).tobytes())
    ff.stdin.close(); ff.wait()
    print(path, n, "frames", flush=True)
