#!/bin/sh
# dist/pymolish (the PyInstaller bundle) -> dist/pymolish-<version>-<arch>.deb,
# installed in /opt/pymolish. For systems the PPA does not cover.
set -eu
cd "$(dirname "$0")/.."
version=$(sed -n 's/^#define _PyMOL_VERSION "\(.*\)"/\1/p' layer0/Version.h)
arch=$(dpkg --print-architecture)
root=build/deb
rm -rf "$root"
mkdir -p "$root/DEBIAN" "$root/opt" "$root/usr/bin" \
    "$root/usr/share/applications" "$root/usr/share/pixmaps"
cp -a dist/pymolish "$root/opt/pymolish"
ln -s /opt/pymolish/pymolish "$root/usr/bin/pymolish"
cp debian/pymolish.desktop "$root/usr/share/applications/"
cp data/pymol/icons/pymolish.png "$root/usr/share/pixmaps/"
# Version: "~bundle" sorts below the PPA's "~ppa", so apt prefers the PPA package
# Depends: what the bundled Qt loads from the system, as in ./install
cat > "$root/DEBIAN/control" <<END
Package: pymolish
Version: $version~bundle
Architecture: $arch
Maintainer: $(sed -n 's/^Maintainer: //p' debian/control)
Installed-Size: $(du -sk "$root" | cut -f1)
Depends: libgl1, libegl1, libopengl0, libdbus-1-3, libfontconfig1, libx11-xcb1, libxkbcommon-x11-0, libxcb-cursor0, libxcb-icccm4, libxcb-image0, libxcb-keysyms1, libxcb-render-util0, libxcb-shape0, libxcb-xinerama0, libglib2.0-0t64 | libglib2.0-0
Section: science
Priority: optional
Homepage: $(sed -n 's/^Homepage: //p' debian/control)
Description: molecular viewer, an independent fork of Open-Source PyMOL
 Self-contained build of pymolish-studio, with its own Python and Qt.
 .
 Contains PyMOL(TM) source code. It is an independent fork of Open-Source
 PyMOL, not a Schrodinger product. PyMOL is a trademark of Schrodinger, LLC.
END
cat "$root/DEBIAN/control"
# xz: read by every dpkg; the zstd default of Ubuntu is not
dpkg-deb -Zxz --root-owner-group --build "$root" "dist/pymolish-$version-$arch.deb"
