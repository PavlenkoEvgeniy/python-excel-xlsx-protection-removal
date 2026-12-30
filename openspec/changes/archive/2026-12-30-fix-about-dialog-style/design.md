# Design

## Context

`MainWindow.__init__()` вызывает `ttk.Style(self.root).theme_use("clam")`.
Классические `tk.Label` берут системный фон, а не фон `ttk.Frame`, поэтому на
Windows 11 вокруг логотипа и описания в About появляются прямоугольники другого
цвета. В `python-image-manipulator` используется системная тема, поэтому
`tk.Label` там сливается с фоном; в XLSX Unlocker нужно явно использовать
`ttk.Label` в тех же местах.

## Goals / Non-Goals

**Goals:**

- Окно About и диалоги сообщений имеют единый фон темы `clam` на Windows,
  macOS и Linux.
- Логотип остаётся живым, пока открыто окно.
- Сохранить покрытие тестов 100% и совместимость с Python 3.8.

**Non-Goals:**

- Менять тему `clam` или вёрстку диалогов.
- Менять `UpdateDialog`, который уже полностью построен на `ttk`.

## Decisions

### 1. `ttk.Label` вместо `tk.Label`

В `AboutDialog` логотип, название и описание создаются через `ttk.Label`; у
значка уровня в `MessageDialog` цвет задаётся опцией `foreground` вместо `fg`.
Ссылка на `PhotoImage` по-прежнему хранится в `logo.image`.

### 2. Тесты на отсутствие `tk.Label`

Тесты обходят дерево виджетов About и Message-диалогов и проверяют, что в нём
нет ни одного `tk.Label`, — так регрессия фона не вернётся.
