"""Clip "looks": the palettes, cartoon styles, lights, the floor and the glow.

The protein is Dps (1dps), twelve chains, each chain an object of its own:
a palette gives every object its color.
"""

END = 990  # frames of the take, at 30 per second
CARD = 105  # frames of the end card
STEP = 0.6  # degrees the view turns per frame
HEADLINE = "One protein, many looks."
PRESETS = "Presets  ›  "
PALETTES = ["vivid", "deep", "pastel", "soft", "colorblind", "nord", "dracula",
            "catppuccin", "chimerax", "halo", "neon"]  # fmt: skip
P0, GAP = 78, 18  # the first arrow key and the frames between two
P1 = P0 + GAP * len(PALETTES)

# (frame at which the look is on, caption, the rows of Presets that set it)
STEPS = [
    (P1 + 60, "cartoon  ›  wire", [("cartoon", "wire")]),
    (P1 + 120, "cartoon  ›  spring", [("cartoon", "spring")]),
    (P1 + 180, "cartoon  ›  cylinders", [("cartoon", "cylinders")]),
    (P1 + 240, "cartoon  ›  contour cartoon", [("cartoon", "contour cartoon")]),
    (P1 + 300, "light  ›  sketch", [("cartoon", "pretty"), ("light", "sketch")]),
    (P1 + 360, "light  ›  comic", [("light", "comic")]),
    (P1 + 420, "light  ›  studio", [("light", "studio")]),
    (P1 + 480, "floor  ›  floor     light  ›  top light", [("floor", "floor"), ("light", "top light")]),
    (P1 + 570, "light  ›  glow", [("floor", "no floor"), ("light", "standard light"), ("light", "glow")]),
]  # fmt: skip

CAPTIONS = (
    [(8, P0 - 30, "Twelve chains, twelve objects.")]
    + [(P0 - 22, P1 + 4, "Palette: the arrow keys step through the palettes")]
    + [
        (f, g - 8, PRESETS + text)
        for (f, text, _), g in zip(STEPS, [f for f, _, _ in STEPS[1:]] + [END - 20])
    ]
)
VOICE = []


def load(t):
    cmd = t.cmd
    cmd.fetch("1dps", type="cif")
    cmd.remove("solvent or inorganic")
    cmd.extract_chain("1dps", group="dps")
    cmd.delete("1dps")
    cmd.orient()
    cmd.zoom("all", 9)


def events(t):
    Key = t.QtCore.Qt.Key
    tb = t.tb
    presets, palette, view = (lambda: tb().presets), (lambda: tb().colors), (lambda: tb().palettes)

    def looks(rows):
        return lambda: [t.pick(presets, *row) for row in rows]

    steps = {
        P0 - 36: t.aim(palette),
        P0 - 24: lambda: t.later(0, palette().showMenu),
        P1 + 6: lambda: t.QTest.keyClick(view(), Key.Key_Return),
    }
    for i in range(len(PALETTES)):
        steps[P0 + GAP * i] = lambda: t.QTest.keyClick(view(), Key.Key_Down)
    steps.update(t.menu(STEPS[0][0], presets, STEPS[0][2][0]))  # the first: clicked
    for f, _, rows in STEPS[1:]:
        steps[f] = looks(rows)
    return steps
