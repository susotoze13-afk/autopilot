# Phase 0 — Skill router (Product Engineering integration)

Autopilot stays the orchestrator: it owns the brief, manifest, plan, tickets, state and gates. Product Engineering skills are tools the orchestrator picks per task, not a second process.

This file decides which Product Engineering skills to apply on which phase, records the decision, and lets the user override it. Read it once in Phase 0 after the stack is known, then apply its decisions on phases 3, 4, 6 and 8.

## Prerequisites

Product Engineering skills must be installed in the agent. If they are not, the router tells the user which pack is needed and falls back to Autopilot's built-in phase logic.

- `product` pack — research and proposal skills (`propose`, `competitor-analysis`, `market-segments`, `beachhead-segment`, `value-proposition`, `value-curve`, `growth-loops`)
- `ai-shipping` pack — review, release and quality skills (`code-review`, `independent-review`, `release-gate`, `static-audit`, `ship-check`, `test-harness`, `intended-vs-implemented`)
- `agent-teams` pack — delegation to other agents (`delegation`)
- `agent-harness` pack — handover, retro and agent setup (`handover`, `retro`, `agent-instructions`, `flight-deck`)
- `app-stack` pack — SaaS specifics (`app-lifecycle`, `ui-design`, `saas-authorization`, `clerk-production`, `transactional-email`, `legal-pages`, `uptime-monitoring`)
- `work-humanizer` pack — copy humanization (`work-humanizer`)

## Detect the stack

Use what Phase 0 already looked at (`package.json`, `pyproject.toml`, `go.mod`, `Cargo.toml`, existing code). Classify the project into exactly one stack family:

| Stack family | Signals |
|---|---|
| `next-supabase-clerk-netlify` | `next.config.*`, `package.json` with `next` + `@supabase/ssr`/`@supabase/supabase-js` + `@clerk/nextjs`, `netlify.toml` |
| `node-react-other` | `package.json` with `react` or `vite` or `express`, no Next/Supabase/Clerk/Netlify |
| `python-web` | `pyproject.toml`, `requirements.txt`, Django, FastAPI, Flask |
| `go` | `go.mod` |
| `rust` | `Cargo.toml` |
| `pure-static` | no build tool, plain HTML/CSS/JS, static site |
| `unknown` | nothing recognizable, new project |

For `unknown`, treat the project as a new product and offer to pick a stack during Phase 3. Do not assume Next.js.

## Classify the work

Read the brief and existing project state. Decide:

| Dimension | Values | How to decide |
|---|---|---|
| `work_type` | `new-product`, `feature`, `bug`, `data`, `docs`, `refactor`, `release` | from the brief words |
| `tier` | T0, T1, T2, T3 | from Phase 4 tiering, or pre-classify here |
| `has_ui` | `yes`, `no` | any screen, page, component, email template |
| `has_users` | `yes`, `no` | sign-in, accounts, multi-tenancy |
| `has_payments` | `yes`, `no` | billing, subscriptions, purchases |
| `touches_production` | `yes`, `no` | deploy, release, public URL, live data |
| `risk` | `low`, `medium`, `high` | see risk rules below |

### Risk rules

Start with `low`. Raise to `medium` if any of: T2+, has_users, has_payments, touches production data. Raise to `high` if any of: T3, auth/access changes, payment flow changes, deletes or migrates user data, security-relevant change, public release.

The tier is provisional until Phase 4 assigns it. If Phase 4 sets a different tier, recompute `risk` and update the routing section in `manifest.md`.

## Decision matrix

For each phase, pick skills from the matrix. Apply **every** matching row; a row whose stack compatibility does not fit is skipped. The chosen skills are the union of all matching rows.

### Phase 3 — Spec

| work_type | has_ui | Stack compatibility | Skills to apply |
|---|---|---|---|
| `new-product` | any | any | `propose` (research + key screens). If competitors/segments matter: also `competitor-analysis`, `market-segments`, `beachhead-segment`. |
| `feature` with unclear value | any | any | `propose` (lightweight: alternatives + key screens only). |
| any | `yes` | not `pure-static` | `ui-design` for screens and design system. |
| any | `yes` | `pure-static` | Use the UI-design method from `ui-design` where it is framework-agnostic; skip stack-specific parts. Prefer lightweight screen critique. |
| `new-product` or `feature` | any | `next-supabase-clerk-netlify` | `app-lifecycle` for the brief template and stage map. |
| `new-product` or `feature` with auth | any | `next-supabase-clerk-netlify` | `saas-authorization`, `clerk-production`. |
| `new-product` or `feature` with email | any | `next-supabase-clerk-netlify` | `transactional-email`. |
| `new-product` or `feature` going public | any | `next-supabase-clerk-netlify` | `legal-pages`, `uptime-monitoring`. |
| `docs` or `release` | no | any | none on this phase. |

### Phase 4 — Plan

| Condition | Skills to apply |
|---|---|
| Delegating the build to Codex/another agent | `delegation` |
| Need a test harness contract | `test-harness` |
| Complex SaaS plan | `app-lifecycle` stage map |

Record the chosen skills in each ticket under `## Product-Engineering skills` if any apply. Most tickets get none.

### Phase 5 — Build

The executor may be told to apply a PE skill when its ticket matches. Examples:

- UI ticket → apply `ui-design` § Build and judge screens.
- Auth ticket → apply `saas-authorization` and `clerk-production`.
- Email ticket → apply `transactional-email`.
- Copy-heavy ticket → apply `work-humanizer`.

### Phase 6 — Review

| risk | Skills to apply |
|---|---|
| `low`, T0, wording-only change | Autopilot built-in review only. Optional `code-review` if user asks. |
| `medium`, T1–T2, code change | `code-review` (correctness; add security/performance if relevant). |
| `high`, T2+ foundation, auth/payments/data, or deploying push | `code-review` + `independent-review`. |
| Before release | `independent-review` is mandatory; `code-review` runs first. |

If `independent-review` is chosen, apply `release-gate` § Stage and phase close for the review order.

### Phase 8 — Final

| Condition | Skills to apply |
|---|---|
| Releasing / promoting to production | `release-gate` |
| First release or high-risk release | `release-gate` + `static-audit` |
| App exists without docs | `ship-check` |
| End of session, work continues later | `handover` |
| Friction repeated twice in the session | `retro` |

## PE gates and Autopilot modes

Product Engineering skills carry owner gates: accepting a `propose` artifact, choosing optional audits, and an explicit go/no-go before a release. Map them to the Autopilot mode so the run never silently contradicts a skill's gate.

| PE gate | `manual` | `interview` | `semi` | `full` |
|---|---|---|---|---|
| Accepting a `propose` artifact | ask the user | ask the user | decide, announce it | decide, record `ASSUMPTION` |
| Optional audits (`static-audit`, deeper checks) | ask the user | ask the user | recommend; run first-release audits by default | run the first-release audits automatically |
| `release-gate` go/no-go and production promote | ask explicitly | ask explicitly | ask explicitly before any public promote | do not promote automatically: stop at "ready to release" and require an explicit go |
| `independent-review` | mandatory by risk | mandatory by risk | mandatory by risk | mandatory by risk, no user decision |

The routing section in `manifest.md` records every gate the orchestrator decided on the user's behalf under `Reason` or as an `ASSUMPTION` in the report. A `release-gate` "no go" or a missing explicit go blocks promotion in every mode, including `full`.

## Record the decision

Write a `## Product-Engineering routing` section into `manifest.md` and into the plan summary. Include:

- Detected stack family
- work_type, tier, has_ui, has_users, has_payments, risk
- Skills chosen per phase and the reason
- User override (if any)

Example:

```markdown
## Product-Engineering routing

- Stack: `node-react-other`
- Work: feature · T2 · has UI · no users · no payments · production no · risk medium
- Phase 3: `ui-design` (framework-agnostic screen method)
- Phase 6: `code-review` + `independent-review`
- Phase 8: `release-gate`
- Reason: medium-risk feature with UI; independent review required before deploying push.
- Override: none
- Override reason: —
```

## User override

The user can override the router in one line. Examples:

- «без independent-review» → remove it, record the override.
- «добавь static-audit» → add it, record the override.
- «стек считай next-supabase-clerk-netlify» → override detected stack.

An override changes the matrix output and is recorded with the reason «пользователь переопределил».

## Fallback when Product Engineering is not installed

If the agent cannot invoke a chosen skill, announce in one line which pack is missing and continue with Autopilot's built-in logic for that phase. Do not stop the run. Record the fallback in the routing section.

## How to invoke a skill

Invoke a skill by its flat `name` from `SKILL.md` frontmatter. Agents that group skills by pack (Claude Code plugins, Codex plugins) may use `<pack>:<name>`; in OpenCode and when skills are copied into `.agents/skills`, use the flat name. State it plainly in the phase file or subagent prompt:

> Apply the `propose` skill from the `product` pack (flat name `propose`).

or, for user-started skills:

> Type `/ship-check` or `/start-here` (in Claude Code/Codex with packs: `/<pack>:<skill>` or `$<pack>:<skill>`).

The orchestrator never silently assumes a skill ran. It either sees the skill's output or records that the skill was unavailable.
