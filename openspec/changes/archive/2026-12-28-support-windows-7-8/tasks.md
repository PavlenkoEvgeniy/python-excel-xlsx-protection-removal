# Tasks

## 1. Совместимость исходников и зависимостей с Python 3.8

- [x] 1.1 Снизить `requires-python` в `pyproject.toml` до `>=3.8`, добавить классификатор Python 3.8, закрепить dev-Pillow `<11; python_version < "3.9"` и синхронизировать маркеры в `requirements.txt`; проверить grep-ом `requires-python` и полным набором тестов на Python 3.14.
- [x] 1.2 Убрать зависимость `tests/test_version.py` от `tomllib` (читать версию из `pyproject.toml` без Python 3.11 API) и проверить отсутствие конструкций 3.9+ в `src`, `tests`, `tools` и `main.py` разбором AST с `feature_version=(3, 8)` и grep-ом по новым API.

## 2. Проверка обновлений выбирает legacy-ассет на Windows 7/8

- [x] 2.1 Добавить `windows_platform_version()` и `is_legacy_windows(version=None)` в `update_checker.py`, необязательный параметр `windows_version` в `pick_download_url()` и `parse_latest_release()`, выбор `windows7`-ассетов на legacy-Windows, не-`windows7` на Windows 10/11 и страницы релиза при отсутствии подходящего ассета; проверить тестами в `tests/test_update_checker.py` для Windows 7, 8, 8.1, 10, 11, отсутствия legacy- и современного ассета, legacy-не-setup ассета и передачи версии через `parse_latest_release`.
- [x] 2.2 Добавить тесты `windows_platform_version()` вне Windows, без `getwindowsversion` и с поддельной версией Windows, а также тесты явного и автоматического определения в `is_legacy_windows`; проверить прохождение набора с покрытием 100% ветвей.

## 3. Legacy-установщик Windows

- [x] 3.1 Создать `packaging/windows/xlsx-unlocker-legacy.iss` на основе существующего скрипта с `MinVersion=6.1sp1`, `ArchitecturesAllowed=x86compatible x64compatible`, без `ArchitecturesInstallIn64BitMode` и с выходом `XlsxUnlocker-<version>-windows7-setup`; проверить совпадение AppId, ярлыков и удаления с современным скриптом.
- [x] 3.2 Добавить джобу `windows-legacy` в `.github/workflows/build.yml` с Python 3.8.10 x86, установкой `.[dev,dnd]`, тестами с `--no-cov`, PyInstaller 5.13.1, сборкой `XlsxUnlocker-windows7.exe`, компиляцией legacy `.iss` и загрузкой артефакта `XlsxUnlocker-Windows7`; обновить релизную джобу зависимостью от обеих джоб и glob-ом `artifacts/XlsxUnlocker-Windows7/*setup.exe`; проверить YAML и соответствие шагов скрипту упаковки.

## 4. Документация и версия

- [x] 4.1 Обновить `README.md`: legacy-установщик для Windows 7 SP1/8/8.1, современный для Windows 10/11, требования Windows 7 (KB2533623 и KB2999226), Python 3.8, инструментарий legacy-сборки и поведение проверки обновлений; проверить соответствие таблиц загрузки и сборки workflow и именам `.iss`.
- [x] 4.2 Обновить `CLAUDE.md`: две Windows-сборки, совместимость с Python 3.8, состав релиза и выбор установщика в проверке обновлений; проверить соответствие `build.yml` и `update_checker.py`.
- [x] 4.3 Поднять версию до `0.2.0` в `src/xlsx_unlocker/__init__.py`, `config.AppConfig.version`, `pyproject.toml` и `README.md`; проверить совпадение всех четырёх значений.

## 5. Проверка

- [x] 5.1 Запустить `openspec validate --strict support-windows-7-8`, полный набор pytest с покрытием 100% и локальную проверку импорта/сборки; проверить, что всё проходит, и заархивировать изменение OpenSpec с синхронизацией `openspec/specs/windows-compatibility/spec.md`.

## Workflow follow-up

- Закоммитить, запушить ветку `feat/support-windows-7-8`, влить fast-forward в `main` и запушить `main`.
- Поставить тег `v0.2.0` и запушить его; следить за GitHub Actions и перезапускать только джобу `build (macos-latest)`, если она ждёт воркер дольше минуты.
- Проверить, что релиз `v0.2.0` содержит `.deb`, `.rpm`, `windows-setup.exe`, `windows7-setup.exe` и `.dmg`.
- Записать итог и ссылку на релиз в журнал задачи.
