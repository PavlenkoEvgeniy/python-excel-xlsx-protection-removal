# windows-compatibility Specification

## Purpose

Определяет, какие поколения Windows поддерживает приложение, два варианта
установщика Windows, совместимость исходников с Python 3.8 и выбор установщика
по версии Windows при проверке обновлений.

## Requirements

### Requirement: Релизы публикуют современный и legacy-установщик Windows

Релиз с тегом SHALL публиковать `XlsxUnlocker-<version>-windows-setup.exe` для
Windows 10 и 11 (64-бит) и `XlsxUnlocker-<version>-windows7-setup.exe` для
Windows 7 SP1, 8 и 8.1. Legacy-установщик SHALL ставить 32-битный исполняемый
файл, работающий на 32- и 64-битных legacy-Windows.

#### Scenario: Сборка по тегу

- **WHEN** пушен тег `v*`
- **THEN** релиз содержит и `windows-setup.exe`, и `windows7-setup.exe`

#### Scenario: Современный установщик на legacy-Windows

- **WHEN** `windows-setup.exe` запущен на Windows 7 или 8
- **THEN** установщик отказывается работать, так как требует Windows 10

#### Scenario: Legacy-установщик на Windows 7 SP1

- **WHEN** `windows7-setup.exe` запущен на Windows 7 SP1
- **THEN** мастер установки запускается и устанавливает приложение

#### Scenario: Legacy-установщик на 32- и 64-битных Windows

- **WHEN** `windows7-setup.exe` запущен на 32- или 64-битной Windows 7 или 8
- **THEN** установленное приложение запускается и обрабатывает XLSX-файлы

### Requirement: Legacy-сборка Windows использует совместимую среду

Legacy-сборка Windows SHALL собираться на Python 3.8.10 (32-бит) и PyInstaller
5.13.1 из того же дерева исходников, что и современная сборка.

#### Scenario: CI-сборка legacy

- **WHEN** джоба `windows-legacy` запускается на теге `v*`
- **THEN** она ставит закреплённые пакеты для Python 3.8, собирает исполняемый
  файл и создаёт legacy-установщик Inno Setup

#### Scenario: Тесты на Python 3.8

- **WHEN** legacy-джоба запускает набор тестов на Python 3.8.10
- **THEN** набор проходит без синтаксиса и API новее Python 3.8

### Requirement: Проект поддерживает Python 3.8

Проект SHALL объявлять в метаданных пакета Python 3.8 или новее и SHALL
сохранять совместимость исходников и тестов с Python 3.8. На Python 3.8
разрешение dev-зависимостей SHALL выбирать Pillow ниже 11.

#### Scenario: Установка на Python 3.8

- **WHEN** проект устанавливается с Python 3.8
- **THEN** установка проходит и выбирается Pillow 10.x

#### Scenario: Установка на современном Python

- **WHEN** проект устанавливается с Python 3.9 или новее
- **THEN** выбирается последняя совместимая версия Pillow

### Requirement: Проверка обновлений предлагает установщик для поколения Windows

На Windows проверка обновлений SHALL предлагать `windows7-setup.exe` на
Windows 7, 8 и 8.1 и `windows-setup.exe` на Windows 10 и 11. Если в релизе нет
установщика для текущего поколения, ссылка SHALL вести на страницу релиза.

#### Scenario: Обновление на Windows 7 или 8

- **WHEN** проверка обновлений идёт на Windows 7, 8 или 8.1 и есть оба установщика
- **THEN** ссылка указывает на `windows7-setup.exe`

#### Scenario: Обновление на Windows 10 или 11

- **WHEN** проверка обновлений идёт на Windows 10 или 11 и есть оба установщика
- **THEN** ссылка указывает на `windows-setup.exe`

#### Scenario: Нет legacy-установщика

- **WHEN** проверка идёт на Windows 7, а в релизе только современный установщик
- **THEN** ссылка ведёт на страницу релиза

### Requirement: Документация описывает требования legacy-Windows

README SHALL указывать поддерживаемые версии Windows, какой установщик скачивать
для каждой, и что Windows 7 SP1 требует KB2533623 и Universal C Runtime
(KB2999226).

#### Scenario: Требования Windows 7 описаны

- **WHEN** пользователь читает раздел загрузки README
- **THEN** там перечислены обновления Windows 7 SP1 и выбор установщика
