# Project Status

## Current State

The repository is owned and maintained by `sustainablenlp`. It contains the
initial product scope, technical design, and competitor research for the RSI
Learning Companion; application implementation has not started.

The technical design now specifies user-data deletion and retention, shared
curriculum nodes across role tracks, and append-only PlanStep migrations.

## Active Work

No implementation work is active. The implementation plan requires maintainer
approval before development begins.

## Next Steps

1. Confirm the first competency and Phase 0 learner-validation plan.
2. Approve the MVP implementation roadmap.
3. Create the application foundation only after approval.

## Key Decisions

- Use `sustainablenlp/rsi_coach` for ownership and all GitHub references.
- Refer to a project maintainer rather than the prior individual owner in
  product and technical documentation.
- Encrypt learner content with per-user keys; deletion destroys the key,
  purges user-scoped data, and keeps backup ciphertext unreadable through its
  35-day retention window.
- Represent shared curriculum content through `NodeCompetency` and preserve
  curriculum migrations as linked, immutable PlanStep revisions.
