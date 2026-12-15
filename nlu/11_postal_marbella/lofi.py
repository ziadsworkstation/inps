# Lo-fi pass: softens, adds coarse mono + chroma grain and JPEG artefacts, keeps final file at q100.
import sys, io, numpy as np
from PIL import Image, ImageFilter
src, out = sys.argv[1], sys.argv[2]
rng = np.random.default_rng(3)
im = Image.open(src).convert('RGB'); W, H = im.size
im = im.resize((W // 3, H // 3), Image.BILINEAR).resize((W, H), Image.BILINEAR)      # lose detail
a = np.array(im).astype(np.float32)
g = rng.normal(0, 1, (H // 2, W // 2, 1)).astype(np.float32)                           # coarse grain (2 px)
g = np.array(Image.fromarray(((g[..., 0] * 40) + 128).clip(0, 255).astype(np.uint8)).resize((W, H), Image.NEAREST)).astype(np.float32)[..., None] - 128
c = rng.normal(0, 7, (H, W, 3)).astype(np.float32)                                     # chroma noise
a = (a + g * 0.55 + c).clip(0, 255).astype(np.uint8)
buf = io.BytesIO(); Image.fromarray(a).save(buf, 'JPEG', quality=38); buf.seek(0)      # compression artefacts
Image.open(buf).filter(ImageFilter.GaussianBlur(0.6)).save(out, quality=100, subsampling=0)
