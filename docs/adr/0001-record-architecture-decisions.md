<!-- contrib-pipeline:adr -->
# 1. Record architecture decisions

Date: 2026-12-13

## Status

Accepted

## Context

Significant technical decisions are currently made in pull requests and
conversations, where they are hard to find later. New contributors have no
way to learn why the project looks the way it does.

## Decision

Use Architecture Decision Records (ADRs). Each significant decision gets a
numbered Markdown file in `docs/adr/` with the sections: Status, Context,
Decision, Consequences. ADRs are immutable once accepted; a superseding
decision gets a new ADR that links back.

## Consequences

- Decisions become searchable and versioned alongside the code.
- Slightly more overhead per significant change.
- File naming: `NNNN-short-title.md` with a monotonically increasing number.

---

Proposed by sim-contributor-20 <sim-contributor-20@example.com>.
