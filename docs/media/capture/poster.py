# poster.py <frames folder> <out.jpg> [width]: the frame at 60 % of a clip
# with a play mark, as the picture a guide shows for the clip.
import os
import sys

from PIL import Image, ImageDraw

folder, out = sys.argv[1], sys.argv[2]
width = int(sys.argv[3]) if len(sys.argv) > 3 else 1280
frames = sorted(f for f in os.listdir(folder) if f.endswith(".jpg"))
im = Image.open(os.path.join(folder, frames[len(frames) * 6 // 10])).convert("RGB")
im = im.resize((width, round(im.height * width / im.width)), Image.Resampling.LANCZOS)
mark = Image.new("RGBA", im.size)
draw = ImageDraw.Draw(mark)
x, y, r = im.width // 2, im.height // 2, 62
draw.ellipse(
    (x - r, y - r, x + r, y + r), fill=(0, 0, 0, 150), outline="white", width=4
)
draw.polygon([(x - 20, y - 32), (x - 20, y + 32), (x + 34, y)], fill="white")
Image.alpha_composite(im.convert("RGBA"), mark).convert("RGB").save(out, quality=85)
print(out, im.size, os.path.getsize(out))
