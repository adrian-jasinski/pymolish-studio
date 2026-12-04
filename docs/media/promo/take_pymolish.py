# The "after" take of the promo clip: the pymolish window with the same
# protein in the same pose, then the looks of plan.LOOKS, one picture per
# frame. The first three looks are clicked in the real menus; the others
# trigger the same menu rows without showing the menu (the light menu is
# longer than the window). Run from the top folder:
#   PROMO=<folder> XDG_CONFIG_HOME=<folder>/cfg pymolish -qk $PWD/docs/media/promo/take_pymolish.py
def _take():
    import os
    import sys
    import traceback

    here = os.path.join(os.getcwd(), "docs", "media")
    sys.path[:0] = [os.path.join(here, "capture"), os.path.join(here, "promo")]
    import cap
    import plan
    from cap import QtCore, cmd, later, win
    from pymol import util

    out = os.environ["PROMO"].rstrip("/") + "/pymolish/"
    os.makedirs(out, exist_ok=True)
    cmd.cd(out)
    cap.LOG = open(out + "log.txt", "w")
    cmd.fetch("4hhb", type="cif")
    tb = lambda: win().action_toolbar
    presets = lambda: tb().presets
    palette = lambda: tb().colors
    THEME = "theme (colors and background)"

    class rec:  # where the pointer is going; the drawn one follows it
        cursor = None

    def aim(button):
        return lambda: setattr(rec, "cursor", cap.center(button()))

    def submenu(path):
        m = presets().menu()
        for name in path:
            m = cap.action(m, name).menu()
        return m

    def clicks(f, path):
        """Open Presets and go down `path`; the row is clicked at f."""
        steps = {f - 48: aim(presets), f - 36: lambda: later(0, presets().showMenu)}
        for i in range(len(path)):
            g = f - 12 * (len(path) - i)
            steps[g] = lambda i=i: cap.menu_hover(submenu(path[:i]), path[i], rec)
        steps[f] = lambda: cap.menu_click(submenu(path[:-1]), path[-1], rec)
        return steps

    def pick(*path):
        """The same row, without showing the menu."""
        tb()._fill_presets()
        cap.action(submenu(path[:-1]), path[-1]).trigger()

    def palette_row(name):
        view = tb().palettes
        role = QtCore.Qt.ItemDataRole.UserRole
        item = [view.item(i) for i in range(view.count())]
        item = [i for i in item if i.data(role) == name][0]
        return view, view.visualItemRect(item).center()

    def palette_click():
        view, pos = palette_row("pastel")
        cap.click(view.viewport(), pos, rec)
        cmd.do("util.cbc")

    def looks(*rows, palette=None):
        def f():
            if palette:  # a palette colors objects; the chains are a second step
                tb()._set_palette(palette)
                util.cbc(_self=cmd)
            for row in rows:
                pick(*row)

        return f

    L = [f for f, _ in plan.LOOKS]
    events = {
        **clicks(L[0], ("cartoon", "pretty")),
        L[1] - 39: aim(palette),
        L[1] - 27: lambda: later(0, palette().showMenu),
        L[1] - 12: lambda: cap.hover(palette_row("pastel")[0].viewport(), palette_row("pastel")[1], rec),
        L[1]: palette_click,
        **clicks(L[2], ("surface", "candy glass")),
        L[3]: looks(("surface", "candy glass"), ("light", "glow"), palette="neon"),
        L[4]: looks(("cartoon", "spring")),
        L[5]: looks(("light", "no glow"), (THEME, "clay"), ("surface", "clay")),
        L[6]: looks(("atoms and bonds", "illustrated atoms"), palette="pastel"),
        L[7]: looks(("cartoon", "pretty"), ("light", "comic")),
        L[8]: looks(("light", "standard light"), (THEME, "night"), ("cartoon", "pretty"), ("light", "glow")),
    }  # fmt: skip
    st = {"n": plan.MORPH[0], "at": None}

    def tick():
        try:
            if st["n"] in events:
                events[st["n"]]()
        except Exception:
            cap.log("FAILED at frame", st["n"], traceback.format_exc())
        QtCore.QTimer.singleShot(40, grab)

    def grab():
        if rec.cursor is not None:  # the pointer glides to its target
            at = st["at"] or QtCore.QPointF(win().mapToGlobal(win().rect().center()))
            st["at"] = at + (QtCore.QPointF(rec.cursor) - at) * 0.4
        cap.composite(st["at"] and st["at"].toPoint()).save(
            out + "f%05d.jpg" % st["n"], "JPG", 95
        )
        cmd.turn("y", plan.STEP)
        st["n"] += 1
        QtCore.QTimer.singleShot(0, tick if st["n"] < plan.END else cap.quit_)

    def start():
        gl = win().pymolwidget
        d = gl.devicePixelRatioF()
        top = gl.mapTo(win(), QtCore.QPoint(0, 0))
        with open(out + "geom.txt", "w") as f:  # center x, center y, height
            f.write(
                "%f %f %f"
                % (
                    (top.x() + gl.width() / 2) * d,
                    (top.y() + gl.height() / 2) * d,
                    gl.height() * d,
                )
            )
        cmd.set_view(plan.VIEW)
        cmd.turn("y", plan.STEP * plan.MORPH[0])
        QtCore.QTimer.singleShot(500, tick)

    def size():
        win().resize(*plan.WINDOW)
        win().activateWindow()
        win().raise_()

    QtCore.QTimer.singleShot(1500, size)
    QtCore.QTimer.singleShot(3500, start)


_take()
