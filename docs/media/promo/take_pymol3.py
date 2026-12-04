# The "before" take of the promo clip: the window of upstream PyMOL 3 with
# hemoglobin turning, one picture per frame. Run from the top folder:
#   env -u PYMOL_PATH -u PYMOL_DATA -u PYMOL_SCRIPTS -u TUT QT_SCALE_FACTOR=1.5 \
#     PROMO=<folder> <pymol 3>/bin/pymol -qk $PWD/docs/media/promo/take_pymol3.py
def _take():
    import os
    import sys

    import pymol
    from pymol import cmd
    from pymol.Qt import QtCore, QtGui

    sys.path.insert(0, os.path.join(os.getcwd(), "docs", "media", "promo"))
    import plan

    out = os.environ["PROMO"].rstrip("/") + "/pymol3/"
    os.makedirs(out, exist_ok=True)
    cmd.cd(out)
    cmd.fetch("4hhb", type="cif")
    w = pymol.gui.get_qtwindow()
    gl = w.pymolwidget  # a QGLWidget: QWidget.grab() leaves it black
    n = [0]

    def frame():
        gl.updateGL()
        pm = w.grab()
        place = QtCore.QRect(gl.mapTo(w, QtCore.QPoint(0, 0)), gl.size())
        p = QtGui.QPainter(pm)
        p.drawImage(place, gl.grabFrameBuffer())
        p.end()
        pm.save(out + "f%05d.jpg" % n[0], "JPG", 95)
        cmd.turn("y", plan.STEP)
        n[0] += 1
        if n[0] < plan.MORPH[1]:
            QtCore.QTimer.singleShot(20, frame)
        else:
            cmd.quit()

    def start():
        cmd.set_view(plan.VIEW)
        # where the scene is in the picture: center x, center y, height
        d = w.devicePixelRatioF()
        sw, sh = cmd.get_viewport()
        top = gl.mapTo(w, QtCore.QPoint(0, 0)).y() * d
        with open(out + "geom.txt", "w") as f:
            f.write("%f %f %f" % (sw / 2, top + sh / 2, sh))
        QtCore.QTimer.singleShot(500, frame)

    QtCore.QTimer.singleShot(1500, lambda: w.resize(*plan.WINDOW))
    QtCore.QTimer.singleShot(3500, start)


_take()
