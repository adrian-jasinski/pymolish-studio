"""Clip "objects": a molecule from SMILES, a new name, the filter, groups
and a group inside a group, all in the Objects panel.

Seven small molecules. They are built at the origin; the script lays six
of them out in two rows with the place at the origin left free, where the
seventh then appears, and turns each one about itself (each()).
"""

END = 800
CARD = 105
HEADLINE = "Keep a hundred objects in order."
CAFFEINE = "CN1C=NC2=C1C(=O)N(C(=O)N2C)C"
MOLECULES = {
    "aspirin": "CC(=O)OC1=CC=CC=C1C(=O)O",
    "ibuprofen": "CC(C)CC1=CC=C(C=C1)C(C)C(=O)O",
    "paracetamol": "CC(=O)NC1=CC=C(O)C=C1",
    "dopamine": "NCCC1=CC(O)=C(O)C=C1",
    "serotonin": "NCCC1=CNC2=CC=C(O)C=C12",
    "nicotine": "CN1CCCC1C1=CN=CC=C1",
}
# frames
SMILES, RENAME, FILTER, GROUP, SUB, HIDE = 50, 190, 300, 400, 560, 690

CAPTIONS = [
    (SMILES - 20, RENAME - 22, "Build  ›  From SMILES…: a 3D molecule from a line of text"),
    (RENAME - 14, FILTER - 22, "A  ›  rename object: type the new name on the row"),
    (FILTER - 14, GROUP - 22, "Filter by name"),
    (GROUP - 14, SUB - 22, "A  ›  group  ›  new, then drag rows in with the right button"),
    (SUB - 14, HIDE - 22, "A group inside a group"),
    (HIDE - 14, END - 28, "One click on a group hides or shows everything in it"),
]  # fmt: skip
VOICE = []


def load(t):
    cmd = t.cmd
    places = [(-15, 11), (-5, 11), (5, 11), (15, 11), (-10, 0), (10, 0)]
    for (name, smiles), (x, y) in zip(MOLECULES.items(), places):
        cmd.load_smiles(smiles, name)
        cmd.translate([x, y, 0], name, camera=0)
    cmd.set_view((1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, -62, 0, 5.5, 0, 40, 84, -20))
    cmd.set("auto_zoom", 0)  # the view stays when the new molecule comes


def each(t, n):
    """Every molecule turns about itself."""
    cmd = t.cmd
    for name in cmd.get_object_list():
        cmd.rotate("y", 1.5, name, camera=0, origin=cmd.centerofmass(name))


def events(t):
    cap, Q, QtCore, QtWidgets, QTest = t.cap, t.QtCore.Qt, t.QtCore, t.QtWidgets, t.QTest
    panel = lambda: t.win().object_panel
    rows = lambda: panel().tree.viewport()

    def row(name, column=0):
        def pos():
            tree = panel().tree
            r = tree.visualRect(tree.indexFromItem(panel().items[name], column))
            return QtCore.QPoint(r.left() + 36, r.center().y()) if column == 0 else r.center()

        return pos

    def dialog():
        return [
            w
            for w in QtWidgets.QApplication.topLevelWidgets()
            if isinstance(w, QtWidgets.QInputDialog) and w.isVisible()
        ][0]

    keep = {}  # PySide drops the children of a wrapper that is let go

    def ok():
        keep["dialog"] = dialog()
        keep["box"] = keep["dialog"].findChild(QtWidgets.QDialogButtonBox)
        return keep["box"].button(QtWidgets.QDialogButtonBox.StandardButton.Ok)

    def editor():
        return rows().findChild(QtWidgets.QLineEdit)

    def on_menu(do, row):
        return lambda: do(t.popup(row), row, t)

    drag = lambda f, name, group: t.drag(
        f, rows, row(name), row(group), Q.MouseButton.RightButton, 14
    )
    build = t.bar(SMILES + 26, "Build", ["From SMILES..."])
    click = build[SMILES + 26]
    # the field starts with the clipboard text: emptied before a picture is taken
    build[SMILES + 26] = lambda: (click(), t.later(0, lambda: dialog().setTextValue("")))
    steps = {
        **build,
        SMILES + 50: lambda: dialog().setTextValue(CAFFEINE),
        **t.click(SMILES + 84, ok),
        # the new object mol01 gets a name
        **t.click(RENAME, rows, row("mol01", 1), block=True),
        RENAME + 14: on_menu(cap.menu_hover, "rename object"),
        RENAME + 26: on_menu(cap.menu_click, "rename object"),
        **t.typing(RENAME + 40, editor, "caffeine", 3),
        RENAME + 70: lambda: QTest.keyClick(editor(), Q.Key.Key_Return),
        # the filter
        **t.click(FILTER, lambda: panel().filter),
        **t.typing(FILTER + 10, lambda: panel().filter, "ine", 6),
        FILTER + 62: lambda: QTest.keyClick(panel().filter, Q.Key.Key_Backspace),
        FILTER + 66: lambda: QTest.keyClick(panel().filter, Q.Key.Key_Backspace),
        FILTER + 70: lambda: QTest.keyClick(panel().filter, Q.Key.Key_Backspace),
        # a group, and rows dragged into it
        **t.click(GROUP, rows, row("aspirin", 1), block=True),
        GROUP + 14: on_menu(cap.menu_hover, "group"),
        GROUP + 28: on_menu(cap.menu_click, "new"),
        **drag(GROUP + 62, "ibuprofen", "group01"),
        **drag(GROUP + 100, "paracetamol", "group01"),
        # a second group goes into the first
        **t.click(SUB, rows, row("dopamine", 1), block=True),
        SUB + 14: on_menu(cap.menu_hover, "group"),
        SUB + 28: on_menu(cap.menu_click, "new"),
        **drag(SUB + 58, "serotonin", "group02"),
        **drag(SUB + 94, "group02", "group01"),
        **t.click(HIDE, rows, row("group01")),
        **t.click(HIDE + 50, rows, row("group01")),
    }
    return steps
