def _scenario():
    """The window in a look (README), and two pages of the Tasks window.
    The page Prediction is not taken: it shows paths of the user's home."""
    import os
    import sys

    B = os.environ["PYMOLISH_CAPTURE"].rstrip("/") + "/"  # holds work/ and out/
    sys.path.insert(0, os.path.join(os.getcwd(), "docs", "media", "capture"))
    import cap
    from cap import cmd, win, shot, widget_shot, later
    from pymol import util

    OUT = B + "out/"
    os.makedirs(B + "work", exist_ok=True)
    os.makedirs(B + "out", exist_ok=True)
    cmd.cd(B + "work")
    cap.LOG = open(OUT + "g.log", "w")
    tb = lambda: win().action_toolbar
    form = lambda: win()._tasks.form
    LIGANDS = (
        "CC(=O)Oc1ccccc1C(=O)O aspirin\n"
        "CC(C)Cc1ccc(cc1)C(C)C(=O)O ibuprofen\n"
        "CN1C=NC2=C1C(=O)N(C(=O)N2C)C caffeine\n"
    )

    def size():
        w = win()
        w.resize(1280, 800)
        w.activateWindow()
        w.raise_()
        cmd.fetch("4hhb", type="cif")

    def presets():
        later(0, tb().presets.showMenu)

    def presets_cartoon():
        cap.menu_hover(tb().presets.menu(), "cartoon")

    def contour():
        cartoon = cap.action(tb().presets.menu(), "cartoon").menu()
        cap.menu_click(cartoon, "contour cartoon")

    def colors():
        cap.dress()
        # the call of the row C > by chain > by chain (elem C) of 4hhb
        util.color_chains("(4hhb and elem C)", _self=cmd)
        cmd.orient("4hhb")

    def menu_shot():
        shot(OUT + "window-presets.png")
        tb().presets.menu().close()

    def tasks(row):
        def f():
            later(0, tb().tasks.showMenu)
            later(600, lambda: cap.menu_click(tb().tasks.menu(), row))

        return f

    def kinase():
        cmd.delete("all")
        cmd.fetch("1oky", type="cif")

    def ligands():
        form().ligandInput.setPlainText(LIGANDS)

    def run_ligands():
        widget_shot(win()._tasks.dialog, OUT + "tasks-prepare-ligands.png")
        cmd.delete("all")
        form().output.setText(B + "work/tasks")
        cap.click(form().prepareLigands)

    def result():
        cap.log("names", cmd.get_names())
        win()._tasks.dialog.hide()
        cmd.enable("ligands")
        cmd.orient()

    cap.run(
        [
            (1500, size),
            (4000, presets),
            (700, presets_cartoon),
            (700, contour),
            (1500, colors),
            (2500, lambda: shot(OUT + "window-look.png")),
            (300, presets),
            (700, presets_cartoon),
            (900, menu_shot),
            (500, kinase),
            (3000, tasks("Prepare Structure...")),
            (
                2500,
                lambda: widget_shot(
                    win()._tasks.dialog, OUT + "tasks-prepare-structure.png"
                ),
            ),
            (300, tasks("Prepare Ligands...")),
            (1500, ligands),
            (800, run_ligands),
            (15000, result),
            (1500, lambda: shot(OUT + "tasks-ligands-result.png")),
        ],
        cap.quit_,
    )


_scenario()
