# The take of one feature clip: the pymolish window, one picture per frame,
# with the steps of the clip module named in CLIP. Run from the top folder:
#   CLIP=clip_looks PROMO=<folder> XDG_CONFIG_HOME=<folder>/cfg \
#     python docs/media/promo/hidden.py -qk $PWD/docs/media/promo/clip.py
# (or with pymolish instead of "python hidden.py": the window is then on
# the screen and takes the keyboard). The pictures go to <folder>/<CLIP>/.
def _take():
    import importlib
    import os
    import sys
    import time
    import traceback

    here = os.path.join(os.getcwd(), "docs", "media")
    sys.path[:0] = [os.path.join(here, "capture"), os.path.join(here, "promo")]
    import cap
    from cap import QtCore, QtWidgets, QTest, cmd, later, win

    Q = QtCore.Qt
    clip = importlib.import_module(os.environ["CLIP"])
    out = "%s/%s/" % (os.environ["PROMO"].rstrip("/"), clip.__name__)
    os.makedirs(out, exist_ok=True)
    cmd.cd(out)
    cap.LOG = open(out + "log.txt", "w")
    window = getattr(clip, "WINDOW", (1280, 720))

    class t:  # what a clip module works with
        cursor = None  # where the pointer is going; the drawn one follows it
        step = getattr(clip, "STEP", 0.0)  # degrees the view turns per frame
        tb = staticmethod(lambda: win().action_toolbar)
        button = staticmethod(cap.find_button)

        @staticmethod
        def aim(widget, pos=None):
            """The pointer goes to a widget (given as a function)."""
            return lambda: setattr(t, "cursor", cap.center(widget(), pos and pos()))

        @staticmethod
        def click(f, widget, pos=None, button=Q.MouseButton.LeftButton, block=False):
            """Steps: the pointer goes there, then clicks at frame f. `block`
            for a click that opens a menu or a dialog and waits for it."""

            def press():
                go = lambda: cap.click(widget(), pos and pos(), t, button)
                later(0, go) if block else go()

            return {f - 12: t.aim(widget, pos), f: press}

        @staticmethod
        def menu(f, button, path, gap=12):
            """Steps: open the menu of a toolbar button and go down `path`;
            the last row is clicked at frame f."""

            def sub(rows):
                m = button().menu()
                for name in rows:
                    m = cap.action(m, name).menu()
                return m

            steps = {
                f - gap * (len(path) + 2): t.aim(button),
                f - gap * (len(path) + 1): lambda: later(0, button().showMenu),
            }
            for i in range(len(path)):
                steps[f - gap * (len(path) - i)] = lambda i=i: cap.menu_hover(
                    sub(path[:i]), path[i], t
                )
            steps[f] = lambda: cap.menu_click(sub(path[:-1]), path[-1], t)
            return steps

        @staticmethod
        def bar(f, name, path, gap=12):
            """Steps: open a menu of the menu bar and go down `path`; the
            last row is clicked at frame f. `block` as for click."""
            bar = lambda: win().menuBar()
            act = lambda: [a for a in bar().actions() if a.text().replace("&", "") == name][0]
            at = lambda: bar().actionGeometry(act())

            def sub(rows):
                m = act().menu()
                for row in rows:
                    m = cap.action(m, row).menu()
                return m

            def show():
                cap.click(bar(), at().center(), t)
                # off the screen (hidden.py) Qt pushes the menu down, into a monitor
                act().menu().move(bar().mapToGlobal(at().bottomLeft()))

            steps = {
                f - gap * (len(path) + 2): lambda: setattr(t, "cursor", cap.gpos(bar(), at().center())),
                f - gap * (len(path) + 1): show,
            }
            for i in range(len(path)):
                steps[f - gap * (len(path) - i)] = lambda i=i: cap.menu_hover(sub(path[:i]), path[i], t)
            steps[f] = lambda: later(0, lambda: cap.menu_click(sub(path[:-1]), path[-1], t))
            return steps

        @staticmethod
        def pick(button, *path):
            """The row of a button's menu, without showing the menu."""
            m = button().menu()
            for name in path[:-1]:
                m = cap.action(m, name).menu()
            cap.action(m, path[-1]).trigger()

        @staticmethod
        def popup(row):
            """The open menu that has this row (an A menu, its submenu)."""
            for w in QtWidgets.QApplication.topLevelWidgets():
                if isinstance(w, QtWidgets.QMenu) and w.isVisible():
                    if row in [a.text().replace("&", "") for a in w.actions()]:
                        return w
            raise KeyError(row)

        @staticmethod
        def typing(f, widget, text, every=2):
            """Steps: the text goes into a line edit, a character per `every`
            frames, from frame f."""
            return {
                f + i * every: lambda c=c: QTest.keyClicks(widget(), c)
                for i, c in enumerate(text)
            }

        @staticmethod
        def drag(f, widget, a, b, button=Q.MouseButton.LeftButton, frames=18):
            """Steps: press at a() at frame f, move, release at b()."""
            none = Q.KeyboardModifier.NoModifier

            def at(k):
                p, q = a(), b()
                return p + (q - p) * k

            def move(k):
                def go():
                    QTest.mouseMove(widget(), at(k))
                    t.cursor = cap.gpos(widget(), at(k))

                return go

            steps = {f - 12: t.aim(widget, a)}
            steps[f] = lambda: QTest.mousePress(widget(), button, none, a())
            for i in range(1, frames):
                steps[f + i] = move(i / frames)
            steps[f + frames] = lambda: (
                move(1.0)(),
                QTest.mouseRelease(widget(), button, none, b()),
            )
            return steps

    t.cap, t.cmd, t.win, t.later, t.QtCore, t.QtWidgets, t.QTest = (
        cap, cmd, win, later, QtCore, QtWidgets, QTest,
    )  # fmt: skip
    clip.load(t)
    st = {"n": 0, "at": None, "t0": 0.0, "events": {}}

    def tick():
        try:
            if st["n"] in st["events"]:
                st["events"][st["n"]]()
        except Exception:
            cap.log("FAILED at frame", st["n"], traceback.format_exc())
        QtCore.QTimer.singleShot(getattr(clip, "WAIT", 40), grab)

    def fit_menus():
        """A menu that reaches past the window goes back into it, as it
        does at the edge of a screen: a submenu to the left of its parent."""
        right = cap.corner(win()).x() + window[0]
        menus = [
            w
            for w in QtWidgets.QApplication.topLevelWidgets()
            if isinstance(w, QtWidgets.QMenu) and w.isVisible()
        ]
        for m in menus:
            over = m.geometry().right() - right
            if over > 0:
                parent = [p for p in menus if p.activeAction() and p.activeAction().menu() is m]
                left = parent[0].x() - m.width() + 4 if parent else m.x() - over - 4
                m.move(left, m.y())

    def grab():
        fit_menus()
        if t.cursor is not None:  # the pointer glides to its target
            at = st["at"] or QtCore.QPointF(win().mapToGlobal(win().rect().center()))
            st["at"] = at + (QtCore.QPointF(t.cursor) - at) * 0.4
        img = cap.composite(st["at"] and st["at"].toPoint())
        d = img.devicePixelRatio()  # a menu that reaches past the window is cut
        img = img.copy(0, 0, int(window[0] * d), int(window[1] * d))
        img.save(out + "f%05d.jpg" % st["n"], "JPG", 95)
        if t.step:
            cmd.turn("y", t.step)
        if hasattr(clip, "each"):
            clip.each(t, st["n"])
        st["n"] += 1
        if st["n"] < clip.END:
            QtCore.QTimer.singleShot(0, tick)
        else:
            cap.log("seconds per frame %.3f" % ((time.time() - st["t0"]) / clip.END))
            cap.quit_()

    def start():
        st["events"] = clip.events(t)
        st["t0"] = time.time()
        QtCore.QTimer.singleShot(500, tick)

    def size():
        win().resize(*window)
        win().activateWindow()
        win().raise_()

    QtCore.QTimer.singleShot(1500, size)
    QtCore.QTimer.singleShot(3500, start)


_take()
