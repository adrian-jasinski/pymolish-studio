"""The edit of the promo clip: the PyMOL 3 take, the morph into the pymolish
take, captions, the end card and the sound.

    python docs/media/promo/edit.py <folder> [out.mp4] [clip module]

<folder> holds pymol3/ and pymolish/ (the takes) and, for sound, audio/ with
vo1.mp3 ... vo5.mp3 (plan.VOICE) and music.mp3. Without audio/ the clip is silent.
With a clip module (clip_looks, ...) it is a feature clip instead: one take in
<folder>/<module>/, the captions and the voice of that module, no morph.
Needs Pillow and ffmpeg.
"""

import importlib
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

plan = importlib.import_module(sys.argv[3] if len(sys.argv) > 3 else "plan")
TAKE = "pymolish" if plan.__name__ == "plan" else plan.__name__

W, H = 1920, 1080
DARK = (17, 22, 32)  # the dark of docs/index.html
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
FONT = "/usr/share/fonts/truetype/ubuntu/UbuntuSans[wdth,wght].ttf"
M0, M1 = getattr(plan, "MORPH", (0, 0))
FADE = 20  # frames of the fade into the end card
TOTAL = plan.END + plan.CARD
CAPTION_Y = getattr(plan, "CAPTION_Y", H - 190)  # top edge of the caption bar
HEADLINE = getattr(plan, "HEADLINE", "Is this still open-source PyMOL?  Yes. And no.")


def font(size, weight="Bold"):
    f = ImageFont.truetype(FONT, size)
    f.set_variation_by_name(weight)
    return f


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def take(folder, name, n):
    return Image.open("%s/%s/f%05d.jpg" % (folder, name, n)).convert("RGB")


def geom(folder, name):
    """Center x, center y and height of the 3D scene in the pictures of a take."""
    return [float(x) for x in open("%s/%s/geom.txt" % (folder, name)).read().split()]


def placed(img, scale, ox, oy):
    """The picture scaled by `scale` with its top left corner at (ox, oy)."""
    return img.transform(
        (W, H),
        Image.Transform.AFFINE,
        (1 / scale, 0, -ox / scale, 0, 1 / scale, -oy / scale),
        Image.Resampling.BICUBIC,
        fillcolor=(0, 0, 0),
    )


def morph(a, b, ga, gb, t):
    """Both windows move and scale so that the protein of one lies on the
    protein of the other, while the old window fades into the new one."""
    e = smooth(t)
    cx, cy = ga[0] + (gb[0] - ga[0]) * e, ga[1] + (gb[1] - ga[1]) * e
    k = gb[2] / ga[2]  # size of the scene in b over its size in a
    sa, sb = 1 + (k - 1) * e, 1 / k + (1 - 1 / k) * e
    return Image.blend(
        placed(a, sa, cx - ga[0] * sa, cy - ga[1] * sa),
        placed(b, sb, cx - gb[0] * sb, cy - gb[1] * sb),
        smooth((t - 0.2) / 0.6),
    )


def pill(text):
    """A caption: white text on a dark rounded bar, as an RGBA picture."""
    f = font(44)
    x0, y0, x1, y1 = f.getbbox(text)
    img = Image.new("RGBA", (x1 - x0 + 88, 96), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, img.width - 1, 95), 26, fill=(8, 10, 16, 225))
    d.text((img.width // 2, 46), text, font=f, fill="white", anchor="mm")
    return img


def captions():
    """(first frame, last frame, picture) of every caption."""
    rows = list(plan.CAPTIONS)
    looks = getattr(plan, "LOOKS", [])
    ends = [f for f, _ in looks[1:]] + [plan.END - FADE]
    rows += [(f, end - 8, text) for (f, text), end in zip(looks, ends)]
    return [(a, b, pill(text)) for a, b, text in rows]


def with_caption(img, n, rows):
    for a, b, bar in rows:
        if a <= n <= b:
            alpha = min(1.0, (n - a + 1) / 8, (b - n + 1) / 8)
            faded = bar.copy()
            faded.putalpha(bar.getchannel("A").point(lambda v: int(v * alpha)))
            img.paste(faded, ((W - bar.width) // 2, CAPTION_Y), faded)
    return img


def card():
    img = Image.new("RGB", (W, H), DARK)
    logo = Image.open(os.path.join(REPO, "docs", "img", "logo-dark.png"))
    logo = logo.resize((840, 280), Image.Resampling.LANCZOS)
    img.paste(logo, ((W - 840) // 2, 130), logo)
    d = ImageDraw.Draw(img)
    lines = (
        (500, 64, "Bold", "white", HEADLINE),
        (600, 40, "Regular", (200, 208, 222), "A fork of Open-Source PyMOL with a new window, new looks and new features."),
        (730, 46, "Bold", (122, 176, 255), "github.com/adrian-jasinski/pymolish-studio"),
        (800, 34, "Regular", (200, 208, 222), "Free and open source  ·  Linux, Windows, macOS"),
        (985, 24, "Regular", (130, 140, 158), "pymolish-studio is an independent fork. It is not a Schrödinger product and is not affiliated with or endorsed by Schrödinger, LLC."),
        (1020, 24, "Regular", (130, 140, 158), "PyMOL is a trademark of Schrödinger, LLC."),
    )  # fmt: skip
    for y, size, weight, color, text in lines:
        d.text((W // 2, y), text, font=font(size, weight), fill=color, anchor="mm")
    return img


def frames(folder):
    ga, gb = (geom(folder, "pymol3"), geom(folder, TAKE)) if M1 else (None, None)
    rows, end = captions(), card()
    for n in range(TOTAL):
        if n < M0:
            img = take(folder, "pymol3", n)
        elif n < M1:
            a, b = take(folder, "pymol3", n), take(folder, TAKE, n)
            img = morph(a, b, ga, gb, (n - M0) / (M1 - M0))
        elif n < plan.END:
            img = take(folder, TAKE, n)
        else:
            img = end.copy()
        img = with_caption(img, n, rows)
        if plan.END - FADE <= n < plan.END:
            img = Image.blend(img, end, smooth((n - plan.END + FADE + 1) / FADE))
        if n < 12:  # in from black
            img = Image.blend(Image.new("RGB", (W, H)), img, (n + 1) / 12)
        yield img


def sound(folder):
    """ffmpeg inputs and the filter that mixes the voice lines and the music."""
    seconds = TOTAL / plan.FPS
    inputs, parts = [], []
    for start, name, cut, to, _ in plan.VOICE:
        path = "%s/audio/%s.mp3" % (folder, name)
        if os.path.exists(path):
            inputs += ["-i", path]
            n = len(parts) + 1
            parts.append(
                "[%d:a]atrim=%s:%s,asetpts=PTS-STARTPTS,adelay=%d:all=1[a%d]"
                % (n, cut, to, start * 1000, n)
            )
    path = folder + "/audio/music.mp3"
    if os.path.exists(path):
        inputs += ["-i", path]
        n = len(parts) + 1
        parts.append(
            "[%d:a]atempo=%s,volume=%s,afade=t=in:d=1.5,afade=t=out:st=%.2f:d=3[a%d]"
            % (n, getattr(plan, "MUSIC_TEMPO", 1), getattr(plan, "MUSIC", 0.09), seconds - 3, n)
        )
    if not parts:
        return [], ["-an"]
    mix = "".join("[a%d]" % (i + 1) for i in range(len(parts)))
    mix += "amix=inputs=%d:normalize=0:duration=longest," % len(parts)
    mix += "atrim=0:%.2f,volume=2,alimiter=limit=0.84[out]" % seconds
    return inputs, [
        "-filter_complex", ";".join(parts + [mix]), "-map", "0:v", "-map", "[out]",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
    ]  # fmt: skip


def main(folder, out):
    inputs, audio = sound(folder)
    ffmpeg = subprocess.Popen(
        ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
         "-s", "%dx%d" % (W, H), "-r", str(plan.FPS), "-i", "-", *inputs, *audio,
         "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p",
         "-movflags", "+faststart", out],
        stdin=subprocess.PIPE,
    )  # fmt: skip
    for img in frames(folder):
        ffmpeg.stdin.write(img.tobytes())
    ffmpeg.stdin.close()
    sys.exit(ffmpeg.wait())


if __name__ == "__main__":
    main(sys.argv[1].rstrip("/"), sys.argv[2] if len(sys.argv) > 2 else "promo.mp4")
