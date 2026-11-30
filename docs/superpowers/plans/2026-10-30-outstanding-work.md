# Outstanding work after the 2026-10-30 release — phase plan

**Status:** phases and their contents agreed with the owner on 2026-10-30 ("Valid findings … group
them by phases"; "Ensure these plans are written down"). Each phase starts only on the owner's word, with the
prerequisites listed for it.

| Phase | State |
| --- | --- |
| 1 | Done 2026-10-30. The test isolation fix (`fix/offline-test-isolation`) was merged into `main` on the owner's go-ahead the same day |
| 2 | Deferred, not worked (owner, 2026-10-30): LangSmith is not available for now |
| 3 | Done: spec and plan approved by the owner on 2026-10-31 with the §14 defaults |
| 4 | Done 2026-10-31: built on `feature/agent-request-slots` (live check about $0.22 of the $1 cap) and merged into `main` on the owner's go-ahead |
| P4 | Added 2026-11-01 (web chat on the agent core); built on `feature/agent-web-chat`, see its [plan](2026-11-01-agent-web-chat.md) §4; merged into `main` and `deploy/staging` |
| 5 | Approved 2026-11-01 (retry added, small live check, merge when done); built on `feature/post-download-conversations`, see its [plan](2026-11-01-post-download-conversations.md) §5; merged into `main` and `deploy/staging` |
| P5 | Added 2026-11-01 (retire the legacy chat); built on `feature/retire-v1-chat`, see its [plan](2026-11-01-retire-v1-chat.md) |
| 6 | Done 2026-11-01 ("Do phase 6 now"; suggested budget, GHCNh still deferred); built on `feature/availability-round-3`, see its [plan](2026-11-01-availability-round-3.md); owner review 2026-11-02: Himawari-8 stays withdrawn, release approved |
| 7 | Not started |

This list replaces the scattered open items in the older plans. Each item names its source so that
detail stays where it was first written.

## How each phase runs

- The agent implements a phase on its own, without supervision, up to the phase's end. It then
  stops for one owner review.
- Each phase uses one purpose-named branch from `main`, which is pushed at the end. A phase that
  produces a spec or plan for approval stops there; building it is a later phase.
- Repository rules apply throughout: [AGENTS.md](../../../AGENTS.md); `fix(topic): description`
  commits with normal authorship and no trailers; ruff, mypy, pytest and the offline evals before
  each commit.
- Merging into `main` or `deploy/staging`, pushing open-data, Render pins, deletions and any spend
  stay with the owner. Live model runs and research requests only go ahead within the cap or budget
  approved for that phase.
- Findings, assumptions and deviations go into the phase's execution notes, in this file or in a
  plan the phase creates. Chat history is not project memory.
- Effort is the agent's working time, excluding owner review, and is a rough estimate.

## Phase 1 — Docs and test cleanup (about half a day)

Branch: `docs/phase-1-cleanup`. Prerequisites: none.

Owner answers (2026-10-30):
- **Merge:** at the end, the phase's docs-only changes and this plan may merge into `main` without
  a separate go-ahead. `deploy/staging` is not touched. Any code change still waits for the
  owner.
- **ROADMAP:** restructure it into short sections for each completed line of work (MCP stages,
  agent chat, availability, staging) with links, then the phases. Condense the long paragraphs;
  the history stays in git and the linked records.
- **Flaky test:** up to about one hour of machine time. That allows several full runs, some in
  random order or under parallel load, then targeted reruns.
- **Cleanup (1.4, added):** delete the merged branches `feature/agent-request-lookups`,
  `feature/availability-followups` and `docs/record-staging-pin`, locally and on origin, and their
  worktrees. Each is first confirmed fully merged into `main`; nothing unmerged is deleted.
  `feature/webui`, `feature/account-login` and `feature/render-deploy` are never touched.

| # | Item | Source | Done when |
|---|---|---|---|
| 1.1 | Bring the ROADMAP up to date with the agent chat, availability and staging work since Stage 6, and link this plan | [ROADMAP](../../../ROADMAP.md) | ROADMAP lists these phases and their status |
| 1.2 | Fix stale status lines: the [slots spec](../specs/2026-10-12-agent-request-slots-design.md) ("not merged"), the [evals design](../specs/2026-10-10-agent-evals-design.md) ("Not built yet") and the [NSRDB geospatial design](../specs/2026-09-24-nsrdb-geospatial-availability-design.md) ("owner review is required"; check whether the 2026-10-13 coverage masks superseded it) | the documents | Each status matches what is in `main` |
| 1.3 | Find the flaky test: one failure in a slow 8-minute run on 2026-10-30, none on rerun. Rerun the suite under load and record any failure | 2026-10-30 release | The test is named and fixed, or documented as timing-sensitive |
| 1.4 | Delete the merged branches and their worktrees (see the owner answers above) | Owner answer 2026-10-30 | Each confirmed merged, then deleted locally and on origin |

## Phase 2 — Finish the agent evals (about 3 days)

**Deferred, not worked (owner, 2026-10-30):** "Let's say langsmith is not available for the
moment - can we mark this stage as unworked and continue to the next stage?" Nothing in this phase
was started. When it resumes, 2.1 (task 10) and the offline part of 2.3 need no LangSmith; 2.2 does,
and the live judge pass in 2.3 still needs a cap.

Branch: `feature/agent-evals-judges`. Source: the [agent evals plan](2026-10-10-agent-evals.md),
tasks 8–11, which wait there.

Prerequisites:
- A LangSmith key, or 2.2 stops at the fake-client tests.
- The owner confirms that LangSmith calls are allowed. The MCP stage roadmap ruled them out; the
  later evals plan approves E3.
- A spending cap for one live judge pass (suggested $2).

| # | Item | Done when |
|---|---|---|
| 2.1 | Task 10: `openepw eval grade-sessions` grades saved real chat sessions with the always-on rule graders | Runs offline and finds a planted invariant break |
| 2.2 | E3, task 8: live eval runs go to LangSmith as a dataset and experiments with grader feedback | Tested with a fake client; offline and scripted runs are never sent; a tracing failure never fails an eval |
| 2.3 | E5, task 9: model judges for wrong declines, unsupported availability claims, answer correctness and helpfulness. They are calibrated against the owner's labels in `.local/openepw/labelling/pack-2026-10-12/labels.reviewed.csv` | Agreement and Cohen's kappa reported; judges stay soft; one live judge pass recorded within the cap |
| 2.4 | Task 11: the agent README (evals, testing and trace guides), ARCHITECTURE, FEATURES, limitations and the evals plan's execution notes | Updated |

This phase was meant to come before phase 4, so the slots work is measured with the judges. While
it is deferred, phase 4 measures the slots with the rule graders only (see 4.2).

## Phase 3 — Design request slots (b)–(d) (about 1 day)

Branch: `docs/agent-request-slots`. Source: the
[slots proposal](../specs/2026-10-12-agent-request-slots-design.md) §5–§6. The owner's 2026-10-13
answer (6) requires a spec and plan before code; their approval ends this phase.

Owner answers (2026-10-30, at the start of the phase):
- **A question typed at an open form** still answers the form (2026-10-13 answer 4 stands), but
  text that reads as a question is stored as *proposed*, not confirmed. The model answers it with a
  lookup and asks for confirmation before any plan. Plain answers are confirmed at once, as now.
- **"Can I get …" requests:** the model runs the read-only lookup, says in words what is and is
  not available, then opens the product form in the same turn if something fits.
- **Changing one part:** a request summary, shown in the plan review and on request, lists each
  part with its status and a Change action; changing a part opens only its form. The step-by-step
  Back stays.
- **`feature/webui`:** the owner asked what it is. It is the first web UI attempt (`ui/`,
  2026-09-20 to 09-23, REST only, a scripted command box and no model), superseded by the
  map-first chat UI in `web/chat-ui` (ADR 0004). It does not read agent forms, so the design
  leaves the branch alone.
- **Finding while reading the code:** `web/chat-ui` itself still calls the legacy `/v1/chat`
  routes (`ChatCoordinator`), not the agent core. Hosting the agent core in the web chat is ADR
  0005's P4, which is not built and is not one of these seven phases. Slots therefore reach people
  through the CLI (and the evals) until P4; the design defines the form data a P4 web renderer
  would read. Whether to add P4 as a phase is the owner's decision.

| # | Item | Done when |
|---|---|---|
| 3.1 | Phase (b): each request part has its own status and origin, parts can be answered in any order, and a change resets only the parts that depend on it. It must cover the live-check finding of 2026-10-27: "can I get …" and text typed at an open form are taken as requests, not lookups (S50, S55) | Spec and plan with open questions |
| 3.2 | Phase (c): forms that do not block; Back for each slot. Text at an open form stays its answer (owner answer 4) | Same documents |
| 3.3 | Phase (d): guided-mode parity, keeping guided mode deterministic | Same documents |

The guarantees from the original brief stay:
- plans are built only from confirmed values;
- one approval per submission;
- host-only tools stay host-only;
- guided mode stays deterministic.

## Phase 4 — Build request slots (about 5 days)

Branch: `feature/agent-request-slots`. Prerequisites: phase 3 approved; a live check cap (suggested
$1).

| # | Item | Done when |
|---|---|---|
| 4.1 | Build (b), (c) and (d) to the approved phase 3 plan | ruff, mypy, pytest and the offline evals pass |
| 4.2 | Eval tasks for the slots, with phase 2 judge checks if phase 2 has been done by then; otherwise rule graders only | Agent and guided suites pass offline |
| 4.3 | Live check | Results recorded within the cap |
| 4.4 | Agent README, ARCHITECTURE, FEATURES, and an ADR or ADR amendment | Updated |

## Phase P4 — Web chat on the agent core (added 2026-11-01)

Branch: `feature/agent-web-chat`. Source: ADR 0005's P4 and the
[P4 plan](2026-11-01-agent-web-chat.md). Owner (2026-11-01): "p4 can become the phase and you may
proceed"; chats saved through `/v1/chat` are "left as they are, no need for backward
compatibility"; "deploy after this fix" (merge into `main` and `deploy/staging` once it passes).

| # | Item | Done when |
|---|---|---|
| P4.1 | `/v2/agent` routes with server-sent events over the agent core | Route and host tests pass offline |
| P4.2 | React renderer for every form kind, mode switch, request summary and Change | vitest passes on fixtures written by Python |
| P4.3 | Per-person limits and spend caps in the security profile | Tested offline |
| P4.4 | CLI and web parity; CI web job; browser check | Parity tests pass; check recorded |
| P4.5 | Docs; merge and staging deploy | Updated; deployed |

## Phase P5 — Retire the legacy chat (added 2026-11-01)

Branch: `feature/retire-v1-chat`. Source: ADR 0005's P5 and the [P5 plan](2026-11-01-retire-v1-chat.md).
Owner (2026-11-01): "Let's do phase 5 first" (read as P5, the recommended next step; phase 5
itself was finished the same day), "ok to merge to both main and staging", "may delete" (the
merged branches).

| # | Item | Done when |
|---|---|---|
| P5.1 | Remove `/v1/chat/*`, `openepw.chat`, the LangGraph console (`openepw-chat`) and the reference agent (`openepw-agent`) | Nothing imports them; ruff, mypy, pytest and the offline evals pass |
| P5.2 | Keep the stdio MCP client and the pilot journeys | The pilot tests pass with a scripted client |
| P5.3 | Fix the pilot test that counted job polls | It no longer depends on machine speed |
| P5.4 | Docs; merge and staging deploy | Updated; deployed |

## Phase 5 — Conversations after a download (about 3–4 days)

Status: approved by the owner on 2026-11-01 ("add retry"; a small live check; merge into `main`
and `deploy/staging` when done). See the [phase 5 plan](2026-11-01-post-download-conversations.md).

Branch: `feature/post-download-conversations`. Source: the
[post-retrieval conversations plan](../../plans/2026-09-26-post-download-conversations.md), whose
status is still "planned". The phase first updates that plan against later decisions: the agent
chat, the web chat and the accounts on staging. A material conflict is escalated before code.

| # | Item | Done when |
|---|---|---|
| 5.1 | Download finished artifacts to the person's own disk from the chat | Works over REST, MCP and the CLI through the shared service |
| 5.2 | Analytical follow-ups: factual questions and structured summaries about retrieved data | Follow-ups keep the same job, output, location and year, with no new provider retrieval |
| 5.3 | Evals and docs | Pass offline; docs updated |

## Phase 6 — Availability data, round 3 (about 4–5 days, about 2.5 without 6.5)

Branch: `feature/availability-round-3`. Sources: the
[2026-10-27 record](../../validation/availability-followups-2026-10-27/README.md) ("For the owner's
review", "What this does not establish") and [ROADMAP](../../../ROADMAP.md) (GHCNh).

Prerequisites:
- A research budget (suggested: 40 metadata requests, 10 probes, 150 MB, 10 OneBuilding
  downloads).
- Whether 6.5 is in: the owner deferred GHCNh on 2026-10-27 (Q6).

| # | Item | Done when |
|---|---|---|
| 6.1 | Read the 7 unparsed workbook rows (2 CWEC, 3 TMY, 1 IMGW, 1 ITMY) | Parsed, or documented as unreadable |
| 6.2 | Re-check the 5 left-out families (CTZ2016, CTZ2022, CTZ2025, LuxTMY, ITMY) against OneBuilding's current pages | Added if the published paths now resolve; paths are never guessed |
| 6.3 | Near-shore sea for PVGIS: a few probes to test a sea-distance rule | Rule adopted, or points stay unknown, with the evidence recorded |
| 6.4 | Himawari-8 re-binning at 2–3 more places and years | Results recorded against the 1% annual and 10% hourly RMSE thresholds |
| 6.5 | GHCNh successor adapter and inventory (only if the deferral is lifted) | Offline tests and one live acceptance |
| 6.6 | New catalog generation, matrix, memory check, round trip; open-data package on a local branch | Ready for the owner to push and pin |

## Phase 7 — Platform and science backlog (about 2 days for 7.1–7.2, 3–4 days for 7.3)

Branch: `feature/platform-backlog` (7.1–7.2) and `feature/science-backlog` (7.3–7.5). Source:
[ROADMAP](../../../ROADMAP.md), "Follow-ups after v0.1". It may be split into two reviews.

| # | Item | Done when |
|---|---|---|
| 7.1 | Linux and macOS CI, and an EnergyPlus smoke check on a generated EPW | CI passes on GitHub; EnergyPlus reads the file |
| 7.2 | A job retention and cleanup policy | Implemented and documented |
| 7.3 | More NSRDB products and intervals; DNI/DHI derivation for CDS data | Validated against reference data, with limits recorded |
| 7.4 | Reuse previous verified runs to speed up repeat requests | Design only |
| 7.5 | Sampled future-weather generators | Design only; unclear scientific choices are escalated |

## Owner decisions outside the phases

| Item | Why it is the owner's |
|---|---|
| The 4 owner-reviewed TMY files with new coordinates; near-shore sea behaviour | Owner review list of 2026-10-27 |
| OneBuilding redistribution terms; the ISHRAE, CSWD and RMY terms; MetEireann | Licensing |
| Telling OneBuilding that the CTZ and LuxTMY published paths return 404 | An external message |
| Production promotion (`feature/render-deploy`) | Owner said no promotion for now; accounts are on main since 2026-11-25, so promoting main brings Cornell email sign-in and needs production's own Resend key and sender |
| `feature/webui` (49 unique UI commits) | Owner's branch; `feature/account-login` was merged into main on 2026-11-25 |
| Deleting merged branches | Deletion needs explicit approval; the three merged branches were approved on 2026-10-30 (phase 1.4), `docs/outstanding-work-plan` after phase 1 the same day, and the eight merged feature, fix and docs branches on 2026-11-23 |
| Merging, deploying, open-data pushes and Render pins after each phase | Release go-ahead |
| The signed-in staging check | Automated since 2026-11-22: `pytest tests/staging -m staging` signs in as the tester account; judging how the UI feels stays the owner's |

## Order and total

1 → 2 → 3 → 4 → P4 (added 2026-11-01), then 5 and 6 in either order, with 7 last; P5 (added
2026-11-01) after phase 5. Phases 1–5 take about 14 days of
agent work; all seven take about 21. With phase 2 deferred, the order is 1 → 3 → 4, then 5 and 6,
then 7; phase 2 can be picked up whenever LangSmith is available or its use is waived.

## Execution notes

### Phase 1 (2026-10-30)

Started on the owner's word ("go ahead and implement phase 1"). Branch `docs/phase-1-cleanup`.

- **1.1 ROADMAP:**
  - Restructured into an at-a-glance table, then one section per line of work: v0.1, the MCP
    stages, chat and agent, the availability catalog, hosted deployment, the backlog and the
    standing constraints. Each section links its plans and records.
  - The long Stage 1–6 paragraphs are condensed into a table. Their detail stays in the linked
    acceptance records and in git.
  - The "Follow-ups after v0.1" list maps onto phases 6 and 7. Two items are not scheduled:
    native OneBuilding indexing (it waits for permissions) and rate-limit scheduling (only if
    evidence shows a need).
- **1.2 Status lines:**
  - The slots spec now records the merge (`0483872`, `3ac7e3d`) and points phases (b)–(d) to
    phases 3 and 4.
  - The evals design records that E1, E2 and E4 are built and that E3, E5 and task 10 are
    phase 2.
  - The NSRDB geospatial design is marked superseded and kept as history. Its map part was done
    on 2026-09-24. Its service rule was replaced by the owner's 2026-10-12 decision (ADR 0003:
    the mask gates NSRDB GOES), the 2026-10-13 per-product masks and the 2026-10-27 Himawari-8
    gate.
  - The plan file of that design was left as written: its own header already marks it
    historical.
- **1.3 Flaky test:**
  - **Runs:** six full runs, two at a time for load, two in default order and four shuffled
    (seeds 11, 22, 33, 44, through a scratch plugin). 1,091 passed in every run, in 5:09–5:28
    under load.
  - **Two false starts (my own setup, not the suite):** a `--basetemp` under the long
    scratchpad path exceeded the Windows path limit (`WinError 206`), and pytest does not
    create a missing parent of `--basetemp`. Short roots under `%TEMP%` fixed both.
  - **Named:** the 2026-10-13 failure is in the session log:
    `tests/agent/test_policy_config.py::test_a_security_file_is_used_by_path`. With
    `OPENAI_API_KEY` unset, it and `test_chat_eval_and_serve_choose_their_profiles` fail every
    time: the hosted profile refuses to start without a moderation key. A worktree has no
    `.env`, so this is an environment dependence, not timing.
  - **Second dependence, found while checking:** run from the main checkout, whose `.env` has
    `LANGSMITH_TRACING` on, 13 API and site-gate tests build the web chat with real LangSmith
    tracing and the real key. Their log shows 18 "tracing: on" events.
  - **The 2026-10-30 run:** it kept only the summary line, so its failing test cannot be named.
    It ran from the main checkout with a dummy key. The tracing dependence above is the likely
    cause, but this is not proven.
  - **Fix**, on its own branch because it is test code and needs the owner's go-ahead:
    `fix/offline-test-isolation`, commit `2247700`.
    - An autouse fixture in `tests/conftest.py` runs every offline test in a temporary working
      directory, with a fake `OPENAI_API_KEY` and the LangSmith variables cleared. Live tests
      keep the real environment. `CONTRIBUTING.md` explains this.
    - Checked: in the worktree with no key, 1,091 passed. From the main checkout, 1,091 passed,
      and the only "tracing: on" left is `test_create_app_reads_tracing_from_its_env_file`,
      which uses its own fake key on purpose.
  - Machine time used: about 40 minutes.
- **1.4 Cleanup:**
  - Each branch was first confirmed to be an ancestor of `origin/main`.
  - `feature/agent-request-lookups` and `feature/availability-followups` were deleted locally
    and on origin; `docs/record-staging-pin` was local only.
  - The follow-ups worktree was removed. Its only untracked content was a 64 KB empty catalog
    under `.local/openepw/`.
  - This session's own worktree (`.claude/worktrees/mcp-agent-request-slots-2459d2`) stays
    while the session uses it; the desktop app manages it.
- **Owner review (2026-10-30):**
  - "You may go ahead merging offline-test-isolation into main; leave deploy/staging unchanged."
    Merged into `main` with a merge commit, because `main` had moved on by the phase 1 docs;
    the published fix branch was not rebased. `deploy/staging` is unchanged.
  - Deleting `docs/outstanding-work-plan` approved ("Ok"); confirmed merged, then deleted
    locally and on origin.
  - Phase 2 deferred, not worked, because LangSmith is not available for now.

### Phase 3 (2026-10-30)

Started on the owner's word ("ok to advance to phase 3"). Branch `docs/agent-request-slots`. The
owner's answers at the start are under phase 3 above.

- **Read:** the slots proposal, the phase (a) design, plan and live-check notes, ADR 0005, and the
  agent core (`state`, `gates`, `tools`, `policy_model`, `guided`, `host`, `session`,
  `interactions`, `cli`, the eval runner and tasks).
- **Written:** the [slots design](../specs/2026-10-30-agent-request-slots-design.md) and the
  [slots plan](2026-10-30-agent-request-slots.md). The design keeps the values in the existing
  `Facts` fields and derives each part's status, so there is one source of truth and old saved
  sessions load unchanged.
- **Routine choices made** (documented in the spec): question words for `reads_as_question`;
  per-year confirmation; Change handled by the host in both modes; the summary appears only when a
  part is proposed, so most existing eval tasks keep their form order.
- **Open questions for the owner** (spec §14, each with a default): confirmation by a form that
  shows the value; keeping still-offered products after new years; Change without the model;
  whether P4 becomes a phase.
- **Findings:** the web chat is not on the agent core (P4, recorded above); a session saved after
  phase 4 cannot be read by older code, which matters for a staging rollback; no other branch
  touches `src/openepw/agent/`.
- **Owner review (2026-10-31):** "Approved with the defaults you specified. Keep $1 spending cap.
  Start implementing phase 4." Questions 1–3 take their defaults; question 4 (P4 as a phase) is
  not decided.

### Phase 4 (2026-10-31)

Started on the owner's word above. Branch `feature/agent-request-slots`, pushed.
Details, routine choices, deviations and the live check are in the
[slots plan](2026-10-30-agent-request-slots.md) §4.

- 4.1 built to the approved plan; ruff, mypy, pytest and the offline evals pass.
- 4.2: nine new tasks (S56–S63 plus the unit test for old sessions), S50 and S55 changed, a
  `part_status` grader and four mutations, all caught. Rule graders only (phase 2 deferred).
- 4.3: live check, about $0.22 of the $1 cap. Hard checks held in every trial; the model
  sometimes stops with text where a form should open (tracked soft in S50 and S56).
- 4.4: agent README, ARCHITECTURE, FEATURES, ADR 0005 note, ROADMAP and the status lines.
- **Owner review (2026-10-31):** "go ahead and merge … We may delete the merged branches." The
  branch was merged into `main`; the merged branches `fix/offline-test-isolation`,
  `docs/defer-phase-2` and `docs/agent-request-slots` were deleted locally and on `origin`.
- Still open: whether P4 (the web chat on the agent core) becomes a phase. The owner asked for an
  explanation of P4 first.

### P4 and phase 5 (2026-11-01)

Both were merged into `main` and `deploy/staging` on the owner's go-ahead; their plans' execution
notes hold the details ([P4](2026-11-01-agent-web-chat.md), [phase 5](2026-11-01-post-download-conversations.md) §5).

**Signed-in staging check deferred (owner, 2026-11-01):** "we may want to move on without testing
… and test after the next stage is shipped." The agent cannot sign in to staging, so the signed-in
checks of P4 and phase 5 were not run there; only the deploy (new build served, `/health` ok,
signed-out API requests refused with 401) was confirmed. The owner tests both together with the
next phase once it is on staging. Until then:

- What is untested on staging: the agent chat signed in (guided and agent mode), a plan review and
  a run, a partial result, listing files, a download link, the retry form and a retry, and a data
  question in agent mode. All of these passed offline and in a local browser check.
- The next phase's report lists these checks again with the new phase's, so they are not lost.

### Signed-in staging check (owner, 2026-11-02)

After phase 6 and the 2026.11.01 catalog pin reached staging, the owner ran the deferred check in
agent mode ("singapore 2018", then Syracuse, NY, choosing ERA5 on Open-Meteo, ERA5 on CDS and
ERA5-Land on Open-Meteo) and reported five problems. Fixed on `fix/agent-chat-staging-test`:

| Report | Cause | Fix |
|---|---|---|
| Asked twice for the products, then a dead end | The host plans Copernicus CDS apart from the other products; the model's single plan with both was refused as a product the person had not chosen, so the model asked again, then stopped with "choose in the product form" and no form open | `gates.check_plan_requests` splits such a plan by group and the model loop plans each part; a turn the model ends in words when every choice is made gets the plan review from the host (guided mode's step) |
| The place choice had no map preview or tick | The model's `ask_choice` form carried no coordinates, so the browser drew plain buttons | The host keeps the model's latest geocoder candidates; a choice whose options are all among them carries their coordinates (`form.data.places`), and the snapshot lists them, so the numbered preview, the fly-to and the confirm tick return |
| Product form looked broken | P4 put the product dialog inside the reply-pill group, whose button styles reached the info icons | The dialog renders on its own again |
| Agent mode, Your request and Back not clickable | The chat rail lets clicks through to the map; its header never took them back | `.chat-header > *` takes pointer events, as the dock does |
| Map availability queries next to the chat | The rail's gaps pass the pointer to the map | No hover query (and the normal cursor) on or within 16 px of the chat's header, messages or dock |

Still untested signed in on staging after the fix: the rest of the list above (a run, a partial
result, files, a download link, a retry and a data question in agent mode).

### Owner's follow-up report (2026-11-04)

Four more reports from staging, fixed on `fix/agent-chat-layout-and-revisions`:

| Report | Cause | Fix |
|---|---|---|
| "View existing weather" stays after starting a new request | The card showed whenever the session had EPWs, and a new request keeps them | Snapshots carry `stage`; the card shows only with results, and open charts close when a new request starts |
| The map popup stays after its confirm tick until the next step arrives | The popup lived as long as the selection | The tick hides it at once |
| Chat flickers as messages and forms come and go | The transcript kept its scroll offset while the dock under it grew and shrank, so the newest message slid behind the dock (measured: up to 132 px) until the next event scrolled it back | The transcript is pinned to the newest message before each paint unless the person scrolled up (measured after: 0 px) |
| Too many options when revising a plan | One Change button per part plus "Type a correction" | The plan review and request summary show one approve button and the open message field; the host reads corrections in words first in both modes ([agent README](../../agent/README.md), "Typed corrections") |

### Tester account and staging tests (owner, 2026-11-16)

The owner asked for a tester account so the signed-in checks can be automated: "We can touch
account login to add that feature and then merge to staging"; all four treatments; a spend cap
of about $1 per run; Playwright.

- `feature/account-login`: the configured tester (`OPENEPW_TESTER_NAME`, a scrypt
  `OPENEPW_TESTER_PASSWORD_HASH`, testing deployments only), `openepw accounts tester-secret`,
  and a sign-in field that takes a name (ADR 0006 amendment).
- `feature/tester-treatment` (from `main`): the security profile's `tester` section (own limits,
  $1 per session and $3 per day, spend left out of the site total, sessions removed after 24 h,
  opt-in stub sessions per eval task), and `tests/staging` over HTTP and in Chromium
  ([guide](../../deploy/staging-tests.md)).
- Running the suite against a local staging preview (staging + both branches, accounts on, the
  tester configured) found four bugs, each fixed with a test that fails without the fix:
  stub sessions sharing one stub runner (a task's planned failure happened once); a session
  snapshot reading the state before "busy" (an idle snapshot with the earlier form); the map
  popup's tick dropping a click while the chat was busy; and the browser applying an older reply
  to an input after a newer streamed state (the chat stayed busy for good after a fast turn).
  The last two can also happen to people.
- After the fixes the default suite passed four runs in a row on the preview (9 passed, 3
  opt-in skipped), and the opt-in real-retrieval tests passed once each.
- Done 2026-11-22: the tester secret was made (password in a git-ignored env file), the owner
  set the two variables on the staging service, and `pytest tests/staging -m staging` signs in.
  The first run found stub sessions refused under the hosted profile (no moderation; fixed by
  giving them the offline stub moderation); the second run passed 9, with 3 opt-in skipped.

### Data gaps: warn and fill (owner, 2026-11-22)

The owner tested NOAA ISD at Paya Lebar and found no DNI or DHI in the EPW. The raw ISD records
have no solar fields at all, so the gap is in the source data, not a download bug. What was
missing was a warning before the run and a way to fill the gap.

The owner approved the plan and every recommendation:

| Decision | Choice |
|---|---|
| Solar fill | Whole variables; GHI, DNI and DHI from one source; no adjustment toward the station |
| Station pressure | From the station's own reports, labelled derived; Open-Meteo where that is not possible |
| Short gaps inside a variable | (a) leave missing and warn first, then (b) interpolate up to about 3 hours (not solar) |
| Order | Detection, the data-gaps form and "leave missing" first; whole-variable fill on the same branch; hour patching and the other cases later |

Built on `feature/data-gaps-and-fills`, recorded in
[ADR 0007](../../decisions/0007-data-gaps-and-fills.md):

- Plans list gaps per place, chosen source and variable group, with options and a recommendation.
- Fill rules ride on the request.
- The data-gaps form runs in both modes, from the CLI and in the browser, and answers can be typed.
- The plan review shows each gap's resolution, with "Change data gaps".
- After a run the host reports the hours still missing and offers to fill a wholly missing group
  and plan again.

Station pressure differs from what was approved, which was sea-level pressure: Paya Lebar reports
only the altimeter setting. So the "station's own reports" option takes, in order, the measured
station pressure (MA1), the altimeter setting (ICAO definition) and sea-level pressure (up to
500 m).

Local check against the real services (2026-11-22, Paya Lebar 2023, NOAA chosen, recommended
choices):

- Solar came from Open-Meteo ERA5 (cell 18.5 km away), with no hours missing.
- Pressure came from the altimeter setting for 8,623 hours.
- 137 to 139 hours of each station variable stay missing and are reported after the run.

Still to do:

1. ~~Interpolate short gaps (decision 3b).~~ Built 2026-11-25 (ADR 0007 item 8): a short-gaps row
   on the data-gaps form for station records. Merged to main and staging 2026-11-30.
2. NSRDB as a solar fill source (better than ERA5 in its coverage, needs a key).
3. ~~Read NOAA's cloud cover, visibility, ceiling and precipitation.~~ Built 2026-11-30 on
   `feature/noaa-cloud-visibility` ([rules](../../providers/noaa.md)). Present weather codes are
   not read.
4. Fill missing months when a source's years end early (warn only for now).
5. Warn about station distance and elevation.
6. Check the base file's solar before future morphing.
7. QC solar closure after fills.

Merging into main or staging needs the owner's go-ahead (code).
