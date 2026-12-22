#!/usr/bin/env bash
# Build the Debian and RPM installers from a PyInstaller one-file binary.
#
# Usage: build_packages.sh <version> <pyinstaller-binary> <output-dir>
set -euo pipefail

if [ "$#" -ne 3 ]; then
  echo "usage: $0 <version> <pyinstaller-binary> <output-dir>" >&2
  exit 2
fi

version=$1
binary=$2
outdir=$3
repo_root=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
workdir=$(mktemp -d)
trap 'rm -rf "$workdir"' EXIT

mkdir -p "$outdir"
architecture=$(dpkg --print-architecture)

# --- Debian package ---------------------------------------------------------
debroot="$workdir/deb"
install -Dm755 "$binary" "$debroot/usr/bin/xlsx-unlocker"
install -Dm644 "$repo_root/packaging/linux/xlsx-unlocker.desktop" \
  "$debroot/usr/share/applications/xlsx-unlocker.desktop"
install -Dm644 "$repo_root/packaging/linux/xlsx-unlocker.png" \
  "$debroot/usr/share/icons/hicolor/256x256/apps/xlsx-unlocker.png"

mkdir -p "$debroot/DEBIAN"
installed_size=$(du -sk "$debroot" | cut -f1)
cat > "$debroot/DEBIAN/control" <<EOCONTROL
Package: xlsx-unlocker
Version: $version
Section: office
Priority: optional
Architecture: $architecture
Maintainer: Pavlenko Evgeniy <pavlenkoevgeniy85@gmail.com>
Installed-Size: $installed_size
Depends: libc6
Description: Remove sheet and workbook protection from XLSX files
 XLSX Unlocker removes sheetProtection, protectedRanges and workbookProtection
 elements from XLSX XML parts and saves unprotected copies next to the originals.
 It is a self-contained PyInstaller build.
EOCONTROL
chmod 0644 "$debroot/DEBIAN/control"
dpkg-deb --build --root-owner-group "$debroot" \
  "$outdir/XlsxUnlocker-$version-linux-$architecture.deb"

# --- RPM package ------------------------------------------------------------
topdir="$workdir/rpm"
mkdir -p "$topdir/BUILD" "$topdir/RPMS" "$topdir/SOURCES" \
  "$topdir/SPECS" "$topdir/SRPMS"
cp "$binary" "$topdir/SOURCES/XlsxUnlocker"
cp "$repo_root/packaging/linux/xlsx-unlocker.desktop" "$topdir/SOURCES/"
cp "$repo_root/packaging/linux/xlsx-unlocker.png" "$topdir/SOURCES/"
sed "s/@VERSION@/$version/g" "$repo_root/packaging/linux/xlsx-unlocker.spec" \
  > "$topdir/SPECS/xlsx-unlocker.spec"
rpmbuild --define "_topdir $topdir" -bb "$topdir/SPECS/xlsx-unlocker.spec"

rpm_path=$(find "$topdir/RPMS" -name '*.rpm' -print -quit)
cp "$rpm_path" "$outdir/XlsxUnlocker-$version-linux-$(uname -m).rpm"

echo "Packages written to $outdir:"
ls -1 "$outdir"
