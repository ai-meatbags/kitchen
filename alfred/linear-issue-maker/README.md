# Linear Issue Maker

Alfred workflow для быстрого создания задач в [Linear](https://linear.app).

## Установка

1. Скачайте `Linear Issue Maker.alfredworkflow`
2. Дважды кликните для установки в Alfred
3. Настройте переменные (см. ниже)

## Настройка

### Обязательные переменные

| Переменная | Описание |
|------------|----------|
| `API_KEY` | API-ключ Linear. [Получить здесь](https://linear.app/settings/api) |
| `TEAM_ID` | UUID команды по умолчанию (Sasha) |

### Статусы Sasha (по умолчанию)

| Переменная | Описание |
|------------|----------|
| `STATE_ID` | Triage (по умолчанию, без флага) |
| `BACKLOG_STATE_ID` | Backlog (`-b`) |
| `TODO_STATE_ID` | Todo (`-t`) |
| `IN_PROGRESS_STATE_ID` | In Progress (`-ip`) |
| `DONE_STATE_ID` | Done (`-d`) |

### Meatbags команда

| Переменная | Описание |
|------------|----------|
| `MEATBAGS_TEAM_ID` | UUID команды Meatbags |
| `MB_BACKLOG_STATE_ID` | Backlog (по умолчанию для `-mb`) |
| `MB_TODO_STATE_ID` | Todo |
| `MB_IN_PROGRESS_STATE_ID` | In Progress |
| `MB_DONE_STATE_ID` | Done |

## Использование

Alfred → `li` → текст задачи → флаги

### Флаги команд

| Флаг | Команда | Дефолтный статус |
|------|---------|------------------|
| (без флага) | Sasha | Triage |
| `-sas` | Sasha | Triage |
| `-mb` | Meatbags | Backlog |

### Флаги статусов

| Флаг | Статус |
|------|--------|
| `-b` | Backlog |
| `-t` | Todo |
| `-ip` | In Progress |
| `-d` | Done |

### Флаги приоритета

| Флаг | Приоритет |
|------|-----------|
| `-u` | Urgent |
| `-h` | High |
| `-m` | Medium |
| `-l` | Low |

### Примеры

```
li Fix login bug            # → Sasha / Triage
li Fix login bug -b         # → Sasha / Backlog
li Add tests -t             # → Sasha / Todo
li Client task -mb          # → Meatbags / Backlog (default)
li Client task -mb -t       # → Meatbags / Todo
li Urgent fix -mb -u -ip    # → Meatbags / In Progress + Urgent
```

## UUID для настройки

### Sasha
| Статус | UUID |
|--------|------|
| Triage | `23ee37be-c03c-445b-ade4-b9e5e7029fef` |
| Backlog | `b7c9a2fc-4b3c-4792-aaf5-eae0834ef5c0` |
| Todo | `307a7e1b-7a5d-49e9-9280-88b954c74763` |
| In Progress | `c29b665a-f5fd-4431-bd8b-001428ad264f` |
| Done | `0608aaa6-385b-4f3c-bd58-24dc554267bb` |

### Meatbags
| Статус | UUID |
|--------|------|
| Team ID | `f0e8c628-7174-49f6-8509-04d756b7bdfd` |
| Backlog | `8c9c45af-2477-4fbc-993c-f6400aecda48` |
| Todo | `ab01b295-cb43-4957-9e57-1b15f06581cc` |
| In Progress | `4911cf43-b0e7-47ad-8a05-750d5043df4a` |
| Done | `ab1d12a4-f4ea-4359-a55a-ac7b30150cd3` |

## Лицензия

MIT
