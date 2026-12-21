# Linear Issue Maker — Архитектура

Alfred workflow для быстрого создания задач в Linear через командную строку.

## Структура проекта

```
useful/alfred/linear-issue-maker/
├── Linear Issue Maker.alfredworkflow   # Готовый workflow (zip-архив)
├── README.md                           # Документация для пользователя
├── ARCHITECTURE.md                     # Этот файл
└── src/
    ├── main.py                         # Основная логика (Python)
    └── info.plist                      # Конфиг Alfred workflow
```

## Ключевые файлы

### `src/main.py`

Основной скрипт. Содержит:

| Функция | Описание |
|---------|----------|
| `_parse_priority(raw)` | Парсит флаг приоритета (`-u`, `-h`, `-m`, `-l`) → число 1-4 |
| `_parse_query(raw)` | Парсит всю строку: выделяет title, priority, state, team |
| `create_issue(...)` | Отправляет GraphQL запрос в Linear API |
| `main(raw_query)` | Точка входа |

**Паттерн парсинга флагов:**
```python
# Флаги ищутся с конца строки регуляркой: \s+-([a-zA-Z]+)\s*$
# Порядок флагов не важен, можно комбинировать: "task -u -b -mb"
```

### `src/info.plist`

XML-конфиг Alfred. Содержит:
- Переменные окружения (`userconfigurationconfig`)
- Связи между элементами workflow
- Скрипты и условия

## Переменные окружения

### Обязательные
| Переменная | Описание |
|------------|----------|
| `API_KEY` | Linear API ключ |
| `TEAM_ID` | UUID команды по умолчанию |

### Статусы Sasha
| Переменная | Флаг |
|------------|------|
| `STATE_ID` | (без флага) → Triage |
| `BACKLOG_STATE_ID` | `-b` |
| `TODO_STATE_ID` | `-t` |
| `IN_PROGRESS_STATE_ID` | `-ip` |
| `DONE_STATE_ID` | `-d` |

### Meatbags команда
| Переменная | Описание |
|------------|----------|
| `MEATBAGS_TEAM_ID` | UUID команды |
| `MB_BACKLOG_STATE_ID` | Backlog (дефолт для `-mb`) |
| `MB_TODO_STATE_ID` | Todo |
| `MB_IN_PROGRESS_STATE_ID` | In Progress |
| `MB_DONE_STATE_ID` | Done |

## Как добавить новую команду

1. Добавить флаг в `TEAM_FLAGS`:
   ```python
   TEAM_FLAGS = {
       "mb": "MEATBAGS",
       "newteam": "NEWTEAM",  # ← добавить
   }
   ```

2. Загрузить переменные окружения:
   ```python
   NEWTEAM_TEAM_ID = os.environ.get("NEWTEAM_TEAM_ID", "").strip()
   NEWTEAM_BACKLOG_STATE_ID = os.environ.get("NT_BACKLOG_STATE_ID", "").strip()
   # ... остальные статусы
   ```

3. Добавить конфиг команды в `TEAMS`:
   ```python
   TEAMS = {
       "NEWTEAM": {
           "team_id": NEWTEAM_TEAM_ID,
           "default_state": NEWTEAM_BACKLOG_STATE_ID,
           "states": { ... }
       }
   }
   ```

4. Добавить переменные в `info.plist` через PlistBuddy или вручную в Alfred.

## Как добавить новый флаг статуса

1. Добавить в `STATE_FLAGS`:
   ```python
   STATE_FLAGS = {
       "review": "REVIEW",  # ← новый флаг -review
   }
   ```

2. Добавить UUID в конфиги команд (`TEAMS[team]["states"]`)

## Сборка workflow

```bash
cd /Users/alxscrm/Cursor/useful/alfred/linear-issue-maker/src

# Скопировать зависимости (requests, certifi, urllib3, etc.)
# Они уже есть в /tmp/linear-workflow/

# Собрать архив
cd /tmp/linear-workflow
zip -r "../Linear Issue Maker.alfredworkflow" . -x "*.DS_Store" -x "*__pycache__*"
```

## Получение UUID

Через Linear MCP:
```
mcp_linear-work_list_teams          # список команд
mcp_linear-work_list_issue_statuses # статусы команды
```

Или в Linear: `Cmd+K` → "Copy Model UUID"

## Зависимости (bundled)

- `requests` — HTTP клиент
- `certifi` — SSL сертификаты
- `urllib3` — HTTP библиотека
- `charset_normalizer`, `idna` — кодировки
