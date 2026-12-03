"""Timing of the promo clip, shared by the two takes and the edit.

Frames at 30 per second. The protein turns by STEP degrees per frame in
both programs, from the same view, so frame n shows the same pose in both.
"""

FPS = 30
STEP = 0.8
WINDOW = (1280, 720)  # at 150 %: 1920 x 1080 pixels
# hemoglobin 4hhb after orient, moved closer; the same in both programs
VIEW = (
    0.98539, -0.06928, -0.1556,
    -0.14836, 0.09973, -0.98389,
    0.08368, 0.9926, 0.088,
    0.0, 0.0, -198.0,
    10.2136, 13.26623, 39.884,
    150.25, 245.75, -20.0,
)  # fmt: skip

MORPH = (195, 255)  # PyMOL 3 becomes pymolish; both takes cover these frames
END = 1260  # end of the pymolish take
CARD = 165  # frames of the end card

# (frame at which the look is on, caption: the rows that set it)
LOOKS = [
    (423, "Presets  ›  cartoon  ›  pretty"),
    (504, "Palette  ›  pastel, colored by chain"),
    (618, "Presets  ›  surface  ›  candy glass"),
    (738, "Palette  ›  neon     Presets  ›  light  ›  glow"),
    (810, "Presets  ›  cartoon  ›  spring"),
    (900, "Presets  ›  theme  ›  clay     surface  ›  clay"),
    (990, "Presets  ›  atoms and bonds  ›  illustrated atoms"),
    (1080, "Presets  ›  light  ›  comic"),
    (1170, "Presets  ›  theme  ›  night     light  ›  glow"),
]

# (first frame, last frame, caption) of the other captions
CAPTIONS = [
    (10, MORPH[0] - 10, "This is open-source PyMOL 3."),
    (MORPH[0] + 5, MORPH[1] + 10, "Same engine underneath…"),
    (MORPH[1] + 20, LOOKS[0][0] - 55, "…in a new window. This is pymolish-studio."),
]

# (second at which the line starts, file in the audio folder, text)
VOICE = [
    (0.4, "vo1", "This is PyMOL. Open source, and a workhorse of structural biology for more than twenty years."),
    (6.9, "vo2", "Same engine underneath. A completely new window. This is pymolish studio."),
    (12.7, "vo3", "One click on Presets restyles the whole structure. Pick a palette. Turn the surface into glass. Add a neon glow."),
    (28.6, "vo4", "Soft clay. Illustrated atoms. Comic outlines. All of it live, in the viewport."),
    (42.3, "vo5", "Is this still open-source PyMOL? Yes, and no. pymolish studio. Free, open source, on GitHub."),
]  # fmt: skip
