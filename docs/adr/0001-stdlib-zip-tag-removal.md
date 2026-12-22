# ADR 0001: Remove protection tags with the standard library and a raw XML pattern

## Status

Accepted — 2026-12-22

## Context

An `.xlsx` file is a ZIP archive. Sheet protection is an optional `<sheetProtection>`
element in a worksheet XML part; range protection is `<protectedRanges>` and workbook
protection is `<workbookProtection>`. The manual workflow — unzip, delete the tag,
rezip — suggests rewriting only the XML parts that actually contain the selected
elements. The available alternatives were:

1. `openpyxl`: load the workbook, clear the protection flags, save the whole workbook.
2. `xml.etree.ElementTree`: parse each XML part, remove the element, serialize it back.
3. `zipfile` + a byte pattern that removes the element from the raw XML text.

## Decision

Use option 3: `zipfile` copies every archive entry, replacing only the XML parts where
a selected element matched. Entries without changes keep their original `ZipInfo`
(name, order, timestamp, compression method) and are copied byte-for-byte. The pattern
accepts an optional namespace prefix (with a matching closing prefix), attributes with
quoted values, self-closing and paired forms, and arbitrary content inside paired
elements. Output is written to a temporary file in the destination folder and moved
into place with `os.replace`.

## Consequences

- No runtime dependencies; works on Python 3.9+ with the standard library only.
- The rest of the workbook is preserved exactly as the producer wrote it — no prefix
  rewrites, no lost extensions, no re-serialization differences.
- The pattern operates on bytes and assumes UTF-8 XML parts (the SpreadsheetML
  requirement). Non-UTF-8 exotic archives are not supported.
- A paired element without a closing tag is not removed (the file is invalid XML
  anyway); malformed archives surface as a per-file error, not a crash.
- Original files are never touched: results are separate `_unprotected.xlsx` copies
  in the output folder (default `processed_xlsx` on the Desktop), which makes re-runs
  idempotent and safe.
