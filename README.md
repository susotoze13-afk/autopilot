# Autopilot

**Autopilot** — агентский навык и CLI для сборки продукта «под ключ» в одном диалоге: от продиктованной идеи до работающего проекта с кодом, ревью и приёмкой.

Вы говорите агенту, что нужно построить, — Autopilot сам превращает ваши слова в пронумерованный список требований, спецификацию и план тасков, раздаёт таски субагентам, проводит ревью и проверяет результат по тому же брифу. Согласовывать каждый этап и читать спецификации не нужно, если вы этого не хотите: режим работы и глубина проработки настраиваются одной фразой в чате.

Репозиторий: <https://github.com/susotoze13-afk/autopilot>

## Что внутри

- **Навык `/autopilot`** (`SKILL.md`, `phases/`, `prompts/`, `tools/`) — правила, по которым агент ведёт сборку: от брифа до приёмки.
- **Команда `ap`** — инициализация прогона в любом проекте, установка навыка, учёт этапов, тасков и гейтов, живой дашборд.
- **Живой дашборд** `.autopilot/dashboard.html` — этапы, прогресс, время, что осталось. Обновляется сам, пока идёт сборка.

## Требования

- Python **3.11+** (проверено на 3.13);
- `pip` и `git`, доступные из терминала;
- агент, который видит навыки из `.agents/skills/` (например, Claude Code, OpenCode, Codex);
- Windows, macOS или Linux.

## Установка

### Из GitHub одной командой

```bash
pip install git+https://github.com/susotoze13-afk/autopilot.git
```

Проверьте, что команда появилась:

```bash
ap --version
```

Если команда `ap` не найдена, используйте `python -m autopilot --version` — это тот же CLI.

### Из клона репозитория (для разработки)

```bash
git clone https://github.com/susotoze13-afk/autopilot.git
cd autopilot
pip install -e .
```

### Если установка не удалась

| Что вы видите | Причина | Что сделать |
|---|---|---|
| `'git' is not recognized`, `git: command not found` | Git не установлен или не добавлен в `PATH` | Установите Git, перезапустите терминал, проверьте `git --version`. |
| `fatal: repository 'https://github.com/susotoze13-afk/autopilot.git' not found`, `Repository not found`, `404` | Опечатка в URL, нет доступа к репозиторию или нет сети | Проверьте URL в браузере, проверьте прокси/VPN. Убедитесь, что репозиторий публичный и открывается без входа. |
| `Could not find a version that satisfies the requirement`, `No matching distribution found` | Старый `pip` или он не смог обратиться к git | Обновите pip: `python -m pip install --upgrade pip`, затем повторите установку. Проверьте, что `git --version` работает в этом же терминале. |
| `error: externally-managed-environment` | Системный Python запрещает установку пакетов в себя (PEP 668) | Создайте виртуальное окружение: `python -m venv .venv`, активируйте его (Windows: `.venv\Scripts\activate`, macOS/Linux: `source .venv/bin/activate`) и повторите установку. |
| `Permission denied`, `Access is denied` | Нет прав на запись в системную папку Python | Установите в пользовательское окружение: `pip install --user git+https://github.com/susotoze13-afk/autopilot.git`, либо используйте виртуальное окружение. |
| `requires-python`, `metadata-generation-failed`, `BackendUnavailable` | Python младше 3.11 или устарел `pip` | Проверьте `python --version` (нужен 3.11+), обновите `pip`. |
| `CERTIFICATE_VERIFY_FAILED`, таймаут, ошибка прокси | Закрытая сеть или прокси | Настройте прокси для `pip` (`HTTPS_PROXY`) или повторите установку в сети с доступом к GitHub. |
| `'ap' is not recognized`, `ap: command not found` | Пакет установлен, но папка скриптов Python не в `PATH` | Используйте `python -m autopilot <команда>` или добавьте в `PATH` папку `Scripts` (Windows) / `bin` (macOS и Linux) вашего Python. |

Если ошибка не из таблицы — запустите установку с `-v`, прочитайте последние строки вывода и приложите их (без секретов) к issue в репозитории.

## Быстрый старт

1. Перейдите в папку проекта, где хотите вести сборку, и установите навык:

   ```bash
   cd путь-к-вашему-проекту
   ap install-skill
   ```

   Навык копируется в `.agents/skills/autopilot`. С флагом `--global` — в `~/.agents/skills/autopilot`, чтобы он был доступен во всех проектах:

   ```bash
   ap install-skill --global
   ```

2. Откройте чат агента в папке проекта и вызовите навык:

   ```text
   /autopilot
   ```

   Можно сразу задать режим, глубину и задачу:

   ```text
   /autopilot full deep телеграм-бот для заявок на ремонт
   ```

   `/autopilot` без слов продолжает прерванный прогон.

3. Навык сам подготовит прогон: создаст `.autopilot/`, `state.js`, `ap.py`, папку прогона с `tickets/` и дашборд, а при необходимости — `.gitignore`, `AGENTS.md` и `CLAUDE.md`. Существующие `AGENTS.md` и `CLAUDE.md` без служебных маркеров не перезаписываются.

4. Агент сам проведёт сборку: требования → спецификация → план → разработка → ревью → приёмка. Дашборд откроется сам; его также можно открыть двойным кликом по `.autopilot/dashboard.html`.

Подробное руководство — в [docs/USAGE.md](docs/USAGE.md).

## Команды

Полный список — в [docs/USAGE.md](docs/USAGE.md#команды-ap). Коротко:

| Команда | Что делает |
|---|---|
| `ap --help`, `ap --version` | Справка и версия |
| `ap install-skill [--global]` | Копирует навык в `.agents/skills/autopilot` проекта или в `~/.agents/skills/autopilot` |
| `ap init --slug <slug> --title "<название>"` | Создаёт прогон в текущем проекте: `.autopilot/`, `state.js`, `ap.py`, папку прогона, `dashboard.html` и `index.html`; обычно его вызывает навык `/autopilot` |
| `ap stage <этап> [start / done / skip / fail]` | Отмечает этап прогона: `preflight`, `manifest`, `briefing`, `spec`, `plan`, `build`, `review`, `final` |
| `ap ticket <id…> start / review / repair / done / fail / retry / reset` | Отмечает состояние таска |
| `ap tickets` | Публикует таски из файлов `tickets/*.md` |
| `ap check-plan` | Проверяет трассу «требование ↔ таск» — гейт G3 |
| `ap set tier=T2 baseCommit=<sha>` | Записывает скалярные поля состояния |
| `ap add <список> "…"` | Добавляет запись в `concerns`, `additions`, `report` или `debt.*` |
| `ap coverage …`, `ap blind …` | Фиксируют результаты гейтов G2 и G4 |
| `ap ask <вид> --note "…"`, `ap answered` | Отмечают ожидание ответа пользователя и его окончание |
| `ap finish --result "…"` | Сдаёт прогон |
| `ap reopen`, `ap commits` | Возвращает сданный прогон в работу / проверяет коммиты сданных тасков |

Вместо `ap` везде можно писать `python -m autopilot`.

## Структура `.autopilot/`

```text
.autopilot/
├── 2026-12-20-my-project--wip/     папка одного прогона; суффикс --wip снимается при сдаче
│   ├── 2026-12-20-brief.md         ваш бриф слово в слово; позже — «Дополнения»
│   ├── manifest.md                 требования, их статусы и основания
│   ├── spec.md                     спецификация
│   ├── interfaces.md               границы, правила проекта и то, что уже построено
│   ├── tickets/NN-<slug>.md        таски, на которые разбита сборка
│   ├── notes.md                    заметки по существующему коду (если код уже был)
│   ├── reference.md                на что должно быть похоже (если дали примеры)
│   ├── carried.md                  что осталось с прошлой сборки
│   └── memory-proposal.md          что предлагается добавить в память проекта
├── README.md                       как читать эту папку и реестр прогонов
├── PROGRESS.md                     что осталось после последней сборки
├── state.js                        состояние прогона — пишет только ap, руками не править
├── ap.py                           инструмент прогона
├── dashboard.html                  живой дашборд
├── index.html                      то же, что dashboard.html, под другим именем
└── serve.pid, serve.log            служебные файлы локального сервера (не коммитятся)
```

- `.autopilot/` коммитится в git — это запись о том, что обещали и что сделали.
- Служебные файлы `serve.*` добавляются в `.gitignore` автоматически.
- `state.js` не редактируют вручную: каждое событие прогона — один вызов `ap`.

## Документация

- [docs/USAGE.md](docs/USAGE.md) — подробное руководство: режимы `full` / `semi` / `interview` / `manual`, глубина `strict` / `normal` / `deep`, гейты G1–G4, все команды `ap`, структура `.autopilot/` и дашборд.

## Лицензия

Проект распространяется под лицензией **MIT**. Текст лицензии — в файле [LICENSE](LICENSE).
