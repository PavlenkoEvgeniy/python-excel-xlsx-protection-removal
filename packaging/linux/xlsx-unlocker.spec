Name:           xlsx-unlocker
Version:        @VERSION@
Release:        1
Summary:        Remove sheet and workbook protection from XLSX files
License:        MIT
URL:            https://github.com/PavlenkoEvgeniy/python-excel-xlsx-protection-removal
BuildArch:      %{_arch}

# The PyInstaller one-file payload follows the ELF image; stripping it could
# damage the archive, so skip the post-install strip and byte-compile steps.
%global __os_install_post %{nil}

%description
XLSX Unlocker removes sheetProtection, protectedRanges and workbookProtection
elements from XLSX XML parts and saves unprotected copies next to the originals.
The application is a self-contained PyInstaller build.

%install
install -Dm755 %{_sourcedir}/XlsxUnlocker %{buildroot}%{_bindir}/xlsx-unlocker
install -Dm644 %{_sourcedir}/xlsx-unlocker.desktop %{buildroot}%{_datadir}/applications/xlsx-unlocker.desktop
install -Dm644 %{_sourcedir}/xlsx-unlocker.png %{buildroot}%{_datadir}/icons/hicolor/256x256/apps/xlsx-unlocker.png

%files
%{_bindir}/xlsx-unlocker
%{_datadir}/applications/xlsx-unlocker.desktop
%{_datadir}/icons/hicolor/256x256/apps/xlsx-unlocker.png
