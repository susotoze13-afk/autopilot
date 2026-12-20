# Манифест требований

Источник: `2026-12-20-brief.md`. Строку из этого списка может снять **только пользователь**.

| ID | Из брифа (дословно) | Статус | Основание | Где |
|----|---------------------|--------|-----------|-----|
| R01 | «оформи и опубликуй autopilot в репозитории на github» | done | ASSUMPTION — принято за пользователя: репозиторий `autopilot` на GitHub, публичный | spec §1, §3 → T03, T04 → da45e1b |
| R02 | «другие продакты могли себе устанавливать» | done | ASSUMPTION — принято за пользователя: установка через `pip install git+https://github.com/…/autopilot.git` или `pip install -e .` после клонирования | spec §3 → T01, T02, T04 → da45e1b |
| R03 | «использоваить этот набор агентсчких скиллов» | done | ASSUMPTION — принято за пользователя: CLI `ap`/`python -m autopilot` для запуска прогона в любом проекте | spec §3 → T01, T02, T04 → da45e1b |
| R04i | *(подразумевается)* репозиторий содержит документацию по установке | done | ASSUMPTION — принято за пользователя: README.md с разделом Installation | spec §3 → T03 → 49e16cb |
| R05i | *(подразумевается)* репозиторий содержит инструкции по использованию | done | ASSUMPTION — принято за пользователя: README.md + docs/USAGE.md с примерами | spec §3 → T03 → 49e16cb |
| R06i | *(подразумевается)* лицензия и условия использования понятны | done | ASSUMPTION — принято за пользователя: MIT LICENSE + упоминание в README | spec §3 → T03 → 49e16cb |

## Product-Engineering routing

- Stack: `unknown`
- Work: release · T2 · UI no · users no · payments no · production yes · risk high
- Phase 3: none (docs/release, no UI)
- Phase 4: `delegation` (packaging and docs can be delegated), `test-harness` (tests for CLI/packaging)
- Phase 6: `code-review` + `independent-review` (public release)
- Phase 8: `release-gate` + `static-audit` (first public release)
- Reason: публикация агентских навыков в публичном репозитории — высокий риск из-за видимости; нужна независимая проверка перед релизом.
- Override: none
- Override reason: —
