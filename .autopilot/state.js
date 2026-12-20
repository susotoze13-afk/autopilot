window.STATE =
{
  "version": 2,
  "slug": "autopilot",
  "dir": "2026-12-20-autopilot--wip",
  "title": "Autopilot — агентские навыки для product-разработки",
  "mode": "full",
  "depth": "normal",
  "tier": "T2",
  "briefFile": "2026-12-20-brief.md",
  "memoryFile": "AGENTS.md",
  "memoryOwner": "autopilot",
  "skillDir": "C:/Users/1/.agents/skills/autopilot",
  "baseCommit": null,
  "startedAt": "2026-12-20T20:01:28+03:00",
  "updatedAt": "2026-12-20T20:06:43+03:00",
  "finishedAt": null,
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
      "status": "active",
      "startedAt": "2026-12-20T20:06:29+03:00"
    },
    {
      "id": "build",
      "status": "pending"
    },
    {
      "id": "review",
      "status": "pending"
    },
    {
      "id": "final",
      "status": "pending"
    }
  ],
  "requirements": {
    "total": 6,
    "done": 0,
    "inTicket": 6,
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
      "status": "pending",
      "retries": 0,
      "repairs": 0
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
      "status": "pending",
      "retries": 0,
      "repairs": 0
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
      "status": "pending",
      "retries": 0,
      "repairs": 0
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
      "status": "pending",
      "retries": 0,
      "repairs": 0
    }
  ],
  "tests": null,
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
  "concerns": [],
  "blind": null,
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
    "2026-12-20T20:06:43+03:00"
  ],
  "rev": 14,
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
    }
  ],
  "reqList": [
    {
      "id": "R01",
      "text": "«оформи и опубликуй autopilot в репозитории на github»",
      "status": "in-ticket"
    },
    {
      "id": "R02",
      "text": "«другие продакты могли себе устанавливать»",
      "status": "in-ticket"
    },
    {
      "id": "R03",
      "text": "«использоваить этот набор агентсчких скиллов»",
      "status": "in-ticket"
    },
    {
      "id": "R04i",
      "text": "(подразумевается) репозиторий содержит документацию по установке",
      "status": "in-ticket"
    },
    {
      "id": "R05i",
      "text": "(подразумевается) репозиторий содержит инструкции по использованию",
      "status": "in-ticket"
    },
    {
      "id": "R06i",
      "text": "(подразумевается) лицензия и условия использования понятны",
      "status": "in-ticket"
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
      "at": "2026-12-20T20:06:43+03:00",
      "problems": 0
    }
  },
  "result": null,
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
  }
}
