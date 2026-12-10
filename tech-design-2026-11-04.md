# RSI Learning Companion — Tech Stack & Design Doc (2026-11-04, updated 2026-11-08)

> Companion to the Business Plan. This doc is for a solo builder: every choice
> is justified by "can one person build, run, and debug this?" If a choice
> needs a team, it is out. Monetisation, subscription, and churn are out of
> scope here by design.

## 1. Design principles (non-negotiable)

1. **Deterministic where possible, LLM where judgment is needed.** The
   competency graph, prerequisites, hint ladder, and changelog versions are
   deterministic data. The LLM classifies a stuck point and drafts a hint —
   it does not decide the curriculum.
2. **Human gate for every curriculum change.** No auto-publish. RSI proposes,
   a human approves, the system versions and publishes. This is the quality
   moat and the copyright safety net.
3. **Version everything, delete nothing.** Nodes, plans, and learner progress
   are versioned. Deprecation migrates progress; it never erases it.
4. **Practice lives outside.** LeetCode, a GitHub repo, a client-sim script
   are external. We store links + attempt artefacts the learner pastes, not
   a rebuilt judge.
5. **Teach-back before solution.** The tutor's guardrail is a state machine,
   not a prompt wish: no full solution until attempt + teach-back.
6. **Small models for classification, larger models for tutoring.** Cost and
   latency are controlled by routing, not by hoping one model is cheap.
7. **Learner data is theirs, deletable, and redacted from traces.** Resumes,
   notes, and attempts are sensitive. Short profile + retrieval + rolling
   summary, never a raw resume dumped into a system prompt. Langfuse traces
   redact PII.

## 2. Tech stack — chosen, with alternatives rejected

### 2.1 Frontend
- **Next.js 15 (App Router) + React + TypeScript + Tailwind CSS**, hosted on
  Vercel. Reason: one person, one deploy, server components for reading
  pages, client components only for the coach chat. No separate mobile app
  in v1 — responsive web first.
- **State:** React Server Components + small client stores for the coach
  session. No Redux.
- **Editor:** Markdown for reading nodes and design docs; a plain code
  editor (CodeMirror) for pasted attempts. No rich-text editor build.

### 2.2 Backend
- **Python 3.12 + FastAPI + Pydantic v2.** Reason: the whole domain is
  Python-native (LangGraph, Pydantic AI, embeddings, eval harnesses). A Node
  backend would add a second language for no benefit.
- **Agent / workflow layer:**
  - **LangGraph** for stateful, durable, resumable workflows: study-plan
    state machine, coach session state machine, RSI pipeline. Chosen over
    writing a harness from scratch (reimplements checkpointing, retries,
    observability) and over a single-agent loop (no durable plan state).
  - **Pydantic AI v2** for typed, validated single agents inside LangGraph
    nodes: the stuck-point classifier, the hint drafter, the RSI change
    proposer. Typed outputs (Pydantic models) are the contract between
    LLM and database — no free-text parsing.
  - **MCP** as the *internal* tool protocol: reading-graph search, attempt
    retrieval, changelog lookup are tools the tutor calls. MCP is not
    distribution; it is how the tutor stays grounded in our graph instead
    of hallucinating.
- **Background jobs:** `arq` (Redis-backed, async, Python-native) for RSI
  ingestion, embedding, and changelog generation. No Celery — heavier
  than a solo builder needs.
- **Auth:** Clerk (email + OAuth). Reason: solo speed, no password storage.
  Revisit only if cost or lock-in becomes a problem; auth is not the moat.

### 2.3 Data
- **PostgreSQL 16 + pgvector** (single database for relational + vector).
  Reason: one database to operate, not Postgres + a separate vector DB.
  Embeddings for node search, attempt similarity ("learners stuck here
  usually had this misconception"), and RSI change detection.
- **Redis** for job queue + coach session cache. No separate cache layer
  beyond this.
- **Object storage (S3-compatible)** only for uploaded artefacts (design
  docs, PDFs the learner owns). Reading nodes store *links*, not copies,
  for copyright reasons (see §7).
- **Observability:** Langfuse (MIT core, Hobby free tier, Core $29/mo +
  usage) for traces, evals, and cost tracking. Redact resume/notes/PII
  from traces by default. Model cost is tracked per session, per learner,
  per RSI run — if a run costs more than it teaches, we see it.

### 2.4 Model routing (cost control, not a vendor bet)
| Task | Model class | Why |
|---|---|---|
| Stuck-point classification | Small / fast (e.g. GPT-5-mini-class, Claude Haiku-class, or a local small model) | Structured output, high volume, low cost; taxonomy is the intelligence, not the model |
| Hint drafting + teach-back | Mid / large (e.g. GPT-5, Claude Sonnet-class) | Needs nuance, Socratic phrasing, and to *not* leak the solution |
| RSI change proposal drafting | Mid | Needs to summarise a changelog / paper accurately, with citations |
| Embedding | Small embedding model (e.g. text-embedding-3-small-class) | Search + change detection only |

No vendor is load-bearing: the taxonomy, graph, and changelog are the
assets. Swapping a model provider is a config change, not a rewrite.

### 2.5 What we deliberately do NOT build in v1
- No problem bank, judge, or test-case runner (LeetCode is the gym).
- No video hosting, no course player (link to source).
- No mobile app, no offline mode.
- No job board, no KNN job recommender, no gamification engine.
- No auto-grader, no score, no certificate.
- No multi-tenant / enterprise features.

## 3. System architecture (one diagram, in words)

```
Learner (Next.js web)
  │
  ├─ Reading Graph UI ──► FastAPI ──► Postgres (nodes, edges, versions)
  │
  ├─ Coach Chat UI ─────► FastAPI ──► LangGraph coach state machine
  │                                    ├─ Pydantic AI: classifier (stuck point)
  │                                    ├─ Pydantic AI: hint drafter (ladder)
  │                                    └─ MCP tools: graph search, attempt history
  │
  ├─ Practice Bridge ───► FastAPI ──► Attempt store (pasted code/doc/link)
  │                                    (LeetCode / GitHub are external)
  │
  └─ RSI Changelog UI ──► FastAPI ──► Postgres (change proposals, versions)
                                       ▲
  RSI Worker (arq) ──► Sources (RSS, arXiv, changelogs, hiring guides)
       ├─ Normaliser → Embedding + diff → Change detector
       ├─ Pydantic AI: proposal drafter (add/update/deprecate/replace + evidence)
       └─ Human review queue ──► Approve / Edit / Reject ──► Publish version
                                       └─ Re-router: update affected learner plans
  Observability: Langfuse traces (redacted) + cost per session / RSI run
```

**Deployment (solo-simple):** Vercel (frontend) + one VPS / Fly.io /
Railway (FastAPI + arq worker) + managed Postgres (Supabase / Neon) +
managed Redis (Upstash). One deploy per service, no Kubernetes. If a
service dies, the reading graph still works — the coach and RSI are
degradable, not load-bearing for reading.


## 3a. Core values → architecture (added 2026-11-08)

| Core value | Architecture component | How it is built (Phase 1 unless noted) |
|---|---|---|
| 1. Search MCP — all materials in one place | Internal MCP servers + search index | `graph_search` (Postgres + pgvector over Nodes), `web_search` (Brave / Perplexity MCP, read-only), `attempt_search` (learner attempts + notes), `changelog_search` (RSI versions). The tutor calls these as tools; every answer cites a Node. External MCP servers (GitHub, Notion, etc.) can be added later as sources — but a source with no MCP/API (e.g. ByteByteGo) is indexed by link + metadata only, never scraped. |
| 2. RSI — continuous searching | RSI worker (arq) + review queue + changelog | Weekly re-search per competency, change detector (embedding + breaking-change signals), proposal drafter, human gate, versioned publish, learner re-router. See §6. |
| 3. Interactive — Agent | LangGraph coach state machine + Pydantic AI tutor | Attempt → classify → hint ladder → teach-back → fan-out → unseen variant. See §5. |
| 4. Persona — from history | DB + retrieval + harness | `LearnerProfile` (short, structured: background, goals, level per competency, time budget), `LearnerNote` + `Attempt` history (retrieved, not dumped), rolling summary updated after each session, stored in Postgres, deletable. Search re-ranking: persona fields are query-time filters / boosters (e.g. boost retrieval nodes if stuck_point = retrieval_failure; suppress mastered nodes). See §4a. |
| 5. Gamify | Engagement layer (Phase 2) | `Milestone` + `Streak` tables, competency checklists as the reward surface (not points for reading). Deferred: schema only, no UI in Phase 1. |
| 6. Socialize? | Deferred / manual cohort test | No social tables in Phase 1. Phase 0 test is a manual study group (chat + shared plan). If it passes, add `StudyGroup`, `PeerReview` in Phase 2, with moderation as an explicit cost. |
| 7. Expand to other fields | Field plugin (Phase 3) | `Field` table + per-field `Competency` / `StuckPoint` / source list. The engine (graph + coach + RSI) is field-agnostic; the taxonomy is not. One field = one new taxonomy + exemplar bank. |

### 4a. Persona system — detail (core value 4)

**What is stored (Postgres):**
- `LearnerProfile(user_id, background, goals, roles_targeted, level_by_competency JSONB, time_budget_per_week, preferred_pace, updated_at)` — structured, editable by the learner, short by design.
- `Attempt` + `Diagnosis` history (see §4) — the evidence base for the persona, not a free-text diary.
- `LearnerNote` — the learner's own notes, retrievable by embedding.
- `PersonaSummary(user_id, summary_text, version, updated_at)` — a rolling
  summary rewritten after each coach session by a small model, from the
  structured profile + recent diagnoses, capped at ~500 words. This is what
  goes into the tutor's context, not the raw history.

**How personalisation works, concretely:**
1. A search query is expanded with persona filters: competency gaps first,
   mastered nodes suppressed, level-appropriate sources boosted.
   Example: a learner stuck on `retrieval_failure` who has mastered
   prompting gets RAG retrieval guides first, not another prompting guide.
2. The plan is generated from the profile (time budget + date range +
   background + goal) and re-generated when the persona changes.
3. The tutor's opening question is persona-aware: "Last time you were
   stuck on state definition in DP — let's start there" instead of a
   generic greeting.
4. The learner can view, edit, and delete the profile and the summary at
   any time. Deleting the summary does not delete attempts (those are
   the learner's own records, deletable separately on request).

**What it is NOT:** a system-prompt dump of a resume, a memory that
grows without bound, or a profile built from data the learner did not
provide. No inference of sensitive attributes from indirect signals;
only what the learner stated or did in the product.

## 4. Data model (core tables, simplified)

```
User(id, email, created_at, deleted_at, purge_after)  -- access is revoked on deletion request
Competency(id, role, slug, name, description, level)  -- AI Eng / MLE / FDE
Node(id, slug, title, kind, source_url, source_type,
     status, version, created_at)  -- kind: concept|paper|doc|video|exercise
     -- status: current | background | deprecated | draft
NodeCompetency(node_id, competency_id, position, required)  -- one canonical Node can serve shared core tracks
Edge(from_node_id, to_node_id, kind)  -- kind: prerequisite | related | replaces
Plan(id, user_id, competency_id, version, status)  -- a learner's path
PlanStep(id, plan_id, node_id, state, revision, supersedes_step_id,
         migration_reason)  -- append-only; state: not_started|reading|attempted|coached|transferred|re_study
Attempt(id, user_id, node_id, kind, artefact_text, artefact_url,
        external_source, created_at)
  -- kind: code | design_doc | decomposition | eval_result | client_sim
  -- external_source: leetcode | github | manual | coach_session
StuckPoint(id, slug, domain, name, description)  -- the taxonomy, see §5
Diagnosis(id, attempt_id, stuck_point_id, confidence, evidence_quote,
          created_by)  -- created_by: classifier | human | learner_self_report
TutorSession(id, user_id, attempt_id, state, hint_level, teach_back_passed)
  -- state: attempt_received | classified | hint_given | teach_back |
  --         fan_out | transferred | closed
  -- hint_level: 0 (question) | 10 | 30 | 70 | (100 = solution, only after teach-back)
ChangeProposal(id, node_id, kind, title, evidence_urls, migration_note,
               status, reviewed_by, created_at)
  -- kind: add | update | deprecate | replace
  -- status: draft | pending_review | approved | rejected | published
Changelog(id, version, published_at, summary)  -- "what changed this week"
ChangelogEntry(changelog_id, proposal_id, learner_impact)
LearnerNote(id, user_id, node_id, note_text, created_at)  -- learner's own notes
  -- notes are retrievable by the tutor, never dumped wholesale into a prompt
DeletionRequest(id, user_id, requested_at, key_destroyed_at, purged_at)  -- auditable deletion workflow; no learner content
```

**Key invariants:**
- A Node is never edited in place. A change creates a new version + a
  ChangeProposal + a ChangelogEntry. `NodeCompetency` lets that one canonical
  version appear in every relevant role track without duplicating its RSI
  history. Learners see "v3, supersedes v2 (2026-…)" and a migration note.
- A PlanStep's state is the only progress signal. No score column. Steps are
  append-only: a curriculum migration creates a new revision that points to
  `supersedes_step_id`; it never rewrites the historical node or state.
  Transfer is recorded when a learner solves an *unseen variant* after
  coaching.
- An Attempt is immutable while the account exists. A Diagnosis can be
  corrected, but the original attempt stays — the tutor learns from its own
  misclassifications. Account deletion is the explicit exception and removes
  the attempt through the retention workflow below.

## 5. Diagnostic coach — the core loop, in detail

### 5.1 State machine (LangGraph)
```
attempt_received
  → classify (Pydantic AI, small model, taxonomy-constrained output)
  → hint (question first, then 10% → 30% → 70% ladder)
  → teach_back (learner restates the framework in their own words)
  → fan_out (select a variant isolating the SAME stuck point)
  → unseen_variant (learner attempts, without coach, in LeetCode / repo)
  → transferred? (yes → PlanStep = transferred; no → re-classify, new hint)
```
Guardrail: hint_level 100 (full solution) is unreachable until
`teach_back_passed = true`. This is enforced in code, not in a prompt.

### 5.2 Stuck-point taxonomies (seed, per domain)

**DP / coding (fan-out example):**
`pattern_recognition | state_definition | transition | base_case_order |
optimisation_memo_to_tabulation | translation_recurrence_to_code`

**RAG / LLM system:**
`retrieval_failure | chunking_embedding | reranking | groundedness |
eval_design | prompt_failure | tool_loop | cost_latency | safety_guardrail`

**ML system design:**
`framing | feature_design | train_serve_skew | metric_choice |
latency_cost_tradeoff | monitoring_drift | retraining_rollback`

**FDE decomposition:**
`scoping_ambiguity | entity_definition | schema_relationships |
pipeline_flow | mvp_scope | client_communication | iteration_plan`

**General (applies everywhere):**
`misread_problem | wrong_abstraction | missing_prerequisite |
overfitting_to_example | cannot_explain_tradeoff`

Each StuckPoint has: a name, a one-line test ("if the learner says X, it
is this"), 2–3 canonical examples, and a fan-out map (which variant
isolates it). The taxonomy is curated data, edited like the reading graph
— not generated on the fly.

### 5.3 Hint ladder, concretely
- **Level 0:** one question. No hint. ("What varies in this problem?")
- **Level 10:** point at the area. ("Look at how the state changes.")
- **Level 30:** name the framework. ("This is a state + transition problem.")
- **Level 70:** sketch the structure, not the code. ("State = (i, capacity),
  transition = take / skip, base = …")
- **Level 100:** full solution — only after teach-back, and recorded as
  "solution revealed", not as transfer.

### 5.4 What the coach must NOT do
- Do not give a solution to a live interview (ethical line from prior
  research: prep tutor is legitimate, live-interview assistance is not).
  The product is a study companion, not an interview copilot.
- Do not hallucinate a source. Every hint that cites a concept must link
  to a Node in the graph. If there is no Node, the coach says so.
- Do not grade. No score, no "you are 73% ready". The only claim is
  transfer on an unseen variant, or not yet.

## 6. RSI pipeline — the practical version

```
Sources (per competency, curated list, not the whole web):
  arXiv (cs.CL, cs.LG, cs.AI), framework changelogs (LangGraph, OpenAI
  Agents SDK, CrewAI, AutoGen), model release notes, hiring guides,
  production post-mortems, and the project's initial reading lists (seed)
    ↓ (daily, arq worker)
Normaliser: title, date, source, links, raw text → one record
    ↓
Change detector: embedding similarity to existing Nodes + keyword /
  breaking-change signals (major version, "deprecated", "breaking")
  → obsolescence risk score (0–1) per Node
    ↓ (only if risk > threshold, or a new topic matches a competency gap)
Proposal drafter (Pydantic AI, mid model): add / update / deprecate /
  replace, with evidence URLs + migration note + learner impact
    ↓
Human review queue (web UI, one screen per proposal):
  Approve / Edit / Reject, with a reason. Rejected proposals are kept,
  so the system does not re-propose the same bad change tomorrow.
    ↓
Publish: new Node version + ChangelogEntry + Changelog (weekly digest)
    ↓
Re-router: for every Plan with a PlanStep on a changed Node:
  - deprecated → append a `re_study` revision, linked to the replacement Node
  - updated → append a `reading` revision for the new Node version (re-read
    the diff, not the whole node)
  - replaced → append a revision pointing to the replacement Node, with the
    prior PlanStep linked by `supersedes_step_id`; historical progress remains
    on the old step and the migration reason is recorded
    ↓
Effectiveness loop: compare transfer rates for learners who re-studied
  vs learners who did not. Feed that back into the risk score.
```

**Solo-operability note:** Phase 1 RSI is *weekly, manual-assisted*:
the worker proposes, and a maintainer reviews in <30 minutes / week. Daily
automation is Phase 2, only after the proposal quality is proven.
A bad auto-update is worse than a slow manual one.

## 7. Copyright, privacy, safety

- **Copyright:** Nodes link + summarise in original words + attribute.
  No copying of paid books / courses / LeetCode problem statements.
  If a source is paywalled, the Node is a pointer + a "why it matters"
  note, not a reproduction.
- **Privacy and deletion:** Learner notes, resumes, attempts, persona data,
  uploaded artefacts, and their embeddings are encrypted with a per-user data
  key. A deletion request immediately revokes access and destroys that key
  (making encrypted database rows and object-store uploads unreadable), then
  queues physical deletion of the relational rows, pgvector embeddings,
  object-store artefacts, Redis session/cache entries, and any identified
  third-party trace payloads. `DeletionRequest` retains only the request
  audit timestamps after the purge. Application logs must contain only
  redacted operational metadata; trace payloads must never contain a resume,
  password, or private-repo link and are deleted with the user. Encrypted
  backups expire after a fixed 35-day lifecycle; they are never restored to
  production after a deletion request, and the destroyed user key keeps their
  retained backup ciphertext unreadable. Tutor prompts use a short profile +
  retrieved notes, never a full resume dump.
- **Safety:** No live-interview assistance. No disallowed content. The
  coach refuses to solve a problem the learner says is a live interview
  or take-home under a no-AI rule, and offers to teach the underlying
  framework instead (the same skill, without the violation).

## 8. Build order (6 weeks, Phase 1 — one competency)

| Week | Deliverable | Done when |
|---|---|---|
| 1 | Reading graph + competency map for "ship a RAG agent", seeded from the project's initial lists, in Postgres + Next.js reading UI | A learner can follow the map, in order, with links |
| 2 | Attempt store + Practice Bridge (LeetCode link + paste + GitHub link) | A learner can attach an attempt to a Node |
| 3 | Coach state machine + DP taxonomy + hint ladder (LangGraph + Pydantic AI) | A DP attempt gets classified, hinted, and teach-backed without leaking a solution |
| 4 | RAG + agent taxonomies + fan-out maps | Same loop works for a RAG design attempt |
| 5 | RSI worker + review queue + changelog (weekly, manual-assisted) | One real framework change goes through propose → approve → publish → re-route |
| 6 | Transfer test: unseen variant + PlanStep = transferred, + Langfuse cost dashboard | 5 learners complete the loop; cost per learner is known |

**Phase 2** repeats weeks 1–4 for MLE and FDE (shared core first, branches
second), with FDE client simulation as the last new piece (a scripted
client role-play + a rubric, not a free chat).

## 9. Testing & evaluation (how we know the tutor works)

- **Transfer test (primary):** after coaching, can the learner solve an
  unseen variant in ≤45 minutes and explain the framework? Yes / no.
  This is the product's only learning claim.
- **Classification accuracy:** coach's stuck-point label vs a human
  reviewer's label, on 50 attempts. Target: ≥80% agreement before Phase 2.
- **RSI accuracy:** proposals approved without edit vs edited vs rejected.
  Target: ≥70% approved without major edit, or the detector is too noisy.
- **Cost:** $ per coached attempt, $ per RSI proposal. If cost per
  transfer exceeds a solo budget, route more work to small models.
- **No vanity metrics:** no "users", no "sessions", no "engagement" as a
  success claim. Transfer, classification accuracy, and RSI accuracy are
  the metrics.

## 10. Open technical decisions for the maintainer

1. First competency: "ship a RAG agent" (AI Eng, integrated) vs DP fan-out
   (coding diagnostic, fastest feedback)? The doc is written to do DP
   first in week 3, RAG second in week 4 — flip if you prefer RAG first.
2. Auth: Clerk (fast) vs Auth.js (self-hosted, more work)? Clerk is the
   default here.
3. Hosting: Vercel + Fly.io/Railway + Supabase/Neon + Upstash is the
   default solo stack. Any of these can be swapped without changing the
   data model.
4. Human gate: maintainer alone in Phase 1, or one reviewer per role?
   The review queue supports multiple reviewers; the decision is about
   time, not code.
