#!/bin/sh
# Check the PPA package of the committed tree in a clean container: build it,
# install it, run the suite with the Python, numpy and PySide6 of the series.
#   packaging/test_deb.sh resolute
set -eu
cd "$(dirname "$0")/.."
series=${1:?usage: packaging/test_deb.sh SERIES}
podman run --rm -v "$PWD:/src:ro" "docker.io/library/ubuntu:$series" sh -euxc '
    export DEBIAN_FRONTEND=noninteractive DEBFULLNAME=test DEBEMAIL=test@localhost
    apt-get -q update
    apt-get -qy install --no-install-recommends git dpkg-dev
    git clone -q /src /w
    cd /w
    apt-get -qy build-dep --no-install-recommends /w
    packaging/ppa.sh "$0" -b -us -uc
    # the test modules of the "dev" extra and QtTest, from the series
    apt-get -qy install ./build/ppa/pymolish_*.deb python3-pytest \
        python3-pil python3-biopython python3-msgpack python3-requests \
        python3-pyside6.qttest
    dpkg -s pymolish | grep -E "^(Version|Depends|Recommends)"
    # not as root: ./install, which the suite tries, refuses that
    useradd -m tester
    su tester -c "cd && pymolish -ckqy /w/testing/testing.py --run all"
' "$series"
