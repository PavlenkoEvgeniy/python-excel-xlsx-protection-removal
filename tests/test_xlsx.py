import os
import zipfile
from pathlib import Path

import pytest

from xlsx_unlocker import xlsx
from xlsx_unlocker.xlsx import (
    FileResult,
    ProtectionTags,
    XlsxError,
    output_path_for,
    remove_tags,
    unprotect_file,
)

SHEET_XML = (
    b'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
    b'<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
    b'<sheetData><row r="1"><c r="A1"><v>1</v></c></row></sheetData>'
    b'<sheetProtection algorithmName="SHA-512" hashValue="abc" '
    b'saltValue="def" spinCount="100000"/>'
    b"</worksheet>"
)


def make_xlsx(path: Path, entries: dict, comment: bytes = b"") -> Path:
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as archive:
        for name, data in entries.items():
            archive.writestr(name, data)
        archive.comment = comment
    return path


def read_entries(path: Path):
    with zipfile.ZipFile(path) as archive:
        return {name: archive.read(name) for name in archive.namelist()}


class TestProtectionTags:
    def test_defaults_select_only_sheet_protection(self):
        tags = ProtectionTags()
        assert tags.selected_names() == (xlsx.SHEET_PROTECTION,)
        assert tags.any_selected

    def test_all_selected_names(self):
        tags = ProtectionTags(True, True, True)
        assert tags.selected_names() == (
            xlsx.SHEET_PROTECTION,
            xlsx.PROTECTED_RANGES,
            xlsx.WORKBOOK_PROTECTION,
        )

    def test_only_protected_ranges_and_workbook(self):
        assert ProtectionTags(False, True, False).selected_names() == (
            xlsx.PROTECTED_RANGES,
        )
        assert ProtectionTags(False, False, True).selected_names() == (
            xlsx.WORKBOOK_PROTECTION,
        )

    def test_nothing_selected(self):
        assert not ProtectionTags(False, False, False).any_selected


class TestRemoveTags:
    def test_removes_self_closing_tag_with_attributes(self):
        cleaned, counts = remove_tags(SHEET_XML, [xlsx.SHEET_PROTECTION])
        assert counts == {xlsx.SHEET_PROTECTION: 1}
        assert b"sheetProtection" not in cleaned
        assert b'<c r="A1"><v>1</v></c>' in cleaned

    def test_removes_paired_element_with_children(self):
        data = (
            b"<worksheet><protectedRanges>"
            b'<protectedRange sqref="A1" name="Range1"/>'
            b"</protectedRanges><sheetData/></worksheet>"
        )
        cleaned, counts = remove_tags(data, [xlsx.PROTECTED_RANGES])
        assert counts == {xlsx.PROTECTED_RANGES: 1}
        assert cleaned == b"<worksheet><sheetData/></worksheet>"

    def test_removes_empty_paired_element(self):
        data = b"<root><protectedRanges></protectedRanges><x/></root>"
        cleaned, counts = remove_tags(data, [xlsx.PROTECTED_RANGES])
        assert counts == {xlsx.PROTECTED_RANGES: 1}
        assert cleaned == b"<root><x/></root>"

    def test_removes_prefixed_tags_with_matching_closing_prefix(self):
        self_closing = b"<x:worksheet><x:sheetProtection password=\"1\"/><x:data/></x:worksheet>"
        cleaned, counts = remove_tags(self_closing, [xlsx.SHEET_PROTECTION])
        assert counts == {xlsx.SHEET_PROTECTION: 1}
        assert cleaned == b"<x:worksheet><x:data/></x:worksheet>"

        paired = (
            b"<x:workbook><x:workbookProtection>"
            b"<x:fileSharing/></x:workbookProtection><x:sheets/></x:workbook>"
        )
        cleaned, counts = remove_tags(paired, [xlsx.WORKBOOK_PROTECTION])
        assert counts == {xlsx.WORKBOOK_PROTECTION: 1}
        assert cleaned == b"<x:workbook><x:sheets/></x:workbook>"

    def test_handles_quoted_attributes_containing_angle_and_slash(self):
        data = b'<root><sheetProtection name="a>b/c" other=\'x/>y\'/><tail/></root>'
        cleaned, counts = remove_tags(data, [xlsx.SHEET_PROTECTION])
        assert counts == {xlsx.SHEET_PROTECTION: 1}
        assert cleaned == b"<root><tail/></root>"

    def test_handles_space_before_self_closing_and_multiple_tags(self):
        data = (
            b"<root><sheetProtection />"
            b"<sheetProtection password='1'></sheetProtection>"
            b"<sheetProtectionFoo/></root>"
        )
        cleaned, counts = remove_tags(data, [xlsx.SHEET_PROTECTION])
        assert counts == {xlsx.SHEET_PROTECTION: 2}
        assert cleaned == b"<root><sheetProtectionFoo/></root>"

    def test_removes_several_tag_types_and_counts_each(self):
        data = (
            b"<root><sheetProtection/><sheetProtection/>"
            b"<protectedRanges><protectedRange/></protectedRanges>"
            b"<workbookProtection/></root>"
        )
        cleaned, counts = remove_tags(data, xlsx.TAG_NAMES)
        assert counts == {
            xlsx.SHEET_PROTECTION: 2,
            xlsx.PROTECTED_RANGES: 1,
            xlsx.WORKBOOK_PROTECTION: 1,
        }
        assert cleaned == b"<root></root>"

    def test_no_matches_returns_unchanged_data_and_empty_counts(self):
        data = b"<root><sheetData/></root>"
        cleaned, counts = remove_tags(data, [xlsx.SHEET_PROTECTION])
        assert cleaned == data
        assert counts == {}

    def test_removes_only_selected_tag_types(self):
        data = b"<root><sheetProtection/><protectedRanges/></root>"
        cleaned, counts = remove_tags(data, [xlsx.PROTECTED_RANGES])
        assert counts == {xlsx.PROTECTED_RANGES: 1}
        assert cleaned == b"<root><sheetProtection/></root>"


class TestOutputPath:
    def test_output_path_appends_suffix(self, tmp_path):
        source = tmp_path / "book.xlsx"
        assert output_path_for(source) == tmp_path / "book_unprotected.xlsx"


class TestUnprotectFile:
    def test_removes_sheet_protection_and_preserves_other_parts(self, tmp_path):
        source = make_xlsx(
            tmp_path / "book.xlsx",
            {
                "[Content_Types].xml": b"<Types/>",
                "xl/worksheets/sheet1.xml": SHEET_XML,
                "xl/worksheets/sheet2.xml": b"<worksheet/>",
                "xl/media/image1.jpeg": b"\xff\xd8\xff\xe0binary",
                "xl/printerSettings/printerSettings1.bin": b"BIN\x00DATA",
            },
            comment=b"archive comment",
        )
        original_bytes = source.read_bytes()

        result = unprotect_file(source, ProtectionTags())

        assert result.ok
        assert result.changed
        assert result.total_removed == 1
        assert result.removed == {xlsx.SHEET_PROTECTION: 1}
        assert result.modified_entries == ("xl/worksheets/sheet1.xml",)
        assert result.output == tmp_path / "book_unprotected.xlsx"
        assert source.read_bytes() == original_bytes

        entries = read_entries(result.output)
        assert b"sheetProtection" not in entries["xl/worksheets/sheet1.xml"]
        assert entries["[Content_Types].xml"] == b"<Types/>"
        assert entries["xl/worksheets/sheet2.xml"] == b"<worksheet/>"
        assert entries["xl/media/image1.jpeg"] == b"\xff\xd8\xff\xe0binary"
        assert entries["xl/printerSettings/printerSettings1.bin"] == b"BIN\x00DATA"
        with zipfile.ZipFile(result.output) as archive:
            assert archive.comment == b"archive comment"
            assert archive.namelist()[0] == "[Content_Types].xml"
            info = archive.getinfo("xl/worksheets/sheet1.xml")
            assert info.compress_type == zipfile.ZIP_DEFLATED

    def test_removes_multiple_tag_types_across_parts(self, tmp_path):
        source = make_xlsx(
            tmp_path / "book.xlsx",
            {
                "xl/worksheets/sheet1.xml": SHEET_XML.replace(
                    b"</worksheet>",
                    b"<protectedRanges><protectedRange sqref='A1'/></protectedRanges></worksheet>",
                ),
                "xl/worksheets/SHEET2.XML": b"<worksheet><sheetProtection/></worksheet>",
                "xl/workbook.xml": (
                    b"<workbook><workbookProtection workbookPassword='1'/>"
                    b"<sheets/></workbook>"
                ),
            },
        )
        tags = ProtectionTags(True, True, True)

        result = unprotect_file(source, tags)

        assert result.removed == {
            xlsx.SHEET_PROTECTION: 2,
            xlsx.PROTECTED_RANGES: 1,
            xlsx.WORKBOOK_PROTECTION: 1,
        }
        assert result.total_removed == 4
        assert result.modified_entries == (
            "xl/worksheets/sheet1.xml",
            "xl/worksheets/SHEET2.XML",
            "xl/workbook.xml",
        )
        entries = read_entries(result.output)
        assert b"sheetProtection" not in entries["xl/worksheets/sheet1.xml"]
        assert b"protectedRanges" not in entries["xl/worksheets/sheet1.xml"]
        assert b"sheetProtection" not in entries["xl/worksheets/SHEET2.XML"]
        assert b"workbookProtection" not in entries["xl/workbook.xml"]

    def test_respects_selected_tag_types(self, tmp_path):
        source = make_xlsx(
            tmp_path / "book.xlsx",
            {
                "xl/worksheets/sheet1.xml": (
                    b"<worksheet><sheetProtection/>"
                    b"<protectedRanges><protectedRange/></protectedRanges></worksheet>"
                ),
            },
        )
        result = unprotect_file(source, ProtectionTags(False, False, True))
        assert result.ok
        assert not result.changed
        assert result.output is None
        assert not (tmp_path / "book_unprotected.xlsx").exists()

    def test_no_protection_writes_nothing(self, tmp_path):
        source = make_xlsx(
            tmp_path / "clean.xlsx",
            {"xl/worksheets/sheet1.xml": b"<worksheet><sheetData/></worksheet>"},
        )
        result = unprotect_file(source, ProtectionTags(True, True, True))
        assert result.ok
        assert not result.changed
        assert result.output is None
        assert result.removed == {}
        assert result.modified_entries == ()
        assert not (tmp_path / "clean_unprotected.xlsx").exists()

    def test_no_protection_does_not_overwrite_existing_output(self, tmp_path):
        source = make_xlsx(
            tmp_path / "clean.xlsx",
            {"xl/worksheets/sheet1.xml": b"<worksheet/>"},
        )
        existing = tmp_path / "clean_unprotected.xlsx"
        existing.write_bytes(b"keep me")
        result = unprotect_file(source, ProtectionTags())
        assert not result.changed
        assert existing.read_bytes() == b"keep me"

    def test_existing_output_is_overwritten(self, tmp_path):
        source = make_xlsx(
            tmp_path / "book.xlsx",
            {"xl/worksheets/sheet1.xml": SHEET_XML},
        )
        destination = tmp_path / "book_unprotected.xlsx"
        destination.write_bytes(b"old")
        result = unprotect_file(source, ProtectionTags())
        assert result.output == destination
        assert destination.read_bytes() != b"old"
        assert b"sheetProtection" not in read_entries(destination)["xl/worksheets/sheet1.xml"]
        assert sorted(p.name for p in tmp_path.iterdir()) == [
            "book.xlsx",
            "book_unprotected.xlsx",
        ]

    def test_custom_destination(self, tmp_path):
        source = make_xlsx(
            tmp_path / "book.xlsx",
            {"xl/worksheets/sheet1.xml": SHEET_XML},
        )
        destination = tmp_path / "out" / "custom.xlsx"
        destination.parent.mkdir()
        result = unprotect_file(source, ProtectionTags(), dest=destination)
        assert result.output == destination
        assert destination.exists()

    def test_value_error_when_no_tags_selected(self, tmp_path):
        source = tmp_path / "book.xlsx"
        with pytest.raises(ValueError, match="no protection tags selected"):
            unprotect_file(source, ProtectionTags(False, False, False))

    def test_invalid_zip_raises_xlsx_error(self, tmp_path):
        source = tmp_path / "broken.xlsx"
        source.write_bytes(b"not a zip archive")
        with pytest.raises(XlsxError):
            unprotect_file(source, ProtectionTags())

    def test_missing_file_raises_xlsx_error(self, tmp_path):
        with pytest.raises(XlsxError):
            unprotect_file(tmp_path / "missing.xlsx", ProtectionTags())

    def test_encrypted_entry_raises_xlsx_error(self, tmp_path, monkeypatch):
        source = make_xlsx(
            tmp_path / "encrypted.xlsx",
            {"xl/worksheets/sheet1.xml": SHEET_XML},
        )
        original_read = zipfile.ZipFile.read

        def encrypted_read(self, name, pwd=None):
            raise RuntimeError("File is encrypted, password required")

        monkeypatch.setattr(zipfile.ZipFile, "read", encrypted_read)
        with pytest.raises(XlsxError, match="encrypted"):
            unprotect_file(source, ProtectionTags())
        assert zipfile.ZipFile.read is encrypted_read
        monkeypatch.setattr(zipfile.ZipFile, "read", original_read)

    def test_error_without_message_uses_class_name(self, tmp_path, monkeypatch):
        source = make_xlsx(
            tmp_path / "book.xlsx",
            {"xl/worksheets/sheet1.xml": SHEET_XML},
        )

        def broken_read(self, name, pwd=None):
            raise RuntimeError()

        monkeypatch.setattr(zipfile.ZipFile, "read", broken_read)
        with pytest.raises(XlsxError, match="RuntimeError"):
            unprotect_file(source, ProtectionTags())

    def test_write_failure_cleans_temp_file(self, tmp_path, monkeypatch):
        source = make_xlsx(
            tmp_path / "book.xlsx",
            {"xl/worksheets/sheet1.xml": SHEET_XML},
        )

        def fail_replace(src, dst):
            raise OSError("replace failed")

        monkeypatch.setattr(xlsx.os, "replace", fail_replace)
        with pytest.raises(OSError, match="replace failed"):
            unprotect_file(source, ProtectionTags())
        assert sorted(p.name for p in tmp_path.iterdir()) == ["book.xlsx"]

    def test_write_failure_ignores_unlink_failure(self, tmp_path, monkeypatch):
        source = make_xlsx(
            tmp_path / "book.xlsx",
            {"xl/worksheets/sheet1.xml": SHEET_XML},
        )

        def fail_replace(src, dst):
            raise OSError("replace failed")

        def fail_unlink(path):
            raise OSError("unlink failed")

        monkeypatch.setattr(xlsx.os, "replace", fail_replace)
        monkeypatch.setattr(xlsx.os, "unlink", fail_unlink)
        with pytest.raises(OSError, match="replace failed"):
            unprotect_file(source, ProtectionTags())

    def test_unwritable_destination_raises_os_error(self, tmp_path):
        source = make_xlsx(
            tmp_path / "book.xlsx",
            {"xl/worksheets/sheet1.xml": SHEET_XML},
        )
        destination = tmp_path / "missing-dir" / "out.xlsx"
        with pytest.raises(OSError):
            unprotect_file(source, ProtectionTags(), dest=destination)


class TestFileResult:
    def test_properties(self, tmp_path):
        source = tmp_path / "a.xlsx"
        assert FileResult(source=source).ok
        assert not FileResult(source=source).changed
        assert FileResult(source=source).total_removed == 0
        result = FileResult(source=source, removed={"sheetProtection": 2})
        assert result.ok
        assert result.changed
        assert result.total_removed == 2
        error = FileResult(source=source, error="boom")
        assert not error.ok
        assert not error.changed

    def test_real_files_are_not_modified_by_read(self, tmp_path):
        source = make_xlsx(
            tmp_path / "book.xlsx",
            {"xl/worksheets/sheet1.xml": SHEET_XML},
        )
        before = os.stat(source).st_mtime_ns
        unprotect_file(source, ProtectionTags())
        assert os.stat(source).st_mtime_ns == before
