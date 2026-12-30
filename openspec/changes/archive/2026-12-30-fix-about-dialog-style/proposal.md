# Proposal

## Why

Главное окно XLSX Unlocker принудительно включает тему `clam`. В окне About
иконка, название и описание создаются классическими `tk.Label`, чей системный
фон не совпадает с фоном `ttk.Frame` темы `clam`. На Windows 11 это даёт
светло-серые прямоугольники вокруг логотипа и описания. В
`python-image-manipulator` тема не подменяется, поэтому окно About выглядит
цельно; нужно привести XLSX Unlocker к тому же цельному виду.

## What Changes

- Заменить `tk.Label` на `ttk.Label` для логотипа, названия и описания в окне
  About, а также для значка уровня в диалогах сообщений (цвет через
  `foreground`).
- Добавить тесты, что в About и диалогах сообщений не остаётся `tk.Label`.
- Обновить документацию и поднять версию до 0.3.1.

## Capabilities

### Modified Capabilities

- `desktop-interface`: окно About и диалоги сообщений используют `ttk`-виджеты,
  поэтому их фон совпадает с фоном темы `clam` на всех платформах.

## Impact

- UI: `src/xlsx_unlocker/dialogs.py`.
- Тесты: `tests/test_dialogs.py`.
- Документация и версия: `CLAUDE.md`, `README.md`,
  `src/xlsx_unlocker/__init__.py`, `src/xlsx_unlocker/config.py`,
  `pyproject.toml`.
