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
CARD = 280  # frames of the end card: as long as the last voice line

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

# The voice: (second at which it starts, file in the audio folder, cut from,
# cut to, text). Lines 3 and 4 are one take each, cut between the sentences
# so that each sentence comes with its look.
VOICE = [
    (0.3, "vo1", 0, 99, "This is PyMOL. Open source, and a workhorse of structural biology for more than twenty years."),
    (6.9, "vo2", 0, 99, "Same engine underneath. A completely new window. This is PyMOL-ish Studio."),
    (13.1, "vo3", 0, 3.45, "One click on Presets restyles the whole structure."),
    (16.5, "vo3", 3.45, 4.76, "Pick a palette."),
    (20.2, "vo3", 4.76, 6.92, "Turn the surface into glass."),
    (24.4, "vo3", 6.92, 99, "Add a neon glow."),
    (30.1, "vo4", 0, 1.24, "Soft clay."),
    (33.1, "vo4", 1.24, 2.94, "Illustrated atoms."),
    (36.1, "vo4", 2.94, 4.36, "Comic outlines."),
    (39.2, "vo4", 4.36, 99, "All of it live, in the viewport."),
    (42.0, "vo5", 0, 99, "Is this still open-source PyMOL? Yes, and no. PyMOL-ish Studio. Free, open source, on GitHub."),
]  # fmt: skip
MUSIC = 0.09  # volume of music.mp3: about 15 dB under the voice
MUSIC_TEMPO = 0.974  # the track of 50 s, slowed to the length of the clip
