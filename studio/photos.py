"""Turns the renders into web images: python photos.py renders ../docs/img"""
import sys, os
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
src, out = sys.argv[1:3]
os.makedirs(out, exist_ok=True)

def save(f):
    im = Image.open(f"{src}/{f}").convert("RGB")
    n = f[:-4]
    for w in ((2000, 1000) if im.width > im.height else (1400, 1000)):
        r = im if im.width == w else im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
        r.save(f"{out}/{n}-{2000 if w > 1000 else 1000}.webp", quality=84, method=6)

with ThreadPoolExecutor(4) as ex:
    done = list(ex.map(save, [f for f in sorted(os.listdir(src)) if f.endswith(".png")]))
print(len(done), "photos")
