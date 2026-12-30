# Design

## Context

См. `proposal.md` и `specs/desktop-interface/spec.md`. Главное окно создаёт
кнопку запуска в `MainWindow._build_toolbar()` только с текстом
`tr("toolbar.process")`. Окно уже загружает встроенную иконку 256 px через
`icon.py` с поддержкой `sys._MEIPASS` для PyInstaller. В
`python-pdf-password-remover` для той же кнопки используется отдельная
прозрачная иконка открытого замка 24×24 px (`unlock.png`).

## Goals / Non-Goals

**Goals:**

- Показать иконку открытого замка слева от текста кнопки запуска в английском и
  русском интерфейсе.
- Хранить иконку в пакете и собирать её тем же генератором, что и остальные
  иконки.
- Не ломать сборку без иконки: при ошибке загрузки кнопка остаётся текстовой.
- Сохранить совместимость с Python 3.8 и покрытие тестов 100%.

**Non-Goals:**

- Менять подпись кнопки: в XLSX Unlocker она уже «Remove Protection» /
  «Снять защиту».
- Менять иконку окна, окна About и установщиков.

## Decisions

### 1. Отдельный ресурс `unlock.png` 24×24 px

Иконка рисуется в `tools/generate_icon.py` функцией `draw_process_icon()` на
сетке 16 единиц с 16-кратным суперсэмплингом и прозрачным фоном, цвет —
`emerald-600` (5, 150, 105), как у заголовка таблицы в иконке приложения. Готовая
иконка кладётся в `src/xlsx_unlocker/unlock.png` и объявляется в package-data,
поэтому попадает в wheel и в сборку PyInstaller через `--collect-data`.

### 2. Путь и загрузчик в `icon.py`

`package_asset_path(filename)` возвращает путь к ресурсу пакета в исходниках
(`Path(__file__).parent`) и в замороженной сборке (`sys._MEIPASS/xlsx_unlocker`
или каталог `sys.executable`). `package_icon_path()` и `process_icon_path()`
строятся поверх него; `load_process_icon(master)` загружает PNG через
`tk.PhotoImage` и при `tk.TclError` пишет предупреждение и возвращает `None`.

### 3. Кнопка с иконкой и запасной вариант без неё

`_build_toolbar()` вызывает `load_process_icon(self.root)` до создания кнопки,
передаёт `image` и `compound="left"` только если иконка загрузилась, и хранит
ссылку в `self._process_icon`, чтобы `PhotoImage` не собрал сборщик мусора.
Без иконки кнопка создаётся как раньше — только с текстом.
