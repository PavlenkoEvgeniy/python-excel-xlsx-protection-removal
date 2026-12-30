# Tasks

## 1. Иконка и загрузка ресурса

- [x] 1.1 Добавить `draw_process_icon()` в `tools/generate_icon.py`, генерировать 24×24 `src/xlsx_unlocker/unlock.png` с прозрачным фоном и объявить его в `[tool.setuptools.package-data]`
- [x] 1.2 Вынести `package_asset_path()` в `icon.py`, добавить `process_icon_path()` и `load_process_icon()` с поддержкой PyInstaller и запасным `None` при `tk.TclError`

## 2. Кнопка запуска

- [x] 2.1 В `MainWindow._build_toolbar()` показывать иконку слева от текста через `compound="left"`, хранить `self._process_icon` и оставлять кнопку текстовой, если иконка не загрузилась

## 3. Тесты

- [x] 3.1 Добавить тесты пути и загрузки иконки, кнопки с иконкой и без неё, включая русский интерфейс; сохранить покрытие 100%

## 4. Документация и версия

- [x] 4.1 Обновить `README.md` и `CLAUDE.md`; поднять версию до 0.3.0 в `__init__.py`, `config.py`, `pyproject.toml` и `README.md`; перегенерировать иконки через `make icon`

## 5. Проверка и релиз

- [x] 5.1 Прогнать тесты и `openspec validate --strict add-process-button-icon`
- [x] 5.2 Закоммитить и запушить ветку, смёржить в `main`, поставить тег `v0.3.0`, дождаться релиза и архивировать изменение
