#!/bin/sh
# Debian source package of the committed tree, for a Launchpad PPA:
#   packaging/ppa.sh resolute             signed source package in build/ppa
#   packaging/ppa.sh resolute -b -us -uc  other dpkg-buildpackage arguments:
#                                         here an unsigned .deb, needs the
#                                         Build-Depends of debian/control
set -eu
cd "$(dirname "$0")/.."
series=${1:?usage: packaging/ppa.sh SERIES [dpkg-buildpackage arguments]}
shift
# no dependency check and no clean: the tree is a fresh export
[ $# -gt 0 ] || set -- -S -d -nc
# add a series after packaging/test_deb.sh passed on it
case $series in
    resolute) release=26.04 ;;
    stonking) release=26.10 ;;
    *) echo "No tested build for '$series'; see packaging/test_deb.sh." >&2; exit 2 ;;
esac
version=$(git show HEAD:layer0/Version.h | sed -n 's/^#define _PyMOL_VERSION "\(.*\)"/\1/p')
# PPA_REV=2 uploads the same version again: Launchpad takes a version once
deb=$version~ppa$release.${PPA_REV:-1}
tree=build/ppa/pymolish-$deb
rm -rf "$tree"
mkdir -p "$tree"
git archive HEAD | tar -x -C "$tree"
cat > "$tree/debian/changelog" <<END
pymolish ($deb) $series; urgency=medium

  * pymolish-studio $version; the changes are in ChangeLog.

 -- ${DEBFULLNAME:-$(git config user.name)} <${DEBEMAIL:-$(git config user.email)}>  $(date -R)
END
cd "$tree"
dpkg-buildpackage "$@"
echo "Built in build/ppa. Upload: dput ppa:adekshlaq/pymolish build/ppa/pymolish_${deb}_source.changes"
