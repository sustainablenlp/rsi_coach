# Competitor Research — RSI Learning Companion vs the Market (2026-11-04, updated 2026-11-08)

> Question this doc answers: **how do existing competitors win and lose
> against *this* vision** — interactive + integrated teaching, iterative
> coaching + diagnostic (not a gym), a lifelong studying companion with an
> RSI engine that keeps the curriculum current, starting with AI Engineer /
> MLE / FDE qualifications — **and what does our product lack vs them?**
>
> Method: public product pages, pricing reviews, and guides as of 2026-11-04
> (see prior research file for full citations). Vendor claims are directional,
> not audited. Where a price or user count is from a third-party review, it
> is marked as such.

## 1. The vision, as a scorecard

A competitor "wins" against us if it already delivers a layer of our vision
better than we can in Phase 1. It "loses" if it leaves that layer empty,
even if it is bigger overall. Score each competitor on our 5 criteria:

- **A. Interactive teaching** (not just content to read/watch)
- **B. Diagnostic coaching** (classifies *where* you are stuck, iteratively)
- **C. Integration** (coding + design + ML/NLP + LLM + Agent in one qualification)
- **D. RSI / living curriculum** (adds *and* deprecates, with a changelog)
- **E. Lifelong companion** (returns for the next field / next year, not just one interview)

No competitor scores high on all five. That is the opportunity — and the
warning: every piece is contested by someone bigger.

## 2. Competitor-by-competitor: how they win, how they lose

### 2.1 LeetCode — the gym
- **What it is:** 21M+ registered users, ~3M MAU (public claims); problem
  bank + judge + Premium ~$35/mo / $159/yr (review pricing). Ask Leet (2026)
  adds an AI assistant inside LeetCode for brainstorming, optimisation,
  test generation, debugging, with GPT-5.2 / Gemini / Claude.
- **How it WINS vs us:** Scale, problem bank, judge, and habit. It *is* the
  practice layer. Ask Leet now occupies the "stuck on a problem" moment
  inside LeetCode itself. No solo product will out-practice it.
- **How it LOSES vs us:** It is a gym, not a coach. Pass/fail tells you
  nothing about *why* you failed. Ask Leet can generate solutions — the
  opposite of a hint ladder. No system design, ML, LLM, Agent, or FDE
  integration. No curriculum, no deprecation, no lifelong map.
- **Our stance:** Do not compete. Integrate. LeetCode is the Practice Bridge.
  Our win is diagnosing the attempt LeetCode judged.

### 2.2 NeetCode / NeetCode Pro (~$119/yr, review pricing)
- **What it is:** NeetCode 150 + videos, pattern teaching by watching.
- **WINS:** Best free-to-cheap pattern introduction; huge distribution via
  YouTube. A learner's first 150 problems are almost free.
- **LOSES:** Watch-then-try is not diagnosis. No attempt classification,
  no fan-out by stuck point, no system design / ML / LLM / Agent, no RSI.
- **Our stance:** A learner can watch NeetCode, then come to us for the
  coaching layer NeetCode does not provide. Complementary, not rival.

### 2.3 AlgoMonster (~$99/yr or $189 lifetime, reviews vary)
- **What it is:** 48 patterns, 231 problems, templates, decision flowcharts,
  built-in AI teaching assistant, designed for 4–8 weeks.
- **WINS:** Closest to "frameworks, not memorisation" in coding. The
  pattern + flowchart + template model is proven and cheap.
- **LOSES:** Coding only. Its own reviewers note: no live interview, no
  senior system design, no ML/LLM/Agent, no FDE. Static curriculum — the
  patterns do not update when the field moves, because DSA patterns move
  slowly. That is exactly why AlgoMonster works for DSA and would not
  work, unchanged, for AI Eng.
- **Our stance:** Beat it on integration + diagnosis, not on patterns.
  Our DP taxonomy should be *at least* as good as AlgoMonster's flowcharts,
  then port the same diagnostic engine to RAG, MLSD, and decomposition —
  where AlgoMonster does not go.

### 2.4 Educative / Grokking (Standard list $298/yr, sold at $149/yr, review check 2026-11-01)
- **What it is:** 2,400+ text-based interactive courses, in-browser code,
  Grokking Coding Patterns + System Design. Premium adds a few AI mocks/mo
  and the Fenzo AI tutorial generator.
- **WINS:** Best interactive *textbook* for system design + patterns.
  Read + run in one place, no video, searchable. Huge catalog.
- **LOSES:** Fixed curriculum, not attempt-driven. Fenzo is described as
  more basic than human Grokking content. No diagnostic tutor, no cross-
  pillar qualification map, no RSI changelog, no FDE client simulation.
- **Our stance:** Educative is the reading layer done well. We do not need
  to out-write Grokking; we need to out-coach it, and keep the map current
  where Grokking is static.

### 2.5 Hello Interview — guided system-design practice
- **What it is:** 44 SD/LLD problems walked through step-by-step
  (Requirements → Entities → API → HLD → Deep Dives) with AI feedback per
  step, "Ask Tutor", and per-level "Bar for X" exemplars.
- **WINS:** Closest to interactive design teaching. Staged feedback +
  exemplars is the right shape for design, and its coach research (reference-
  guided judging cuts failure 70% → 15%) is the best evidence we have that
  a design coach needs rubrics + exemplars, not just a prompt.
- **LOSES:** Single pillar (system design), web-only, and its standalone
  AI Mock tab is now marked Deprecated — a warning signal about AI grading
  open-ended design work at scale. No coding diagnostic, no ML/LLM/Agent,
  no FDE, no RSI.
- **Our stance:** Learn from its staged shape, do not copy its scope.
  Our design coach should use the same staged + exemplar pattern, then
  extend it to MLSD and Agentic design — where Hello Interview stops.

### 2.6 Codemia — LeetCode for system design
- **What it is:** 120+ system design, 70+ OOD, 22 ML system design, 18
  Agentic AI design problems; AI rubric evaluation, revise-and-resubmit,
  editorials, peer mocks. Some problems free, paid plan unlocks the rest.
- **WINS:** Closest to a *feedback loop* for design, including a small
  Agentic AI set. Revise-and-resubmit is iterative, which is closer to
  coaching than a one-shot grade.
- **LOSES:** Practice + feedback, not Socratic diagnosis. No coding
  diagnostic, no DP fan-out, no FDE decomposition / client simulation,
  no living curriculum. Its Agentic set (18 problems) is a feature, not
  a qualification map.
- **Our stance:** Codemia is the design gym. We are the design coach.
  Same relationship as LeetCode, for a different pillar.

### 2.7 CalibreOS — the closest integrated competitor
- **What it is:** Role paths for ML Engineer, AI Engineer, SDE, ML Infra,
  AI PM; 83 HLD guides, 82 ML system design guides, GenAI guides (RAG,
  LoRA/DPO, inference, tool use, multi-agent, eval), 66 ML guides, 106 DSA
  + 45 ML code problems, 8,530 quiz questions. Built for mid-to-senior
  FAANG-tier E4–E6.
- **WINS:** The only competitor that already integrates DSA + HLD + MLSD +
  GenAI by role, with a large, sequenced library. If a learner wants
  "everything for AI/ML interviews in one place", CalibreOS is the
  default answer today.
- **LOSES:** Guides + quizzes + practice, not a diagnostic tutor. No
  evidence found of a stuck-point classifier, a hint ladder, a teach-back,
  or an FDE decomposition / client simulation track. No RSI changelog
  (guides are updated, but not as a versioned, learner-re-routing
  system). Quizzes test recall, not transfer on an unseen integrated task.
- **Our stance:** This is the competitor to beat on *depth of coaching*,
  not on *breadth of content*. Do not try to out-write CalibreOS's 8,530
  quizzes. Out-diagnose it on one competency first, then expand.

### 2.8 Interview Query, AmanAI Lab, aiarch.dev — the long tail
- **Interview Query:** ML / data interview question banks + courses,
  strong on ML fundamentals and case studies. WINS on ML depth; LOSES on
  coaching, integration, and RSI.
- **AmanAI Lab (free):** voice mock interviews with AI scoring (500+
  questions, 14 topics incl. LLM, RAG, Agents, LangGraph, MCP), Code Lab
  (45 from-scratch problems), 279-topic sheet, skill-gap analysis.
  WINS on price (free) and AI/ML breadth; LOSES on diagnosis (scoring ≠
  classifying a stuck point), quality verification, and FDE.
- **aiarch.dev:** structured AI Engineer curriculum + "Track 0 coach
  allowance"; defines AI Eng as six areas (LLM/agent fundamentals, RAG,
  eval, cost/model selection, agentic design, production safety).
  WINS on curriculum structure; LOSES on interactivity (it is a curriculum,
  not a coach) and on RSI.
- **Our stance:** These prove the *content* demand. None proves the
  *coaching* demand is already met — which is why T1 must measure transfer,
  not content consumption.

### 2.9 Exponent (rebranding to Aced) + interviewing.io — mocks
- **Exponent:** rubric-graded audio mocks, but as of Aug 2026 only
  behavioural + PM, explicitly not coding or system design. ~$79/mo or
  ~$12/mo billed annually (review pricing).
- **interviewing.io:** free AI Interviewer for coding + system design,
  plus human mocks (~$179/session, 2026 comparison).
- **WINS:** Human mocks are still the quality ceiling for design feedback,
  and the price ceiling for AI feedback. Exponent's rubric grading is
  the closest to a structured evaluation.
- **LOSES:** Mocks are *assessment*, not teaching. A mock tells you you
  failed; a coach tells you why and what to do next. No curriculum, no
  RSI, no FDE simulation as a teaching loop.
- **Our stance:** Do not build mocks. Build the coaching that makes a
  mock unnecessary — or, later, partner: coach first, mock as a checkpoint.

### 2.10 Khanmigo (Khan Academy) — the generalist Socratic tutor
- **What it is:** GPT-4/5-based Socratic tutor, explicitly "no answers,
  only guidance", $4/mo for individuals, free for teachers / Title I
  schools, 2M+ active student accounts claimed in 2026 roundups, grown
  from ~68k K-12 pilot users (2023–24) to 700k+ (2024–25).
- **WINS:** The best-proven Socratic tutor at scale, with the strongest
  pedagogical positioning and the lowest price. If a learner wants a
  general tutor, Khanmigo is the default — and it is nearly free.
- **LOSES:** K-12 / foundations, not professional AI engineering. No
  competency map for AI Eng / MLE / FDE, no RAG/agent/eval depth, no
  decomposition, no client simulation, no RSI changelog for a professional
  field. Its Socratic method is general; our diagnostic taxonomy is
  domain-specific.
- **Our stance:** Khanmigo proves Socratic tutoring works at scale.
  It does not prove it works for *this* domain. Our bet is that a
  domain-specific taxonomy (DP, RAG, MLSD, decomposition) beats a
  general Socratic prompt for a professional learner.

### 2.11 Coursera Coach — the generalist coach inside a catalog
- **What it is:** In-course AI tutor across 7,000+ courses, custom study
  plan from weekly availability + target date, Socratic dialogue,
  interactive practice before graded assessments. Reported: 9.5% higher
  first-attempt quiz pass, 11.6% more lessons/hour, 1M+ learners supported.
  Coursera Plus ~$59/mo / $399/yr (review pricing); Coursera has 168M+
  registered learners.
- **WINS:** Scale, catalog, credentials, and a coach *inside* the course
  where the learner already is. The reported pass-rate / completion lift
  is the best public evidence that an in-course coach helps.
- **LOSES:** The coach is course-bound, not qualification-bound. It helps
  you pass *that* course, not become an AI Engineer across courses.
  No cross-pillar integration, no FDE, no deprecation changelog that
  re-routes a learner across courses, no diagnostic taxonomy published.
- **Our stance:** Coursera wins on "learn a course". We win — if we win —
  on "become qualified, and stay qualified as the field moves". That is
  a different promise, and it must be proven by transfer, not by course
  completion.

### 2.12 Duolingo Max, Brilliant, NotebookLM — the habit / companion layer
- **Duolingo Max:** GPT-4 roleplay + explain-my-answer, gamified daily
  habit, 500M+ downloads, ~12M paying subscribers (2025 market report).
  WINS on habit and retention — the thing lifelong learning struggles
  with most. LOSES on depth: language only, no professional engineering,
  no diagnostic taxonomy for a technical skill.
- **Brilliant:** interactive STEM intuition, visual + interactive lessons.
  WINS on "intuition first" teaching for math/CS foundations. LOSES on
  professional depth, coaching, and RSI.
- **NotebookLM:** notes → podcast / summary / Q&A study companion.
  WINS on turning *your* notes into a study aid. LOSES on teaching,
  diagnosis, curriculum, and integration — it summarises what you already
  have, it does not tell you what you are missing.
- **Our stance:** Borrow the habit lesson (daily, small, returning) without
  copying gamification. Our habit is the weekly RSI changelog + the next
  fan-out variant, not a streak.


### 2.13 ByteByteGo — the visual system-design library (added 2026-11-08)
- **What it is:** Alex Xu's platform (author of *System Design Interview —
  An Insider's Guide*, Vols. I–III). Homepage (crawled 2026-11-09): 5M+ people
  learning, 1M+ newsletter subscribers, 1M+ YouTube followers, 4,000+ book
  reviews at 4.6/5. Eight text-and-illustration courses in one Pro bundle:
  System Design (30 chapters, e.g. rate limiter, consistent hashing, payment
  system, stock exchange), Coding Interview Patterns (101 lessons), Behavioral,
  Object-Oriented Design, ML System Design, Mobile System Design, GenAI
  System Design, plus a resume course. Courses are text-based with detailed
  illustrations that explain how to crack interviews step by step (homepage
  FAQ). Free tier: preview chapters, ~400 visual guides, newsletter, YouTube.
  Pro, checked 2026-10-14 by a third-party pricing review: $189/yr or $499
  lifetime, no monthly plan, no refunds. Other reviews cite older / sale
  prices ($15/mo, $150/yr, $79–228/yr) — treat pricing as variable, the
  Oct 2026 check is the most recent. Also includes "Ask Alex", an assistant
  trained on the ByteByteGo books (Pro feature; limits not published).
- **How it WINS vs us:** The best visual language in system design — Alex
  Xu's diagrams are the style the rest of the space imitates — plus a
  breadth no one else matches in one bundle: classic SD *and* MLSD *and*
  GenAI SD, which maps directly onto our MLE / AI Engineer pillars. Its
  newsletter is a weekly cadence of visual explainers, which is the closest
  existing thing to a living-curriculum *rhythm* (weekly, not one-off). A
  learner who wants "what to study for system design, in order, beautifully
  explained" already has a complete answer here.
- **How it LOSES vs us:** It sells reading, not coaching. No diagnostic
  tutor, no stuck-point classification, no hint ladder, no teach-back, no
  fan-out, no cross-pillar qualification map (the 8 courses are a bundle,
  not an integrated competency), no FDE decomposition / client simulation,
  no versioned deprecation changelog that re-routes a learner. "Ask Alex"
  is a book-grounded Q&A assistant, not an iterative coach that reads your
  attempt. Its newsletter adds topics; it does not retire them or tell a
  learner "re-study this, skip that".
- **Can we build on it via MCP? No — and this matters.** No public MCP
  server, API, or content feed from ByteByteGo was found (searched
  2026-11-08). What ByteByteGo *does* publish about MCP is explainers —
  e.g. EP173 "12 MCP Servers You Can Use in 2025" and an MCP vs API
  infographic — not an MCP endpoint for its own content. Its courses are
  paywalled, and its content is copyrighted. Do not scrape, copy, or
  re-host it, and do not plan an integration that depends on an API that
  does not exist.
- **What we CAN build on:** ByteByteGo as a *curriculum map / seed source*,
  the same way we use the project's initial reading lists. That means, in our graph:
  a Node per public topic (title, chapter, free-guide / newsletter URL,
  what it teaches, which competency it serves), linked with attribution,
  never copied. Example: Node "Design a rate limiter" → competency
  AI Eng / MLE system design → source ByteByteGo (link) → status current.
  The same pattern applies to its MLSD and GenAI SD courses — they are the
  best public "what to study" list for two of our five pillars. Our MCP
  tools then search *our* index of those Nodes (title, topic, competency,
  level, status), not ByteByteGo's servers. If ByteByteGo ever publishes
  an API/MCP, that is a later integration, not a v1 dependency.
- **Our stance:** Do not out-draw ByteByteGo. Link to it, map it, coach
  on top of it. A learner reads the ByteByteGo chapter, attempts the
  design, brings the attempt to our coach for diagnosis. That is the
  exact "read here, coach here, practice elsewhere" split from the
  business plan — ByteByteGo is the reading layer for system design,
  the way LeetCode is the gym for coding.

### 2.14 Small diagnostic tools — LeetCopilot, PatternPulse, LeetVibe, CodeE AI
- **WINS:** They prove hint-ladder demand exists, in the wild, on LeetCode
  itself. LeetCopilot's progressive hints (10/20/30/40/100%), PatternPulse's
  guess-the-pattern + Socratic hints, LeetVibe's pair-programming diagnosis,
  CodeE's voice Socratic tutor — all are closer to our coach than LeetCode
  itself is.
- **LOSES:** All coding-only, single-problem, LeetCode-attached, no
  curriculum, no cross-pillar, no role track, no RSI. Most are extensions
  or hackathon-scale, not platforms.
- **Our stance:** These are the canary, not the competitor. If they grow
  into a full coach, they become a threat. If they stay as add-ons, they
  validate our hint-ladder and leave the qualification map empty for us.

## 3. Scorecard (our 5 criteria, qualitative)

| Competitor | A. Interactive teaching | B. Diagnostic coaching | C. Integration (5 pillars) | D. RSI / living curriculum | E. Lifelong companion |
|---|---|---|---|---|---|
| LeetCode | Low (judge) | Low (Ask Leet = solution) | Low (coding) | None | Low |
| NeetCode | Medium (video) | None | Low | None | Low |
| AlgoMonster | Medium (patterns) | Low | Low | None | Low |
| Educative / Grokking | High (interactive text) | Low | Medium (DSA+SD) | None | Medium |
| Hello Interview | High (staged design) | Medium (staged feedback) | Low (design only) | None | Low |
| Codemia | Medium (practice+feedback) | Low | Medium (SD+MLSD+Agentic) | None | Low |
| **CalibreOS** | Medium (guides+quizzes) | Low | **High (closest)** | Low | Medium |
| Interview Query / AmanAI / aiarch | Medium | Low | Medium | Low | Low |
| Exponent / interviewing.io | Low (mock = assessment) | Low | Low | None | Low |
| Khanmigo | **High (Socratic)** | Medium (general) | Low (K-12) | None | Medium |
| Coursera Coach | Medium (in-course) | Medium (in-course) | Low (course-bound) | Low | **High (catalog)** |
| Duolingo Max / Brilliant / NotebookLM | Medium | Low | Low | None | **High (habit)** |
| LeetCopilot / PatternPulse / LeetVibe | Medium (hints) | Medium (coding only) | Low | None | Low |
| ByteByteGo | Medium (visual text) | Low (Ask Alex = Q&A) | Medium (SD+MLSD+GenAI SD, bundle not map) | Low (newsletter adds, no deprecation) | Medium (weekly newsletter) |
| **Our vision (target)** | **High** | **High (domain taxonomy)** | **High (qualification map)** | **High (versioned, deprecating)** | **High (next field, next year)** |

Reading the table: **no competitor is high on B + C + D together.**
That combination — diagnostic coaching, integrated qualification, living
curriculum — is the unoccupied space. CalibreOS is high on C, Khanmigo
on A, Coursera on E, ByteByteGo is high on visual system-design reading.
None is high on B + D.

## 4. How competitors could kill us (honest threats)

1. **LeetCode adds a real hint ladder.** Ask Leet already sits in the
   stuck moment. If LeetCode adds a taxonomy + teach-back + fan-out, our
   coding diagnostic becomes a feature of the gym, not a product.
   Mitigation: win on the *other* pillars (RAG, MLSD, decomposition)
   where LeetCode does not go, and on the qualification map.
2. **Coursera Coach adds a cross-course qualification map + changelog.**
   Coursera has the catalog, the learners, and the coach. A "stay current"
   changelog across its AI courses would be a credible RSI product.
   Mitigation: depth in one domain + deprecation discipline, which a
   generalist catalog is slow to do well.
3. **CalibreOS adds a diagnostic tutor.** It already has the content and
   the role paths. Adding a stuck-point classifier is a smaller step for
   CalibreOS than building CalibreOS's library is for us.
   Mitigation: move fast on T1/T2, and make the taxonomy + exemplar bank
   the asset, not the tutor prompt — a prompt is copyable, a curated
   taxonomy with 50+ classified attempts per stuck point is not.
4. **A general LLM becomes "good enough" as a coach.** If a raw Claude /
   ChatGPT prompt, with a good system prompt, classifies stuck points as
   well as our taxonomy, the coach is not a moat. Mitigation: T1 must
   *measure* this. If we cannot beat a generic prompt on transfer, we
   do not have a product yet — we have a prompt.
5. **Human mocks + courses stay the default.** If learners trust a human
   mock ($179) and a university course more than an AI coach, distribution
   stays with incumbents. Mitigation: do not sell "better than human".
   Sell "available every day, for every attempt, with a living map" —
   a different job from a mock.

## 5. What our product LACKS vs competitors (the gap list)

This is the list we must not hide from ourselves. In Phase 1, we lack:

- **A problem bank and judge.** LeetCode, Codemia, and AlgoMonster have
  thousands of problems with tests. We have none, by design — but a
  learner who wants to *practice* will still go there first.
- **A content library.** CalibreOS (8,530 quizzes, 200+ guides), Educative
  (2,400+ courses), Coursera (7,000+ courses) dwarf our seed lists. Our
  library is a map, not a catalog — that is a strength for curation and
  a weakness for a learner who wants "more material".
- **Credentials.** Coursera certificates, university degrees, and even
  LeetCode's signal on a resume are recognised. We have no credential,
  and we are not building one in Phase 1. If a learner's goal is a
  credential, we lose.
- **Human feedback.** interviewing.io human mocks, Hello Interview's
  human-reviewed exemplars, and a real mentor all beat an AI coach on
  nuance for open-ended design. We must not claim otherwise.
- **Mobile habit loop.** Duolingo's daily streak, push, and social
  pressure are a retention machine we do not have. Our habit is a weekly
  changelog — weaker, by design, in Phase 1.
- **Distribution.** Every competitor above has learners, a brand, or a
  catalog. We have the project's initial reading lists and credibility in AI/ML circles.
  That is the starting distribution, not a channel.
- **Verified learning outcomes.** Coursera can cite pass-rate lifts;
  Khanmigo can cite pilot growth. We have no outcome data yet. T1 exists
  to create the first data point, not to claim one.
- **Breadth.** We cover 3 roles, 1 field (AI/ML/Agent engineering), in
  Phase 1. Competitors cover K-12, languages, all of CS, or all of
  professional education. Breadth is a Phase 3 promise, not a Phase 1 fact.
- **Offline / low-bandwidth / accessibility.** No mobile app, no offline
  mode, no accessibility audit in Phase 1. A learner on a phone, offline,
  or with assistive tech will have a worse experience than on Khan
  Academy or Duolingo.
- **Enterprise / team features.** No LMS, no manager dashboard, no SSO
  beyond Clerk, no reporting. If a buyer is a company, we are not ready.

**What we have that they lack, in return:** a domain-specific diagnostic
taxonomy, an integrated qualification map (not a course list), a
deprecation discipline, and a versioned RSI changelog that re-routes
learners. That is a narrow list. It has to be enough, or the product is
not differentiated — and T1/T2 are designed to test exactly that.

## 6. Verdict

- **Unoccupied combination:** diagnostic coaching + integrated AI Eng /
  MLE / FDE qualification + living, deprecating curriculum. No competitor
  does all three.
- **Contested pieces:** every single piece is contested by someone bigger
  — LeetCode (practice), CalibreOS (integration), Khanmigo / Coursera
  Coach (tutoring), Duolingo (habit). We win only on the *combination*,
  and only if the coach is provably better than a generic prompt.
- **The test that matters:** T1 (one competency, transfer on an unseen
  variant) and T2 (FDE decomposition, a skill no one else teaches
  interactively). If those pass, the gap list above is a roadmap, not a
  verdict. If they fail, adding features will not save the product —
  redesigning the tutor will.

---

## 7. Core values vs competitors (added 2026-11-08)

The project's 7 core values, ranked as in the Business Plan §3a:

| # | Core value | Who already does it well | Where we can win |
|---|---|---|---|
| 1 | Search MCP — all materials in one place | Perplexity / Brave search MCPs (web search as a tool); VelociRAG-style MCP search over a local index. No learning platform offers this as a *curated, competency-grounded* search. | Our MCP tools search *our graph* (Nodes + attempts + changelog), not the open web. That grounding is the difference from a generic search agent. |
| 2 | RSI — continuous searching | ByteByteGo newsletter (weekly, adds topics); Coursera (updates courses, no learner re-routing). No one deprecates + re-routes as a versioned system. | Deprecation + changelog + re-router. The only value where no competitor is even trying the full loop. |
| 3 | Interactive — Agent | Khanmigo (Socratic, general), Coursera Coach (in-course), Hello Interview (staged design). | Domain-specific diagnostic taxonomy, not a general Socratic prompt. |
| 4 | Persona — from history | Duolingo (adaptive by level), Coursera Coach (study plan from availability + date), AmanAI (skill-gap analysis). | Persona built from *attempts + stuck points*, not just level or time budget — so search and plan are re-ranked by what you are actually stuck on. |
| 5 | Gamify | Duolingo (best in class: streaks, social pressure, daily habit). | Phase 2 only. We will not out-gamify Duolingo; we measure gamification by return-for-transfer, not by streaks. |
| 6 | Socialize? | Duolingo (leaderboards, friends), GoodRec / watch-club ideas (social, not learning). No learning competitor makes peer study the core. | Open question. Manual cohort test first; if it does not help transfer, drop it. |
| 7 | Expand to other fields | Coursera / Khan Academy / Duolingo (all-fields catalogs, shallow per field). | Platform thesis only after Phase 3. Our expansion is one taxonomy per field, not a catalog toggle. |

ByteByteGo's place in this table: it is the strongest *reading* source for
value 1 (system design, MLSD, GenAI SD) and a weekly *rhythm* model for
value 2 — but it does not do values 3 or 4, and its content is not
available via MCP, so it enters our system as linked Nodes, not as a
live search source.
