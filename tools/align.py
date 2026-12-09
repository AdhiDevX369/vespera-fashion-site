# Find where the inner image sits inside the outer one: returns rect (x, y, w, h) in outer pixels.
import sys, numpy as np
from PIL import Image
outer, inner = sys.argv[1], sys.argv[2]
O = Image.open(outer).convert("L"); I = Image.open(inner).convert("L")
W, H = O.size; f = 4
o = np.asarray(O.resize((W // f, H // f), Image.BILINEAR), dtype=np.float32)
best = (-2, None)
for s in np.arange(0.27, 0.42, 0.004):
    w, h = round(W * s / f), round(H * s / f)
    t = np.asarray(I.resize((w, h), Image.BILINEAR), dtype=np.float32)
    t = t[h//8:-h//8, w//8:-w//8]  # interior only, edges may be repainted
    tz = (t - t.mean()) / (t.std() + 1e-6)
    cx, cy = (W // f - w) // 2, (H // f - h) // 2
    for dy in range(-25, 26):
        for dx in range(-35, 36):
            x, y = cx + dx + w//8, cy + dy + h//8
            p = o[y:y+t.shape[0], x:x+t.shape[1]]
            if p.shape != t.shape: continue
            c = float((tz * (p - p.mean())).mean() / (p.std() + 1e-6))
            if c > best[0]: best = (c, (cx+dx, cy+dy, w, h, s))
c, (x, y, w, h, s) = best
print(f"corr={c:.3f} rect={x*f},{y*f},{w*f},{h*f} scale={s:.3f}")
