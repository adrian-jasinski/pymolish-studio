"""pymolish with every window kept off the screen, for a take that must
not disturb the desktop:

    python docs/media/promo/hidden.py -qk <script>

Each window gets WA_DontShowOnScreen before it is first shown. It is a
real window with a real OpenGL viewport, and a widget grab draws it; only
the screen never sees it. (QT_QPA_PLATFORM=offscreen does not do: it has
no QOpenGLWidget.)
"""

import sys

from pmg_qt import pymol_qt_gui as gui
from pymol.Qt import QtCore, QtWidgets


class Hide(QtCore.QObject):
    def eventFilter(self, o, e):
        Type = QtCore.QEvent.Type
        if not isinstance(o, QtWidgets.QWidget) or not o.isWindow():
            return False
        if e.type() == Type.Polish:
            o.setAttribute(QtCore.Qt.WidgetAttribute.WA_DontShowOnScreen)
        elif e.type() in (Type.Show, Type.Move, Type.Resize) and o.windowHandle():
            # Qt does not tell the hidden native window where its widget is,
            # and mapToGlobal asks the native window: a menu or a dialog
            # would be drawn at the wrong place
            if o.windowHandle().geometry() != o.geometry():
                o.windowHandle().setGeometry(o.geometry())
        return False


hide = Hide()
round_menus = gui.theme.round_menus  # called with the new application


def with_filter(app):
    app.installEventFilter(hide)
    return round_menus(app)


gui.theme.round_menus = with_filter
from pymol import launch  # noqa: E402

sys.argv[0] = "pymolish"
sys.exit(launch())
