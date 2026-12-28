# Proposal

## Why

Текущий установщик Windows собирается на Python 3.14 и требует Windows 10
(`MinVersion=10.0`). Пользователи Windows 7 SP1 и Windows 8/8.1 не могут
установить или запустить приложение. Нужна отдельная legacy-сборка для этих
систем при сохранении современной сборки для Windows 10 и 11.

## What Changes

- Добавить второй установщик Windows для Windows 7 SP1, 8 и 8.1 из Python 3.8.10
  (32-бит), который работает на 32- и 64-битных legacy-Windows. Он публикуется как
  `XlsxUnlocker-<version>-windows7-setup.exe` и собирается с PyInstaller 5.13.1
  (последняя 5.x-версия, загрузчик которой работает на Windows 7).
- Оставить существующий `XlsxUnlocker-<version>-windows-setup.exe` для Windows 10
  и 11 (Python 3.14, 64-бит); его установщик по-прежнему требует Windows 10.
- Снизить требование проекта до Python 3.8 и сохранить совместимость исходников,
  тестов и зависимостей с Python 3.8, чтобы legacy-сборка делалась из того же кода.
- Научить проверку обновлений определять поколение Windows и предлагать
  подходящий установщик: legacy на Windows 7/8/8.1, современный на Windows 10/11,
  страницу релиза при отсутствии нужного ассета.
- Добавить CI-джобу, которая запускает тесты и собирает legacy-установщик на
  Python 3.8.10 x86; релизная джоба публикует оба установщика Windows вместе с
  Linux- и macOS-пакетами.
- Обновить README и CLAUDE.md: поддерживаемые версии Windows, предварительные
  требования Windows 7 SP1 (KB2533623 и Universal C Runtime KB2999226), шаги сборки.
- Поднять версию до 0.2.0.

## Capabilities

### New Capabilities

- `windows-compatibility`: поддерживаемые поколения Windows, два варианта
  установщика и их содержимое, совместимость исходников с Python 3.8 и выбор
  установщика по версии Windows при проверке обновлений.

### Modified Capabilities

Нет — базовое изменение `add-xlsx-protection-removal` ещё не заархивировано;
поведение описано в новой capability.

## Impact

- Код: в `update_checker.py` появляются определение версии Windows и выбор
  legacy-ассета; `test_version.py` перестаёт зависеть от `tomllib`.
- Упаковка: новый `packaging/windows/xlsx-unlocker-legacy.iss`; существующий
  `xlsx-unlocker.iss` остаётся для Windows 10/11.
- CI: в `.github/workflows/build.yml` добавляется джоба `windows-legacy`
  (Python 3.8.10 x86, PyInstaller 5.13.1); релизная джоба публикует её установщик.
- Зависимости: `pyproject.toml` требует Python >=3.8 и ограничивает dev-Pillow
  `<11` на Python 3.8; `requirements.txt` синхронизирован.
- Документация: таблица загрузки, таблица сборки в README и заметки в CLAUDE.md.
- Версия: 0.1.0 → 0.2.0.
