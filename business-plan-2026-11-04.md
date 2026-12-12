# RSI Learning Companion — Business Plan (working title, 2026-11-04, updated 2026-11-08)

> Status: learning-build first, market-test second. Monetisation, subscription
> and churn are explicitly PARKED. This plan is about building something
> meaningful and practical, testing whether it teaches, and only then deciding
> whether interview prep is the major use case, a subset, or a pivot.
> Interview prep is one use case, not the product definition.

## 1. Mission, in one sentence

Build a lifelong studying companion and bootcamp that teaches — interactively,
integratively, and iteratively — and keeps itself up to date as fields evolve,
so a learner is never studying a curriculum that quietly went obsolete.

## 2. The problem (4 parts, all must be true)

1. **Scattered.** Study material for a modern engineering qualification lives
   across docs, papers, blogs, courses, GitHub, and LeetCode. No one map says
   what to read, in what order, and what depends on what.
2. **Static.** Most curricula are published once and rot. In AI, frontier
   knowledge often lasts less than a year, while textbooks update every 3–5
   years. A 2023–24 GenAI course was already partially outdated for 68% of
   learners by the time they finished it (2026 course review, directional).
   Frameworks break monthly: CrewAI v0→v1, AutoGen 0.4 rewrite, OpenAI Agents
   SDK Q1 2025, LangGraph 0.2 shift.
3. **Practice ≠ teaching.** LeetCode is a gym: a judge, a problem bank, volume.
   Passing a problem does not mean you understood the framework, and failing
   one does not tell you *where* you are stuck. A gym cannot coach.
4. **Integration is the qualification.** Being an AI Engineer, MLE, or FDE is
   not five separate subjects. It is doing one integrated job — ship a RAG
   agent, design an ML system, decompose a messy client problem — that forces
   coding + design + ML/NLP + LLM + Agent together, under trade-offs.

## 3. The product: 4 layers, no more, no less

| Layer | What it does | What it is NOT |
|---|---|---|
| **(1) Curated reading graph** | A competency map → ordered nodes (concepts, papers, docs, videos) with attribution + links, prerequisites, and "still current / background / deprecated" status. Seed: the project's NLP / software-engineering lists. | Not a link aggregator. Not copied content. Links + interpretation, not republication. |
| **(2) Diagnostic coach** | Reads a learner's *attempt* (code, design doc, decomposition, eval result), classifies the stuck point, gives one small hint, asks for a teach-back, then fans out to a variant that isolates the same stuck subskill. Iterative, not one-shot. | Not a solution generator. Not a grader. No full answer until attempt + teach-back. |
| **(3) Practice bridge** | Practice happens where practice already lives — LeetCode for coding, a build repo for projects, a client-simulation script for FDE. The companion maps the practice back to the competency it tests and diagnoses the attempt on return. | Not a rebuilt judge, problem bank, or test-case engine. That is scope we deliberately do not take. |
| **(4) RSI engine (Recursive Self-Improvement, redefined)** | A *curriculum* self-improvement loop, not a self-improving model: track frontier sources → detect change / obsolescence risk → propose add / update / deprecate / replace → human-gated review → publish a versioned changelog → re-route affected learners ("re-study this, skip that"). | Not automatic ingestion. Not "the model rewrites itself." Every curriculum change is versioned and reversible, and a human maintainer initially approves it. |

**Core loop, in a learner's week:**
Read (graph) → Attempt (external practice / build) → Diagnose (coach classifies
stuck point) → Teach-back → Fan out (variant isolating that subskill) →
Re-check on an unseen variant → RSI changelog arrives ("this module changed,
here is what to re-study") → plan updates.

**What success looks like for a learner:** they can do an *unseen variant* of
an integrated task in a bounded time, and explain the framework behind it —
not that they scored X, not that they finished Y videos.


## 3a. Core values (added 2026-11-08, in priority order)

These are the product's values, not a feature list. 1–4 are core and
must work in Phase 1. 5 is an engagement layer for Phase 2. 6 is an open
question, not a commitment. 7 is the expansion thesis.

1. **Search + MCP integration — all materials in one place (Agent + MCP
   tool).** One search across every source the learner cares about:
   our curated graph, their notes, free guides (e.g. ByteByteGo visual
   guides, System Design Primer), papers, changelogs, and LeetCode /
   build attempts. Implemented as MCP tools the agent calls
   (`graph_search`, `web_search`, `attempt_search`, `changelog_search`),
   so the tutor is always grounded in a Node, never in a hallucinated
   summary. See Tech Design §3a.
2. **Continuous searching over time — RSI.** The search does not stop at
   enrolment. The RSI engine re-searches the frontier weekly, flags
   obsolescence, proposes add/update/deprecate/replace, and publishes a
   versioned changelog that re-routes learners. This is value 1, repeated
   over time.
3. **Interactive — Agent.** The learner talks to a coach, not a library.
   Reading is a conversation: ask, attempt, diagnose, teach back, fan out.
   A static list, however good, is not the product.
4. **Persona — personalised search and study, from history (DB +
   integration + harness + agent).** The system builds a persona from
   historical interactions: background, goals, strengths, stuck points,
   pace, time budget, notes, and attempts. That persona re-ranks search
   ("this RAG guide, not that one, because you are stuck on retrieval,
   not on prompting"), personalises the plan, and remembers what was
   already mastered — so a returning learner is not re-taught what they
   know. Stored in the DB as a short profile + retrieval + rolling
   summary, deletable by the learner, never a raw resume dumped into a
   prompt. See Tech Design §4a.
5. **Gamify — engagement layer, Phase 2, not core.** Streaks, milestones,
   and competency checklists can help a learner return, but they are not
   the learning claim. Duolingo's daily-habit logic fits language
   learning; for a deadline-driven, anxious prep learner it can become
   noise. Build it only after T1 proves transfer, and measure it by
   return-for-transfer, not by streaks alone. Do not let gamification
   reward reading volume over transfer.
6. **Socialize? — open question, deferred.** Studying with others,
   watching together, peer review, and shared plans could help retention
   — and could also break the solo shape (moderation, community
   management, cold-start). The "?" is deliberate: test it as a manual
   cohort in Phase 0 (a small study group, not a feature) before building
   any social surface. If a cohort helps, social is a Phase 2 feature;
   if it does not, drop it without regret.
7. **Expand to other fields — the platform thesis, later.** Same engine
   (search MCP + RSI + persona + coach) applied to a new field, with a
   new competency map and taxonomy per field. See §9. A second build per
   field, not a toggle.

**What these values rule out:** a link aggregator (fails 1, 3, 4), a
static course (fails 2, 3), a generic chatbot (fails 1, 4, 2), and a
gym (fails 3, 4). If a feature does not serve at least one of values
1–4, it does not belong in Phase 1.

## 4. Who it is for first (and who it is NOT for yet)

**Primary, v1:**
- Aspiring / transitioning engineers aiming at **AI Engineer, ML Engineer,
  or Forward Deployed Engineer** roles — new grads, rusty veterans, and
  working engineers whose stack moved under them (e.g. pre-LLM ML → agents).

**Secondary, after the first competency proves transfer:**
- Working engineers staying current in AI/ML without re-taking a whole course
  — the RSI changelog is their product, not a new bootcamp.

**NOT yet:** K-12, general university students, non-tech fields. Those are
the expansion thesis (Section 9), not v1. Building for them now would dilute
the only depth we have: AI/ML/Agent engineering.

## 5. Qualification maps — what "qualified" means, by role

A competency is *demonstrated by doing*, not by reading. Each row ends with
the artefact a learner must produce. These maps are the curriculum spine;
the reading graph, coach taxonomy, and RSI flags all hang off them.

### 5.1 AI Engineer
Grounded in 2026 hiring checklists: RAG is the most requested skill, agents
+ MCP moved to the centre, production experience is the bar, evaluation is
now a named skill. The engineer builds on foundation models; they do not
train them from scratch.

| Competency | Must be able to do | Artefact |
|---|---|---|
| Backend SWE fundamentals | APIs, async, state, tests, shipping a service | A deployed service, tested |
| LLM application development | Prompt design, structured outputs, tool/function calling, predictable failure handling | A feature using model APIs, with failure modes handled |
| RAG / retrieval | Chunking, embeddings, hybrid search, reranking, grounded answers with citations/traceability | A RAG pipeline built from primitives, not just a framework call |
| Agents / tool use / MCP | Multi-step workflows, tool choice, state carried forward, sandboxing, MCP servers | A tool-using agent with a permission/safety boundary |
| Evaluation / LLMOps | Retrieval quality, groundedness, usefulness; eval sets, regression tests, versioned evals; LLM-as-judge pitfalls (leakage, mode collapse) | An eval harness that catches a regression on a change |
| Fine-tuning judgment | LoRA, when fine-tuning beats prompting/RAG, dataset prep, whether the fine-tune actually helped | A written go / no-go with evidence, not a fine-tune for its own sake |
| Production: cost / latency / safety | Containerised service, inference APIs, monitoring, cost–latency–reliability trade-offs, prompt-injection defences, privacy, auditability | A production checklist + a cost/latency decision |
| AI system design | Enterprise RAG, LLM gateway with rate limiting / cost allocation, multi-tenant agent orchestration, eval-first design | A design doc with trade-offs, not just a diagram |

### 5.2 Machine Learning Engineer
Half software engineer, half data scientist, judged on production systems —
not notebooks. MLOps is now a core discipline, and LLM work (fine-tuning,
RAG, guardrails, inference cost) is increasingly part of the role.

| Competency | Must be able to do | Artefact |
|---|---|---|
| Math / stats foundations | Linear algebra, probability, statistics, calculus — applied, not exam-style | Error analysis that correctly names bias / variance / leakage |
| Data pipelines | Collect, clean, transform, deliver data to training + serving at scale; train/serve skew | A pipeline with a skew check |
| Model development | PyTorch / TensorFlow / scikit-learn, feature engineering, calibration | A trained model with a feature rationale |
| ML system design | Framing, features, training/serving, batch vs streaming vs real-time, latency / cost / compliance trade-offs | A design doc for a production ML service |
| MLOps / lifecycle | Experiment tracking, model registry, feature store, CI/CD, drift detection, retraining, rollback, reproducibility | A retraining + rollback runbook |
| Monitoring / debugging across layers | Diagnose across application, model, pipeline, infra — not just "the model got worse" | A post-mortem that locates the layer |
| LLM integration (overlap with AI Eng) | Prompt/response design, eval frameworks, guardrails, latency/cost optimisation | An LLM feature inside an ML system, evaluated |
| Communication | Translate model behaviour, limits, trade-offs for technical + non-technical stakeholders | A one-page trade-off note a PM can act on |

### 5.3 Forward Deployed Engineer (FDE / FDSE)
FDE postings jumped from 643 (Apr 2025) to 5,330 (Apr 2026) in one guide's
count, driven by the AI deployment gap. Interviews test three things
equally: technical depth, deployment judgment, client communication.
The most common rejection reason is jumping to solutions before scoping.
Palantir's decomposition round has a reported ~40% pass rate and is the
highest-weighted stage; OpenAI-style FDE adds a ~5-hour build take-home.

| Competency | Must be able to do | Artefact |
|---|---|---|
| Practical Python / SQL / APIs | Production-level code, join-and-aggregate SQL, paginated API fetch, a small REST task — clean, timed | A timed mini-project, readable under pressure |
| Decomposition | Scope ambiguity first: entities, relationships, schema, pipelines, UI — before any code; handle requirements shifting mid-session | A decomposition doc for a vague problem (e.g. allocate ICU beds, disaster response, supply-chain tracking) |
| Data / ontology modelling | Object types, link types, action types, functions; messy, undocumented client data → a model that survives contact with reality | An ontology / schema for a client domain |
| Deployment in a client environment | Build on the customer's systems, data, and constraints — not on clean internal infra; debug a RAG pipeline at 3am, not a binary tree | A deployment plan + a debugging run on messy data |
| Client simulation / communication | Explain a trade-off to a sceptical VP Eng and a non-technical CFO; absorb a surface request and deliver what was actually needed | A role-played client session, with a written recommendation |
| Learning new systems fast | Be taught an unfamiliar concept / codebase, then apply it under pressure (the Palantir "learning interview") | A 45-minute learn-and-apply exercise |
| Ambiguity + ownership | Prioritise, say what is out of scope for an MVP, iterate, own the outcome in a customer's production environment | An MVP scope + iteration plan, with explicit non-goals |

**Overlap note (important for integration):** AI Eng, MLE, and FDE share a
large core — Python, APIs, system design, RAG, agents, eval, debugging.
The product should teach that core once, then branch: AI Eng → production
LLM features, MLE → training/serving/MLOps, FDE → decomposition + client
simulation. Three tracks, one spine, not three separate apps.

## 6. RSI engine — the product's real moat, stated precisely

RSI here means **the curriculum improves itself, on a loop, with a human
gate** — not that the model recursively rewrites its own weights.

1. **Track:** frontier sources per competency — papers (arXiv), framework
   changelogs (LangGraph, OpenAI Agents SDK, CrewAI, AutoGen), model releases,
   hiring guides, production post-mortems.
2. **Detect:** new capability, breaking change, deprecation, or a topic whose
   hiring weight fell. Score obsolescence risk (recency + breaking-change
   signal + learner confusion signals).
3. **Propose:** add / update / deprecate / replace a node, with evidence
   links and a migration note ("what carries over, what does not").
4. **Gate:** a human reviews the proposal. No auto-publish. This is the
   quality control that separates a curated curriculum from an RSS feed.
5. **Publish:** versioned changelog — "what changed this week, and what
   should you re-study?" — not a silent edit.
6. **Re-route:** learners whose plan touched a changed node get a new plan
   step (re-study, skip, replace). Their progress is migrated, not erased.
7. **Measure:** did learners who re-studied transfer better on an unseen
   variant than learners who did not? If not, the update was wrong.

**The deprecation discipline is the differentiator.** Most platforms add;
almost none retire cleanly. A curriculum that never says "this is now
background, not core" will, in AI, be wrong within a year.

## 7. Market-test plan (replaces a monetisation plan for now)

We do not know yet whether interview prep is the major use case. We test,
then pivot. Each test is 2 weeks, manual-first, with a pre-written kill
criterion. No app build is required to run Tests 1–2.

| Test | What we deliver manually | Pass / kill |
|---|---|---|
| **T1 — One competency** | "Ship a working RAG agent" as a Notion + chat pilot: reading graph, coach on 3 attempts, weekly RSI changelog | Pass: ≥5 learners complete, ≥3 transfer to an unseen variant. Kill: learners only want the reading list, or coach ≈ generic "ask Claude" prompt. |
| **T2 — One FDE skill** | Decomposition tutor: 3 vague problems, coach classifies scoping vs entity vs schema vs MVP errors, client-simulation script | Pass: learners say decomposition was the skill they could not get elsewhere. Kill: they only want coding practice. |
| **T3 — RSI changelog alone** | A weekly "what changed in AI Eng, and what to re-study" note, sent to working engineers | Pass: open + re-study action taken unprompted. Kill: nobody acts on a changelog without a coach. |
| **T4 — Second field prototype** | One competency map for one non-tech field (e.g. finance or real-estate crash course), using the same engine | Pass: the taxonomy ports with <50% rewrite. Kill: every field needs a from-scratch taxonomy. |

**Pivot triggers, written now so we do not move the goalposts later:**
- If T1/T2 show the coach is the value, double down on coach depth, keep
  reading as the seed, and treat interview prep as a marketing channel,
  not the product.
- If T3 wins alone, the product is a living-curriculum service, and the
  coach is a feature, not the core.
- If T4 fails, expansion is a later, separate build per field — do not
  promise "all fields" in v1 messaging.
- If all three fail, the honest verdict is: the reading lists are the asset,
  and the tutor is not yet better than a general LLM. Then we stop and
  redesign the tutor, not add features.

## 8. Milestones (solo-buildable, in order)

- **Phase 0 — Manual (weeks 1–2):** T1 + T2 as Notion + chat. No code except
  the tutor prompts and the changelog template. Goal: prove transfer.
- **Phase 1 — One competency, coded (weeks 3–8):** reading graph + coach +
  RSI changelog for "ship a RAG agent", with LeetCode as the external gym.
  Single track, single competency. See Tech Design Doc.
- **Phase 2 — Three roles (weeks 9–16):** shared core + three branches
  (AI Eng / MLE / FDE), with their full competency maps. FDE client
  simulation is the hardest new piece — build it last in this phase.
- **Phase 3 — Second field (only if T4 passes):** one non-tech competency,
  using the same engine, to prove the platform thesis before promising it.

## 9. Expansion thesis (later, not now)

If the engine is field-agnostic (graph + diagnostic taxonomy + RSI updater),
it can in principle serve finance, investment, real-estate, sports analytics,
or language learning. In practice each field needs its own taxonomy,
misconception database, exemplar bank, and competency map. Expansion is a
second build per field, sequenced after the first field proves transfer.
Do not market "all fields" until Phase 3 has passed.

## 10. Risks, honestly

- **Tutor quality:** a generic LLM prompt is free and often good enough.
  The coach must be *provably* better at classifying stuck points — that is
  the whole bet, and T1 is designed to falsify it.
- **Content / copyright:** interpretation must be original; sources are
  linked, not copied. Paid content (books, courses) can be referenced, not
  reproduced. This limits how deep a node can go without a licence.
- **Scope creep:** "lifelong companion for all fields" is a platform pitch
  that can swallow a solo builder. The Phase gates are the defence.
- **Dependency:** LLM APIs, model changes, and pricing move. Mitigation:
  model routing, small models for classification, larger models only for
  tutoring, and a deterministic taxonomy that survives a model swap.
- **Distribution:** no audience, no channel, no credential. The test
  cohorts must come from communities where the project already has credibility
  (its existing lists and AI/ML circles), not from paid ads.
- **Obsolescence of the RSI sources themselves:** a changelog source can
  die, paywall, or get spammed. The gate + versioning protects learners
  from a bad source, but not from a missing one.

## 11. Monetisation — PARKED, by design

No pricing, no subscription model, no churn target in this plan, per the
project direction set on 2026-11-04. Revisit only after T1–T3, with the
evidence in hand: who transfers, who returns for the changelog, and what
they would pay for *that* — not for a generic "course". Options to revisit
later (not decisions): one-time competency packs, a changelog subscription
for working engineers, or a bootcamp cohort. Do not pick one now.

## 12. Open decisions for the maintainer

1. Phase 0 cohort: who are the first 5–10 learners for T1, and where do
   they come from?
2. First competency: "ship a RAG agent" (AI Eng) vs a DP fan-out (coding
   diagnostic, fastest feedback) — which do we prove first?
3. Human gate: is the maintainer the sole RSI reviewer in Phase 1, or do we recruit
   one domain reviewer per role?
4. Brand: working title only. Do not name it until T1 passes.

## Sources & prior work

- Prior research: `~/workspace/solo-venture/interview-prep-market-research-2026-11-04.md`
  (market, pricing anchors, competitor notes, evening + late-evening addenda
  on diagnostic tutoring and the lifelong-companion reframe).
- Qualification grounding: 2026 AI Eng hiring checklists (RAG most requested,
  agents + MCP central, eval a named skill); MLE postings (production systems,
  MLOps, LLM integration); FDE guides (Palantir 5-round loop, decomposition
  as highest-weighted stage, FDE postings 643 → 5,330 Apr 2025 → Apr 2026).
  All directional, from public guides / postings, not audited hiring data.
