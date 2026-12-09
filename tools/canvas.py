# Place an inner image at the centre of a flat grey 16:9 canvas at 1/K scale, for outpainting.
import sys
from PIL import Image
inner, out, K = sys.argv[1], sys.argv[2], float(sys.argv[3])
im = Image.open(inner).convert("RGB"); W, H = im.size
c = Image.new("RGB", (W, H), (128, 128, 128))
w, h = round(W / K), round(H / K)
c.paste(im.resize((w, h), Image.LANCZOS), ((W - w) // 2, (H - h) // 2))
c.save(out)
