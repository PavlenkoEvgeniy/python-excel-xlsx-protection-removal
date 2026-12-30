# Proposal

## Why

В проекте `python-pdf-password-remover` кнопка запуска получила иконку открытого
замка, и действие стало заметнее. В XLSX Unlocker кнопка «Remove Protection»
(«Снять защиту») пока показывает только текст; нужно оформить её так же.

## What Changes

- Добавить генерацию прозрачной иконки открытого замка 24×24 px в
  `tools/generate_icon.py` и сохранять её как `src/xlsx_unlocker/unlock.png`.
- Объявить `unlock.png` в `[tool.setuptools.package-data]` и добавить в `icon.py`
  путь к ресурсу и загрузчик `load_process_icon()` с тем же поведением для
  исходного и замороженного (PyInstaller) запуска, что и у иконки окна.
- Показывать иконку слева от текста кнопки «Remove Protection» / «Снять защиту»
  через `compound="left"`, хранить `PhotoImage` на окне и при ошибке загрузки
  показывать кнопку только с текстом.
- Покрыть тестами путь к иконке, загрузку и кнопку с иконкой и без неё, обновить
  документацию и поднять версию до 0.3.0.

## Capabilities

### Modified Capabilities

- `desktop-interface`: кнопка запуска показывает иконку открытого замка слева от
  локализованной подписи; при недоступности иконки остаётся только текст.

## Impact

- UI и ресурсы: `src/xlsx_unlocker/ui.py`, `src/xlsx_unlocker/icon.py`,
  `src/xlsx_unlocker/unlock.png` (новый), `tools/generate_icon.py`,
  `pyproject.toml`.
- Тесты: `tests/test_icon.py`, `tests/test_helpers.py`, `tests/test_ui.py`.
- Документация и версия: `README.md`, `CLAUDE.md`, `src/xlsx_unlocker/__init__.py`,
  `src/xlsx_unlocker/config.py`, `pyproject.toml`.
