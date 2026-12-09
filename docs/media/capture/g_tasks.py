def _scenario():
    """The window in a look (README) and two pages of the Tasks window, with
    a clip of each: clip-look and clip-smiles. The page Prediction is not
    taken: it shows paths of the user's home."""
    import os
    import sys

    B = os.environ["PYMOLISH_CAPTURE"].rstrip("/") + "/"  # holds work/ and out/
    sys.path.insert(0, os.path.join(os.getcwd(), "docs", "media", "capture"))
    import cap
    from cap import cmd, win, app, log, shot, widget_shot, later, QtWidgets, QtCore
    from pmg_qt import file_dialogs

    OUT = B + "out/"
    os.makedirs(B + "work", exist_ok=True)
    os.makedirs(B + "out", exist_ok=True)
    cmd.cd(B + "work")
    cap.LOG = open(OUT + "g.log", "w")
    look = cap.Recorder(OUT + "clip-look", fps=8)
    smiles = cap.Recorder(OUT + "clip-smiles", fps=8)
    st = {}
    tb = lambda: win().action_toolbar
    form = lambda: win()._tasks.form
    dialog = lambda: win()._tasks.dialog
    LIGANDS = (
        "CC(=O)Oc1ccccc1C(=O)O aspirin",
        "CC(C)Cc1ccc(cc1)C(C)C(=O)O ibuprofen",
        "CN1C=NC2=C1C(=O)N(C(=O)N2C)C caffeine",
    )

    def size():
        w = win()
        w.resize(1280, 800)
        w.activateWindow()
        w.raise_()

    def caption(rec, text):
        def f():
            rec.caption = text

        return f

    def get_pdb():
        look.caption = "File > Get PDB…: hemoglobin, entry 4hhb"
        file_dialogs.file_fetch_pdb(win())
        d = [
            t
            for t in app.topLevelWidgets()
            if isinstance(t, QtWidgets.QDialog) and t.isVisible()
        ][0]
        st["dlg"] = d
        cap.PLACE[d] = QtCore.QPoint(440, 240)
        d.findChild(QtWidgets.QLineEdit, "input_code").setText("4hhb")

    def download():
        button = st["dlg"].findChild(QtWidgets.QAbstractButton, "button_ok")
        cap.click(button, rec=look)

    def menu_of(button, rec, text):
        def f():
            rec.caption = text
            rec.cursor = cap.center(button())
            later(0, button().showMenu)

        return f

    def preset_hover(path, rec=None):
        def f():
            m = tb().presets.menu()
            for name in path[:-1]:
                m = cap.action(m, name).menu()
            cap.menu_hover(m, path[-1], rec)

        return f

    def preset_pick(path, rec=None):
        def f():
            m = tb().presets.menu()
            for name in path[:-1]:
                m = cap.action(m, name).menu()
            cap.menu_click(m, path[-1], rec)

        return f

    def pastel():
        view = tb().palettes
        for row in range(view.count()):
            item = view.item(row)
            if item.data(cap.Qt.ItemDataRole.UserRole) == "pastel":
                cap.click(view.viewport(), view.visualItemRect(item).center(), look)

    def c_open():
        look.caption = "C > by chain: every chain takes the next color"
        p = win().object_panel
        rect = p.tree.visualRect(p.tree.indexFromItem(p.items.get("4hhb"), 5))
        look.cursor = cap.gpos(p.tree.viewport(), rect.center())
        later(0, lambda: cap.click(p.tree.viewport(), rect.center()))
        later(1, c_place)

    def c_place():
        # At the right edge of a screen Qt opens a menu to the left. Kept
        # off the screen there is no edge, so the two menus are drawn there.
        st["c"] = m = [
            t
            for t in app.topLevelWidgets()
            if isinstance(t, QtWidgets.QMenu) and t.isVisible()
        ][0]
        at = cap.corner(m) - cap.origin()
        cap.PLACE[m] = QtCore.QPoint(1276 - m.width(), at.y())

    def c_hover():
        m = st["c"]
        a = cap.menu_hover(m, "by chain", look)

        def sub_place():  # its rows are made when it opens: no width before
            cap.PLACE[a.menu()] = cap.PLACE[m] + QtCore.QPoint(
                4 - a.menu().width(), m.actionGeometry(a).top()
            )

        a.menu().aboutToShow.connect(lambda: later(1, sub_place))
        later(1, sub_place)

    def c_pick():
        sub = cap.action(st["c"], "by chain").menu()
        log("by chain", [a.text() for a in sub.actions()])
        row = [a for a in sub.actions() if "elem C" in a.text()][0]
        cap.click(sub, sub.actionGeometry(row).center(), look)

    def night():
        cap.menu_click(tb().background.menu(), "Night", look)

    def still():
        look.stop()
        cmd.orient("4hhb")

    def tasks(row, rec=None):
        def f():
            if rec:
                rec.cursor = cap.center(tb().tasks)
            later(0, tb().tasks.showMenu)
            later(700, lambda: cap.menu_click(tb().tasks.menu(), row, rec))

        return f

    def kinase():
        cmd.delete("all")
        cmd.fetch("1oky", type="cif")

    def structure_shot():
        widget_shot(dialog(), OUT + "tasks-prepare-structure.png")
        dialog().hide()
        cmd.delete("all")
        cap.PLACE[dialog()] = QtCore.QPoint(290, 70)  # inside the window

    def typed(count):
        def f():
            smiles.caption = "One molecule per line: a SMILES, a space, a name"
            box = form().ligandInput
            smiles.cursor = cap.center(box) - QtCore.QPoint(0, 150)
            box.setPlainText("\n".join(LIGANDS[:count]) + "\n")

        return f

    def run_ligands():
        widget_shot(dialog(), OUT + "tasks-prepare-ligands.png")
        # relative to work/: the report shows the folder, and a clip
        # should not show where the scratch folder of this run is
        form().output.setText("pymolish-tasks")
        smiles.caption = "Prepare: 3D structures with hydrogens"
        cap.click(form().prepareLigands, rec=smiles)

    def result():
        log("names", cmd.get_names())
        smiles.caption = "The result: a group with one object per molecule"
        dialog().hide()
        cmd.orient()

    def row(name):
        def f():
            smiles.caption = "Click a row to switch a molecule off or on"
            p = win().object_panel
            rect = p.tree.visualRect(p.tree.indexFromItem(p.items.get(name), 0))
            cap.click(p.tree.viewport(), rect.center(), smiles)
            cmd.orient("enabled", animate=1)

        return f

    def turn():
        cmd.turn("y", 9)

    def stills():
        smiles.stop()
        cmd.disable("caffeine")
        cmd.enable("aspirin")
        cmd.orient("aspirin")

    cap.run(
        [
            (1500, size),
            (800, look.start),
            (800, get_pdb),
            (1800, download),
            (
                4500,
                menu_of(
                    lambda: tb().presets, look, "Presets > cartoon > contour cartoon"
                ),
            ),
            (900, preset_hover(["cartoon"], look)),
            (900, preset_pick(["cartoon", "contour cartoon"], look)),
            (2800, menu_of(lambda: tb().colors, look, "Palette > Pastel")),
            (1200, pastel),
            (2200, c_open),
            (1000, c_hover),
            (1000, c_pick),
            (2600, menu_of(lambda: tb().background, look, "Background > Night")),
            (1200, night),
            (2500, caption(look, "Drag with the left button to turn it")),
        ]
        + [(160, turn)] * 20
        + [
            (1500, still),
            (1500, lambda: shot(OUT + "window-look.png")),
            (500, kinase),
            (3000, tasks("Prepare Structure...")),
            (2500, structure_shot),
            (800, smiles.start),
            (800, caption(smiles, "Tasks > Prepare Ligands…")),
            (300, tasks("Prepare Ligands...", smiles)),
            (2700, typed(1)),
            (1100, typed(2)),
            (1100, typed(3)),
            (2000, run_ligands),
            (9000, result),
            (3000, row("aspirin")),
            (1200, row("ibuprofen")),
            (3000, row("ibuprofen")),
            (1200, row("caffeine")),
            (2500, stills),
            (1500, lambda: shot(OUT + "tasks-ligands-result.png")),
        ],
        cap.quit_,
    )


_scenario()
