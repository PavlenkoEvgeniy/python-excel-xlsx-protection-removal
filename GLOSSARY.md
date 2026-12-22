# Glossary

- **XLSX archive** — the ZIP container behind an `.xlsx` file. It holds XML parts
  (worksheets, workbook, styles, shared strings, drawings) and binary parts
  (media, printer settings).
- **XML part** — an entry inside the XLSX archive whose name ends with `.xml`
  (case-insensitive). Protection elements live in XML parts.
- **Protection element** — one of the three removable XML elements:
  `sheetProtection` (sheet protection in a worksheet part), `protectedRanges`
  (the container of range protections in a worksheet part), and
  `workbookProtection` (workbook structure protection, usually in
  `xl/workbook.xml`). A protection element includes its attributes and, for a
  paired element, its whole subtree.
- **Selected tags** — the subset of protection elements currently ticked in the
  three checkboxes. A run with no selected tags is refused.
- **Output folder** — the directory that receives unprotected copies. Its default is
  `processed_xlsx` on the user's Desktop (falling back to the home directory when no
  Desktop folder exists); the user can pick another folder, remembered in settings.
- **Unprotected copy** — the result file written to the output folder as
  `<stem>_unprotected.xlsx`. The original file is never modified; an existing
  unprotected copy is replaced atomically.
- **Clean file** — an input file in which none of the selected tags exists.
  No unprotected copy is created for it; its status is "No protection found".
- **Batch run** — one full pass over every file in the list, started by the
  "Remove Protection" button. Each file gets its own status, and the run ends
  with a summary (processed, tags removed, clean files, errors).
- **Update check** — an optional query of the project's public release metadata
  to learn whether a newer version exists. It sends no user data.
- **Release asset** — a downloadable installer attached to a release. The
  direct download link in an update check points at the installer for the
  running operating system, falling back to the release page when that asset is
  absent.
- **Interface language** — the language of text the user sees (menus, labels,
  buttons, statuses, dialogs). Chosen from the OS locale on first launch and
  switchable under File → Language; it applies after restart.
- **Bundled icon** — the 256 px PNG shown in the window and the About dialog.
  Distinct from the **platform build icon**, the OS-specific file used by the
  installer or executable shell.
