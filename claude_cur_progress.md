# Project Progress

## Progress

Repository ownership references have been updated to `sustainablenlp` across
the README and planning documentation.

The technical design was corrected to make learner-data deletion/retention,
shared curriculum nodes, and PlanStep migration history implementable.

## Design Decisions

- The project remains in planning; no application code has been added.
- Ownership-specific wording now uses project- or maintainer-neutral language.
- A `NodeCompetency` join makes a canonical node reusable across role tracks.
- PlanStep migrations are append-only revisions linked to the step they
  supersede; the learner's historical node and progress are retained.
- Per-user encryption keys support immediate cryptographic erasure, followed
  by purging database, vector, upload, cache, and trace data; backups retain
  unreadable ciphertext for 35 days.

## TODOs

- Obtain approval for the MVP roadmap before implementation.

## Notes

- The configured `origin` remote already points to
  `git@github.com:sustainablenlp/rsi_coach.git`.
