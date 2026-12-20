window.STATE =
{
  "version": 2,
  "slug": "autopilot",
  "dir": "2026-12-20-autopilot",
  "title": "Autopilot — агентские навыки для product-разработки",
  "mode": "full",
  "depth": "normal",
  "tier": "T2",
  "briefFile": "2026-12-20-brief.md",
  "memoryFile": "AGENTS.md",
  "memoryOwner": "autopilot",
  "skillDir": "C:/Users/1/.agents/skills/autopilot",
  "baseCommit": "83b89fa",
  "startedAt": "2026-12-20T20:01:28+03:00",
  "updatedAt": "2026-12-20T20:49:40+03:00",
  "finishedAt": "2026-12-20T20:49:40+03:00",
  "stages": [
    {
      "id": "preflight",
      "status": "done",
      "startedAt": "2026-12-20T20:01:28+03:00",
      "finishedAt": "2026-12-20T20:01:58+03:00"
    },
    {
      "id": "manifest",
      "status": "done",
      "startedAt": "2026-12-20T20:01:58+03:00",
      "finishedAt": "2026-12-20T20:02:40+03:00"
    },
    {
      "id": "briefing",
      "status": "skipped",
      "startedAt": "2026-12-20T20:02:16+03:00",
      "finishedAt": "2026-12-20T20:02:16+03:00",
      "note": "полный автомат — самобрифинг"
    },
    {
      "id": "spec",
      "status": "done",
      "startedAt": "2026-12-20T20:02:40+03:00",
      "finishedAt": "2026-12-20T20:06:29+03:00"
    },
    {
      "id": "plan",
      "status": "done",
      "startedAt": "2026-12-20T20:06:29+03:00",
      "finishedAt": "2026-12-20T20:07:05+03:00"
    },
    {
      "id": "build",
      "status": "done",
      "startedAt": "2026-12-20T20:07:05+03:00",
      "finishedAt": "2026-12-20T20:21:47+03:00"
    },
    {
      "id": "review",
      "status": "done",
      "startedAt": "2026-12-20T20:21:47+03:00",
      "finishedAt": "2026-12-20T20:42:44+03:00"
    },
    {
      "id": "final",
      "status": "done",
      "startedAt": "2026-12-20T20:42:44+03:00",
      "finishedAt": "2026-12-20T20:49:40+03:00"
    }
  ],
  "requirements": {
    "total": 6,
    "done": 6,
    "inTicket": 0,
    "inSpec": 0,
    "placeholder": 0,
    "deferred": 0,
    "dropped": 0
  },
  "tickets": [
    {
      "id": "01",
      "title": "Каркас Python-пакета и CLI",
      "requirements": [
        "R02",
        "R02.1",
        "R03",
        "R03.1"
      ],
      "blockedBy": [],
      "wave": 1,
      "zone": [
        "autopilot/",
        "tests/",
        "pyproject.toml"
      ],
      "review": "да — фундамент",
      "model": "сильная",
      "status": "done",
      "startedAt": "2026-12-20T20:07:11+03:00",
      "finishedAt": "2026-12-20T20:12:31+03:00",
      "retries": 0,
      "repairs": 0,
      "tests": {
        "passed": 24,
        "failed": 0
      },
      "commit": "b2af946"
    },
    {
      "id": "02",
      "title": "Установка агентского навыка",
      "requirements": [
        "R02",
        "R03"
      ],
      "blockedBy": [
        "01"
      ],
      "wave": 2,
      "zone": [
        "autopilot/install.py",
        "autopilot/data/",
        "tests/test_install.py"
      ],
      "review": "нет",
      "model": "обычная",
      "status": "done",
      "startedAt": "2026-12-20T20:12:34+03:00",
      "finishedAt": "2026-12-20T20:13:52+03:00",
      "retries": 0,
      "repairs": 0,
      "tests": {
        "passed": 28,
        "failed": 0
      },
      "commit": "2fbcdcd"
    },
    {
      "id": "03",
      "title": "Документация, установка и лицензия",
      "requirements": [
        "R01",
        "R04i",
        "R05i",
        "R06i"
      ],
      "blockedBy": [],
      "wave": 1,
      "zone": [
        "README.md",
        "docs/",
        "LICENSE"
      ],
      "review": "нет",
      "model": "обычная",
      "status": "done",
      "startedAt": "2026-12-20T20:07:11+03:00",
      "finishedAt": "2026-12-20T20:09:29+03:00",
      "retries": 0,
      "repairs": 0,
      "tests": {
        "passed": 24,
        "failed": 0
      },
      "commit": "49e16cb"
    },
    {
      "id": "04",
      "title": "Публикация репозитория на GitHub",
      "requirements": [
        "R01",
        "R01.1",
        "R02",
        "R03"
      ],
      "blockedBy": [
        "01",
        "02",
        "03"
      ],
      "wave": 3,
      "zone": [
        "scripts/",
        "CHANGELOG.md"
      ],
      "review": "да — риск (публичный релиз)",
      "model": "сильная",
      "status": "done",
      "startedAt": "2026-12-20T20:13:58+03:00",
      "finishedAt": "2026-12-20T20:21:44+03:00",
      "retries": 0,
      "repairs": 1,
      "repairFindings": [
        "publish.ps1: локальные проверки до gh repo create; отказ при грязном дереве/секретах; CHANGELOG: убрать ссылку на несуществующий тег"
      ],
      "tests": {
        "passed": 28,
        "failed": 0
      },
      "commit": "da45e1b"
    },
    {
      "id": "F1",
      "title": "Безопасная запись снимка состояния в дашборд",
      "requirements": [
        "R03"
      ],
      "blockedBy": [],
      "wave": 4,
      "zone": [
        "autopilot/server.py",
        "tests/"
      ],
      "review": "да — ремонт ветки",
      "model": "сильная",
      "status": "done",
      "startedAt": "2026-12-20T20:24:02+03:00",
      "finishedAt": "2026-12-20T20:27:04+03:00",
      "retries": 0,
      "repairs": 0,
      "tests": {
        "passed": 31,
        "failed": 0
      },
      "commit": "0b6ef04"
    },
    {
      "id": "F2",
      "title": "Исправления независимого ревью",
      "requirements": [
        "R01",
        "R02",
        "R03",
        "R04i",
        "R05i"
      ],
      "blockedBy": [],
      "wave": 5,
      "zone": [
        "autopilot/",
        "README.md",
        "docs/",
        "tests/"
      ],
      "review": "да — ремонт ветки",
      "model": "сильная",
      "status": "done",
      "startedAt": "2026-12-20T20:31:12+03:00",
      "finishedAt": "2026-12-20T20:37:48+03:00",
      "retries": 0,
      "repairs": 0,
      "tests": {
        "passed": 39,
        "failed": 0
      },
      "commit": "150e587"
    },
    {
      "id": "F3",
      "title": "Один dashboard-template.html в установленном навыке",
      "requirements": [
        "R02",
        "R03"
      ],
      "blockedBy": [],
      "wave": 6,
      "zone": [
        "autopilot/install.py",
        "tests/"
      ],
      "review": "да — ремонт ветки",
      "model": "сильная",
      "status": "done",
      "retries": 0,
      "repairs": 0,
      "startedAt": "2026-12-20T20:39:47+03:00",
      "finishedAt": "2026-12-20T20:41:54+03:00",
      "tests": {
        "passed": 40,
        "failed": 0
      },
      "commit": "7ce2a6e"
    }
  ],
  "tests": {
    "passed": 40,
    "failed": 0
  },
  "debt": {
    "placeholders": [],
    "assumptions": [
      "репозиторий называется autopilot и публикуется публично на GitHub",
      "установка через pip install git+https://… или pip install -e .",
      "лицензия MIT"
    ],
    "emptyEnv": []
  },
  "additions": [],
  "coverage": {
    "found": 4,
    "fixed": 4,
    "deferred": 0,
    "items": []
  },
  "concerns": [
    "tests/test_state_module.py:14 — тавтологичная проверка rev: save() мутирует loaded, сравнивать с rev до save()",
    "autopilot/cli.py:72-88 — parse_args для флага без значения съедает следующий позиционный аргумент",
    "autopilot/server.py:48-52 — маркер /*STATE-END*/ в payload ломает dashboard.html",
    "autopilot/cli.py:12, autopilot/ap.py:13-20 — неиспользуемые импорты",
    "tests/test_review_fixes.py:167-171 — тест держится за дословные английские фразы в прозе фаз",
    "tests/test_review_fixes.py:107-142 — фейковый urlopen не проверяет фактический URL запроса"
  ],
  "blind": {
    "checked": 4,
    "matched": 4,
    "mismatches": []
  },
  "beats": [
    "2026-12-20T20:01:28+03:00",
    "2026-12-20T20:01:57+03:00",
    "2026-12-20T20:01:58+03:00",
    "2026-12-20T20:02:16+03:00",
    "2026-12-20T20:02:32+03:00",
    "2026-12-20T20:02:33+03:00",
    "2026-12-20T20:02:40+03:00",
    "2026-12-20T20:06:17+03:00",
    "2026-12-20T20:06:28+03:00",
    "2026-12-20T20:06:29+03:00",
    "2026-12-20T20:06:42+03:00",
    "2026-12-20T20:06:43+03:00",
    "2026-12-20T20:07:04+03:00",
    "2026-12-20T20:07:05+03:00",
    "2026-12-20T20:07:11+03:00",
    "2026-12-20T20:09:29+03:00",
    "2026-12-20T20:11:19+03:00",
    "2026-12-20T20:12:31+03:00",
    "2026-12-20T20:12:34+03:00",
    "2026-12-20T20:13:52+03:00",
    "2026-12-20T20:13:58+03:00",
    "2026-12-20T20:15:59+03:00",
    "2026-12-20T20:16:49+03:00",
    "2026-12-20T20:21:44+03:00",
    "2026-12-20T20:21:47+03:00",
    "2026-12-20T20:23:55+03:00",
    "2026-12-20T20:24:01+03:00",
    "2026-12-20T20:24:02+03:00",
    "2026-12-20T20:26:25+03:00",
    "2026-12-20T20:27:04+03:00",
    "2026-12-20T20:31:11+03:00",
    "2026-12-20T20:31:12+03:00",
    "2026-12-20T20:35:42+03:00",
    "2026-12-20T20:37:48+03:00",
    "2026-12-20T20:39:46+03:00",
    "2026-12-20T20:39:47+03:00",
    "2026-12-20T20:41:10+03:00",
    "2026-12-20T20:41:54+03:00",
    "2026-12-20T20:42:44+03:00",
    "2026-12-20T20:48:17+03:00",
    "2026-12-20T20:48:18+03:00",
    "2026-12-20T20:49:40+03:00"
  ],
  "rev": 50,
  "waiting": null,
  "waits": [],
  "log": [
    {
      "t": "2026-12-20T20:01:28+03:00",
      "k": "init"
    },
    {
      "t": "2026-12-20T20:01:58+03:00",
      "k": "stage",
      "id": "manifest",
      "act": "start"
    },
    {
      "t": "2026-12-20T20:02:16+03:00",
      "k": "stage",
      "id": "briefing",
      "act": "skip",
      "note": "полный автомат — самобрифинг"
    },
    {
      "t": "2026-12-20T20:02:32+03:00",
      "k": "add",
      "key": "debt.assumptions",
      "n": 1
    },
    {
      "t": "2026-12-20T20:02:32+03:00",
      "k": "add",
      "key": "debt.assumptions",
      "n": 1
    },
    {
      "t": "2026-12-20T20:02:33+03:00",
      "k": "add",
      "key": "debt.assumptions",
      "n": 1
    },
    {
      "t": "2026-12-20T20:02:40+03:00",
      "k": "gate",
      "g": "G1",
      "ok": true,
      "open": 0,
      "total": 6
    },
    {
      "t": "2026-12-20T20:02:40+03:00",
      "k": "stage",
      "id": "spec",
      "act": "start"
    },
    {
      "t": "2026-12-20T20:06:17+03:00",
      "k": "gate",
      "g": "G2",
      "ok": true,
      "found": 4,
      "fixed": 4,
      "deferred": 0
    },
    {
      "t": "2026-12-20T20:06:28+03:00",
      "k": "tier",
      "v": "T2"
    },
    {
      "t": "2026-12-20T20:06:29+03:00",
      "k": "stage",
      "id": "plan",
      "act": "start"
    },
    {
      "t": "2026-12-20T20:06:42+03:00",
      "k": "tickets",
      "n": 4
    },
    {
      "t": "2026-12-20T20:06:43+03:00",
      "k": "gate",
      "g": "G3",
      "ok": true,
      "problems": 0
    },
    {
      "t": "2026-12-20T20:07:05+03:00",
      "k": "stage",
      "id": "build",
      "act": "start"
    },
    {
      "t": "2026-12-20T20:07:11+03:00",
      "k": "ticket",
      "ids": [
        "01",
        "03"
      ],
      "act": "start"
    },
    {
      "t": "2026-12-20T20:09:29+03:00",
      "k": "ticket",
      "ids": [
        "03"
      ],
      "act": "done",
      "tests": {
        "passed": 24,
        "failed": 0
      }
    },
    {
      "t": "2026-12-20T20:11:19+03:00",
      "k": "ticket",
      "ids": [
        "01"
      ],
      "act": "review"
    },
    {
      "t": "2026-12-20T20:12:31+03:00",
      "k": "add",
      "key": "concerns",
      "n": 4
    },
    {
      "t": "2026-12-20T20:12:31+03:00",
      "k": "ticket",
      "ids": [
        "01"
      ],
      "act": "done",
      "tests": {
        "passed": 24,
        "failed": 0
      }
    },
    {
      "t": "2026-12-20T20:12:34+03:00",
      "k": "ticket",
      "ids": [
        "02"
      ],
      "act": "start"
    },
    {
      "t": "2026-12-20T20:13:52+03:00",
      "k": "ticket",
      "ids": [
        "02"
      ],
      "act": "done",
      "tests": {
        "passed": 28,
        "failed": 0
      }
    },
    {
      "t": "2026-12-20T20:13:58+03:00",
      "k": "ticket",
      "ids": [
        "04"
      ],
      "act": "start"
    },
    {
      "t": "2026-12-20T20:15:59+03:00",
      "k": "ticket",
      "ids": [
        "04"
      ],
      "act": "review"
    },
    {
      "t": "2026-12-20T20:16:49+03:00",
      "k": "ticket",
      "ids": [
        "04"
      ],
      "act": "repair",
      "note": "publish.ps1: локальные проверки до gh repo create; отказ при грязном дереве/секретах; CHANGELOG: убрать ссылку на несуществующий тег"
    },
    {
      "t": "2026-12-20T20:21:44+03:00",
      "k": "ticket",
      "ids": [
        "04"
      ],
      "act": "done",
      "tests": {
        "passed": 28,
        "failed": 0
      }
    },
    {
      "t": "2026-12-20T20:21:47+03:00",
      "k": "stage",
      "id": "review",
      "act": "start"
    },
    {
      "t": "2026-12-20T20:23:55+03:00",
      "k": "add",
      "key": "report",
      "n": 7
    },
    {
      "t": "2026-12-20T20:24:01+03:00",
      "k": "tickets",
      "n": 5
    },
    {
      "t": "2026-12-20T20:24:01+03:00",
      "k": "gate",
      "g": "G3",
      "ok": true,
      "problems": 0
    },
    {
      "t": "2026-12-20T20:24:02+03:00",
      "k": "ticket",
      "ids": [
        "F1"
      ],
      "act": "start"
    },
    {
      "t": "2026-12-20T20:26:25+03:00",
      "k": "ticket",
      "ids": [
        "F1"
      ],
      "act": "review"
    },
    {
      "t": "2026-12-20T20:27:04+03:00",
      "k": "ticket",
      "ids": [
        "F1"
      ],
      "act": "done",
      "tests": {
        "passed": 31,
        "failed": 0
      }
    },
    {
      "t": "2026-12-20T20:31:11+03:00",
      "k": "tickets",
      "n": 6
    },
    {
      "t": "2026-12-20T20:31:12+03:00",
      "k": "gate",
      "g": "G3",
      "ok": true,
      "problems": 0
    },
    {
      "t": "2026-12-20T20:31:12+03:00",
      "k": "ticket",
      "ids": [
        "F2"
      ],
      "act": "start"
    },
    {
      "t": "2026-12-20T20:35:42+03:00",
      "k": "ticket",
      "ids": [
        "F2"
      ],
      "act": "review"
    },
    {
      "t": "2026-12-20T20:37:48+03:00",
      "k": "add",
      "key": "concerns",
      "n": 2
    },
    {
      "t": "2026-12-20T20:37:48+03:00",
      "k": "ticket",
      "ids": [
        "F2"
      ],
      "act": "done",
      "tests": {
        "passed": 39,
        "failed": 0
      }
    },
    {
      "t": "2026-12-20T20:39:46+03:00",
      "k": "tickets",
      "n": 7
    },
    {
      "t": "2026-12-20T20:39:46+03:00",
      "k": "gate",
      "g": "G3",
      "ok": true,
      "problems": 0
    },
    {
      "t": "2026-12-20T20:39:47+03:00",
      "k": "ticket",
      "ids": [
        "F3"
      ],
      "act": "start"
    },
    {
      "t": "2026-12-20T20:41:10+03:00",
      "k": "ticket",
      "ids": [
        "F3"
      ],
      "act": "review"
    },
    {
      "t": "2026-12-20T20:41:54+03:00",
      "k": "ticket",
      "ids": [
        "F3"
      ],
      "act": "done",
      "tests": {
        "passed": 40,
        "failed": 0
      }
    },
    {
      "t": "2026-12-20T20:42:44+03:00",
      "k": "stage",
      "id": "final",
      "act": "start"
    },
    {
      "t": "2026-12-20T20:48:17+03:00",
      "k": "gate",
      "g": "G4",
      "ok": true,
      "checked": 4,
      "matched": 4
    },
    {
      "t": "2026-12-20T20:48:18+03:00",
      "k": "add",
      "key": "report",
      "n": 1
    },
    {
      "t": "2026-12-20T20:49:40+03:00",
      "k": "tests",
      "passed": 40,
      "failed": 0
    },
    {
      "t": "2026-12-20T20:49:40+03:00",
      "k": "finish",
      "result": "Публичный репозиторий susotoze13-afk/autopilot с Python-пакетом, CLI ap, навыком /autopilot, документацией и лицензией MIT"
    }
  ],
  "reqList": [
    {
      "id": "R01",
      "text": "«оформи и опубликуй autopilot в репозитории на github»",
      "status": "done"
    },
    {
      "id": "R02",
      "text": "«другие продакты могли себе устанавливать»",
      "status": "done"
    },
    {
      "id": "R03",
      "text": "«использоваить этот набор агентсчких скиллов»",
      "status": "done"
    },
    {
      "id": "R04i",
      "text": "(подразумевается) репозиторий содержит документацию по установке",
      "status": "done"
    },
    {
      "id": "R05i",
      "text": "(подразумевается) репозиторий содержит инструкции по использованию",
      "status": "done"
    },
    {
      "id": "R06i",
      "text": "(подразумевается) лицензия и условия использования понятны",
      "status": "done"
    }
  ],
  "gates": {
    "G1": {
      "ok": true,
      "at": "2026-12-20T20:02:40+03:00",
      "open": 0,
      "total": 6
    },
    "G2": {
      "ok": true,
      "at": "2026-12-20T20:06:17+03:00",
      "found": 4,
      "fixed": 4,
      "deferred": 0
    },
    "G3": {
      "ok": true,
      "at": "2026-12-20T20:39:46+03:00",
      "problems": 0
    },
    "G4": {
      "ok": true,
      "at": "2026-12-20T20:48:17+03:00",
      "checked": 4,
      "matched": 4
    }
  },
  "result": "Публичный репозиторий susotoze13-afk/autopilot с Python-пакетом, CLI ap, навыком /autopilot, документацией и лицензией MIT",
  "peRouting": {
    "items": [
      "Stack: `unknown`",
      "Work: release · T2 · UI no · users no · payments no · production yes · risk high",
      "Phase 3: none (docs/release, no UI)",
      "Phase 4: `delegation` (packaging and docs can be delegated), `test-harness` (tests for CLI/packaging)",
      "Phase 6: `code-review` + `independent-review` (public release)",
      "Phase 8: `release-gate` + `static-audit` (first public release)",
      "Reason: публикация агентских навыков в публичном репозитории — высокий риск из-за видимости; нужна независимая проверка перед релизом.",
      "Override: none",
      "Override reason: —"
    ],
    "stack": "unknown",
    "work": "release · T2 · UI no · users no · payments no · production yes · risk high",
    "phase_3": "none (docs/release, no UI)",
    "phase_4": "delegation` (packaging and docs can be delegated), `test-harness` (tests for CLI/packaging)",
    "phase_6": "code-review` + `independent-review` (public release)",
    "phase_8": "release-gate` + `static-audit` (first public release)",
    "reason": "публикация агентских навыков в публичном репозитории — высокий риск из-за видимости; нужна независимая проверка перед релизом.",
    "override": "none",
    "override_reason": "—"
  },
  "report": [
    "tests/test_state_module.py:14 — проверка роста rev тавтологична: тест проходит даже без роста rev.",
    "autopilot/cli.py:72-88 — флаг без значения съедает следующий позиционный аргумент (ap --no-serve init --slug x).",
    "autopilot/cli.py:12, autopilot/ap.py:13-20 — неиспользуемые импорты в модулях фундамента.",
    "tests/test_install.py — не покрыт отказ install_skill при отсутствии данных пакета.",
    "scripts/verify-publish.ps1 — проверяет editable-установку, а не pip install git+https://; package-data в wheel не проверяется.",
    "README.md, docs/USAGE.md — обещают index.html и ap.py в .autopilot/, но ap init их не создаёт.",
    "autopilot/server.py:51 — payload не экранирует <!--; строка состояния с этим маркером ломает дашборд.",
    "Повторная установка навыка поверх старой версии не удаляет оставшуюся корневую копию dashboard-template.html; для чистых установок исправлено в F3."
  ]
}
